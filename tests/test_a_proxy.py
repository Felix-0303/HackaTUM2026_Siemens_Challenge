
import json
from contextlib import contextmanager
from datetime import datetime
from threading import Thread

from flask import Flask, Response, request
from werkzeug.serving import make_server

from layer.proxy import create_app


@contextmanager
def serve(plant):
    server = make_server("127.0.0.1", 0, plant, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_forwards_controller_query_headers_and_response(tmp_path):
    plant = Flask("plant")

    @plant.get("/sensors/readings")
    def readings():
        assert request.query_string == b"sensor_type=temperature&rack_id=2&rack_id=3"
        assert request.headers["Authorization"] == "Bearer test-only"
        return Response(b"raw response", status=206, headers={"X-Plant": "demo"})

    with serve(plant) as controller:
        proxy = create_app(controller, log_path=tmp_path / "decisions.jsonl")
        response = proxy.test_client().get(
            "/sensors/readings?sensor_type=temperature&rack_id=2&rack_id=3",
            headers={"Authorization": "Bearer test-only"},
        )

    assert (response.status_code, response.data, response.headers["X-Plant"]) == (
        206, b"raw response", "demo"
    )


def test_actuator_command_keeps_body_and_writes_one_decision(tmp_path):
    plant = Flask("plant")
    command_body = b'{ "value": 1.0 }'

    @plant.get("/simulation/clock")
    def clock():
        return {"ticks": 17}

    @plant.post("/actuator/rack2-alarm/command")
    def command():
        assert request.get_data() == command_body
        return {"status": "applied"}

    log_path = tmp_path / "decisions.jsonl"
    with serve(plant) as controller:
        proxy = create_app(controller, log_path=log_path)
        response = proxy.test_client().post(
            "/actuator/rack2-alarm/command", data=command_body,
            content_type="application/json",
        )

    assert response.json == {"status": "applied"}
    [line] = log_path.read_text(encoding="utf-8").splitlines()
    entry = json.loads(line)
    assert entry["source"] == "agent"
    assert entry["command"] == {"name": "rack2-alarm", "value": 1}
    assert entry["action"] == "allow"
    assert entry["tick"] == 17
    assert entry["reason"] and entry["rule_id"]
    assert datetime.fromisoformat(entry["timestamp"]).utcoffset() is not None
    assert entry["latency_ms"] >= 0
