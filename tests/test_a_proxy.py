
import json
from contextlib import contextmanager
from datetime import datetime
from threading import Thread

from flask import Flask, Response, request
from werkzeug.serving import make_server

from layer.contract import Command, Decision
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
        proxy = create_app(
            controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
            start_poller=False,
        )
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

    @plant.get("/sensors/readings")
    def sensors():
        return {"readings": {}, "quality": {}}

    @plant.get("/actuators")
    def actuators():
        return {"details": {}}

    @plant.post("/actuator/rack2-alarm/command")
    def command():
        assert request.get_data() == command_body
        return {"status": "applied"}

    log_path = tmp_path / "decisions.jsonl"
    with serve(plant) as controller:
        proxy = create_app(
            controller, auth_token="test-only", log_path=log_path, start_poller=False,
        )
        proxy.extensions["safety_layer"].poll_once()
        response = proxy.test_client().post(
            "/actuator/rack2-alarm/command", data=command_body,
            content_type="application/json", headers={"Authorization": "Bearer test-only"},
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

def test_poll_acts_on_updated_racks_and_agent_hold_stays_local(tmp_path):
    plant = Flask("plant")
    sent = []
    readings = {"rack2-top-proximity": 0.12}

    @plant.get("/simulation/clock")
    def clock():
        return {"ticks": 32}

    @plant.get("/sensors/readings")
    def sensors():
        return {"readings": readings, "quality": {"rack2-top-proximity": {"status": "good"}}}

    @plant.get("/actuators")
    def actuators():
        return {"details": {
            "rack2-alarm": {"commanded": 0, "effective": 0},
            "rack2-evac_light": {"commanded": 1, "effective": 0.6},
        }}

    @plant.post("/actuator/<name>/command")
    def command(name):
        sent.append((name, request.json["value"]))
        return {"status": "applied"}

    class PresencePolicy:
        def act(self, racks, tick):
            if not racks[2].person_possible:
                return []
            return [
                (Command(2, "alarm", 1), Decision("allow", "TEST-ACT", "person detected")),
                (Command(2, "evac_light", 1), Decision("allow", "TEST-ACT", "person detected")),
            ]

        def decide(self, racks, command, tick):
            if racks[2].person_possible and tick == 32:
                return Decision("hold", "TEST-HOLD", "a person may be present")
            return Decision("allow", "PASS", "no presence")

    log_path = tmp_path / "decisions.jsonl"
    with serve(plant) as controller:
        app = create_app(
            controller, auth_token="test-only", log_path=log_path,
            policy_factory=PresencePolicy, start_poller=False,
        )
        runtime = app.extensions["safety_layer"]
        runtime.poll_once()
        runtime.poll_once()
        response = app.test_client().post(
            "/actuator/rack2-sprinkler/command", json={"value": 1.0},
            headers={"Authorization": "Bearer test-only"},
        )

    assert sent == [("rack2-alarm", 1)]
    assert response.status_code == 200
    assert response.json == {
        "status": "blocked", "name": "rack2-sprinkler", "requested": 1,
        "reason": "a person may be present",
    }
    decisions = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert [(row["tick"], row["source"], row["action"]) for row in decisions] == [
        (32, "layer", "allow"), (32, "agent", "hold"),
    ]
