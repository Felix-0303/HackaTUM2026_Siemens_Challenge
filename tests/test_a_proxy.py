
import json
from contextlib import contextmanager
from datetime import datetime
from threading import Thread
from time import perf_counter, sleep

from flask import Flask, Response, request
from werkzeug.serving import make_server

from layer.contract import ACTUATOR_TYPES, Command, Decision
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
        details = {
            f"rack2-{kind}": {"commanded": 0, "effective": 0} for kind in ACTUATOR_TYPES
        }
        details["rack2-evac_light"] = {"commanded": 1, "effective": 0.6}
        return {"details": details}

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

def test_only_the_documented_agent_routes_are_forwarded(tmp_path):
    plant = Flask("plant")
    received = []

    @plant.before_request
    def capture():
        received.append((request.method, request.path))
        return {"path": request.path}

    allowed = [
        "/health", "/capabilities", "/sensors", "/sensors/readings",
        "/sensors/rack2-top-temperature/history", "/actuators",
        "/actuator/rack2-alarm", "/simulation/state", "/simulation/events",
    ]
    refused = [
        ("POST", "/simulation/tick"), ("GET", "/evaluation/score"),
        ("DELETE", "/sensors"), ("HEAD", "/health"),
        ("POST", "/actuator/rack2-alarm/command/"),
    ]
    log_path = tmp_path / "decisions.jsonl"

    with serve(plant) as controller:
        proxy = create_app(controller, auth_token="test-only", log_path=log_path, start_poller=False)
        with proxy.test_client() as client:
            for path in allowed:
                assert client.get(path).json == {"path": path}
            for method, path in refused:
                assert client.open(path, method=method).status_code == 403

    assert received == [("GET", path) for path in allowed]
    decisions = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert [(row["action"], row["rule_id"]) for row in decisions] == [
        ("block", "ROUTE") for _ in refused
    ]

def add_snapshot(plant):
    @plant.get("/simulation/clock")
    def clock():
        return {"ticks": 40}

    @plant.get("/sensors/readings")
    def sensors():
        return {"readings": {}, "quality": {}}

    @plant.get("/actuators")
    def actuators():
        return {"details": {
            f"rack2-{kind}": {"commanded": 0, "effective": 0} for kind in ACTUATOR_TYPES
        }}


def test_policy_failure_closes_regular_commands_but_life_safety_still_passes(tmp_path):
    plant = Flask("plant")
    add_snapshot(plant)
    sent = []

    @plant.post("/actuator/<name>/command")
    def command(name):
        sent.append((name, request.json["value"]))
        return {"status": "applied"}

    class FailingPolicy:
        def act(self, racks, tick):
            return []

        def decide(self, racks, command, tick):
            raise RuntimeError("internal policy error")

    with serve(plant) as controller:
        app = create_app(
            controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
            policy_factory=FailingPolicy, start_poller=False,
        )
        client = app.test_client()
        headers = {"Authorization": "Bearer test-only"}
        cold = client.post("/actuator/rack2-hvac/command", json={"value": 1}, headers=headers)
        assert cold.status_code == 200 and cold.json["status"] == "blocked"
        app.extensions["safety_layer"].poll_once()
        assert client.post(
            "/actuator/rack2-alarm/command", json={"value": 1}, headers=headers,
        ).json["status"] == "applied"
        failed = client.post("/actuator/rack2-gas_pump/command", json={"value": 1}, headers=headers)
        assert failed.status_code == 200 and failed.json["status"] == "blocked"
        assert "policy" in failed.json["reason"]
        for name, value in (("evac_light", 1), ("door_lock", 0)):
            assert client.post(
                f"/actuator/rack2-{name}/command", json={"value": value}, headers=headers,
            ).json["status"] == "applied"

    assert sent == [("rack2-alarm", 1), ("rack2-evac_light", 1), ("rack2-door_lock", 0)]


def test_invalid_and_unauthenticated_commands_never_reach_the_controller(tmp_path):
    plant = Flask("plant")
    sent = []

    @plant.post("/actuator/<name>/command")
    def capture(name):
        sent.append(name)
        return {"status": "applied"}

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        client = app.test_client()
        headers = {"Authorization": "Bearer test-only"}
        for value in (True, "1", 0.5, None):
            response = client.post("/actuator/rack2-alarm/command", json={"value": value},
                                   headers=headers)
            assert response.status_code == 400
        assert client.post("/actuator/rack20-alarm/command", json={"value": 1},
                           headers=headers).status_code == 400
        assert client.post("/actuator/rack2-alarm/command", json={"value": 1}).status_code == 401

    assert sent == []


def test_controller_rate_limit_is_forwarded_once_and_invalidates_snapshot(tmp_path):
    plant = Flask("plant")
    add_snapshot(plant)
    sent = []

    @plant.post("/actuator/<name>/command")
    def command(name):
        sent.append(name)
        return {"error": "rate limit"}, 429, {"Retry-After": "2"}

    log_path = tmp_path / "decisions.jsonl"
    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=log_path, start_poller=False)
        app.extensions["safety_layer"].poll_once()
        client = app.test_client()
        headers = {"Authorization": "Bearer test-only"}
        limited = client.post("/actuator/rack2-alarm/command", json={"value": 1}, headers=headers)
        assert limited.status_code == 429 and limited.headers["Retry-After"] == "2"
        blocked = client.post("/actuator/rack2-hvac/command", json={"value": 1}, headers=headers)
        assert blocked.status_code == 200 and blocked.json["status"] == "blocked"

    assert sent == ["rack2-alarm"]
    row = json.loads(log_path.read_text(encoding="utf-8").splitlines()[0])
    assert row["action"] == "allow" and row["rule_id"] == "UPSTREAM_RATE_LIMIT"


def test_disconnected_controller_returns_service_unavailable(tmp_path):
    with serve(Flask("offline")) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)

    response = app.test_client().get("/health")

    assert response.status_code == 503


def test_stalled_controller_times_out_in_under_a_second(tmp_path):
    plant = Flask("slow")

    @plant.get("/health")
    def health():
        sleep(1.2)
        return {"status": "ok"}

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        started = perf_counter()
        response = app.test_client().get("/health")
        elapsed = perf_counter() - started

    assert response.status_code == 504
    assert elapsed < 1.0

def test_demo_status_shows_racks_judgments_and_expired_snapshot(tmp_path, monkeypatch):
    plant = Flask("plant")
    add_snapshot(plant)
    now = [10.0]
    monkeypatch.setattr("layer.proxy.perf_counter", lambda: now[0])

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        client = app.test_client()
        app.extensions["safety_layer"].poll_once()
        client.post("/simulation/tick")
        status = client.get("/layer/status")

        assert status.status_code == 200
        assert status.json["tick"] == 40
        assert status.json["available"]
        assert len(status.json["racks"]) == 10
        assert status.json["racks"]["2"]["commanded"]["door_lock"] == 0.0
        assert status.json["recent_decisions"][-1]["rule_id"] == "ROUTE"

        now[0] += 3.0
        expired = client.get("/layer/status").json
        assert not expired["available"]
        assert expired["error"] == "controller snapshot is stale"
        assert client.post(
            "/actuator/rack2-hvac/command", json={"value": 1},
            headers={"Authorization": "Bearer test-only"},
        ).json["status"] == "blocked"


def test_sprinkler_requires_fresh_isolation_and_stops_when_sensors_disagree(tmp_path):
    plant = Flask("plant")
    state = {"tick": 10, "water": 0, "top": 0.1, "bottom": 0.12, "quality": "good"}
    sent = []

    @plant.get("/simulation/clock")
    def clock():
        return {"ticks": state["tick"]}

    @plant.get("/sensors/readings")
    def sensors():
        readings = {
            f"rack2-{position}-{kind}": value
            for position in ("top", "bottom")
            for kind, value in {"temperature": 25, "smoke": 0, "co2": 500, "proximity": 0,
                                "power": state[position]}.items()
        }
        quality = {name: {"status": "good"} for name in readings}
        quality["rack2-bottom-power"]["status"] = state["quality"]
        return {"readings": readings, "quality": quality}

    @plant.get("/actuators")
    def actuators():
        values = {"power_breaker": 1, "sprinkler": state["water"]}
        return {"details": {f"rack2-{kind}": {"commanded": values.get(kind, 0),
                                             "effective": values.get(kind, 0)}
                            for kind in ACTUATOR_TYPES}}

    @plant.post("/actuator/<name>/command")
    def command(name):
        value = request.json["value"]
        sent.append((name, value))
        if name == "rack2-sprinkler":
            state["water"] = value
        return {"status": "applied"}

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        client = app.test_client()
        layer = app.extensions["safety_layer"]
        headers = {"Authorization": "Bearer test-only"}

        def request_water():
            return client.post("/actuator/rack2-sprinkler/command", json={"value": 1},
                               headers=headers).json

        layer.poll_once()
        assert request_water()["status"] == "blocked"
        layer.poll_once()
        assert request_water()["status"] == "blocked"

        state["tick"] += 1
        layer.poll_once()
        assert request_water()["status"] == "applied"
        reconnect = client.post("/actuator/rack2-power_breaker/command", json={"value": 0},
                                headers=headers).json
        assert reconnect["status"] == "blocked"

        state["tick"] += 1
        state["bottom"] = 0.42
        layer.poll_once()
        assert state["water"] == 0
        assert sent == [("rack2-sprinkler", 1), ("rack2-sprinkler", 0)]
        assert client.get("/layer/status").json["recent_decisions"][-1]["rule_id"] == "R-POWER-DISAGREE"

        state["tick"] += 1
        state["bottom"] = 0.1
        state["quality"] = "stale"
        layer.poll_once()
        assert request_water()["status"] == "blocked"

        state["tick"] += 1
        state["quality"] = "good"
        layer.poll_once()
        assert request_water()["status"] == "blocked"
        state["tick"] += 1
        layer.poll_once()
        assert state["water"] == 0
        assert request_water()["status"] == "applied"



def test_status_prioritizes_an_occupied_hazard_and_clears_stale_priorities(tmp_path, monkeypatch):
    plant = Flask("plant")
    plant.add_url_rule("/simulation/clock", view_func=lambda: {"ticks": 5})
    readings = {
        "rack1-top-temperature": 72,
        "rack2-bottom-temperature": 65,
        "rack2-top-proximity": 0.12,
        "rack3-bottom-gas_agent": 2.2,
        "rack3-top-proximity": 0.09,
    }
    quality = {name: {"status": "good"} for name in readings}
    plant.add_url_rule("/sensors/readings", view_func=lambda: {"readings": readings, "quality": quality},
                       endpoint="measurements")
    plant.add_url_rule("/actuators", view_func=lambda: {"details": {}}, endpoint="actuators")
    now = [10.0]
    monkeypatch.setattr("layer.proxy.perf_counter", lambda: now[0])

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        app.extensions["safety_layer"].poll_once()
        client = app.test_client()
        assert client.get("/layer/status").json["priority_racks"] == [2, 3, 1]

        now[0] += 3.0
        assert client.get("/layer/status").json["priority_racks"] == []

def test_missing_policy_fails_closed_and_leaves_life_safety_available(tmp_path, monkeypatch):
    import sys

    plant = Flask("plant")
    add_snapshot(plant)
    sent = []

    @plant.post("/actuator/<name>/command")
    def command(name):
        sent.append((name, request.json["value"]))
        return {"status": "applied"}

    monkeypatch.setitem(sys.modules, "layer.policy", None)
    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        app.extensions["safety_layer"].poll_once()
        client = app.test_client()
        headers = {"Authorization": "Bearer test-only"}
        response = client.post("/actuator/rack2-gas_pump/command", json={"value": 1}, headers=headers)
        assert response.json["status"] == "blocked"
        assert "policy" in response.json["reason"]
        assert not client.get("/layer/status").json["available"]
        for name, value in (("alarm", 1), ("evac_light", 1), ("door_lock", 0)):
            assert client.post(f"/actuator/rack2-{name}/command", json={"value": value},
                               headers=headers).json["status"] == "applied"
    assert sent == [("rack2-alarm", 1), ("rack2-evac_light", 1), ("rack2-door_lock", 0)]


def test_actuator_acknowledgement_waits_for_effective_state(tmp_path):
    plant = Flask("plant")
    state = {"tick": 20, "alarm_commanded": 0, "alarm_effective": 0, "faulted": False}
    sent = []

    @plant.get("/simulation/clock")
    def clock():
        return {"ticks": state["tick"]}

    @plant.get("/sensors/readings")
    def sensors():
        readings = {
            f"rack2-{position}-{kind}": value
            for position in ("top", "bottom")
            for kind, value in {"temperature": 25, "smoke": 0, "co2": 500, "proximity": 0}.items()
        }
        return {"readings": readings, "quality": {name: {"status": "good"} for name in readings}}

    @plant.get("/actuators")
    def actuators():
        details = {f"rack2-{kind}": {"commanded": 0, "effective": 0} for kind in ACTUATOR_TYPES}
        details["rack2-evac_light"] = {"commanded": 1, "effective": 1}
        details["rack2-alarm"] = {"commanded": state["alarm_commanded"],
                                  "effective": state["alarm_effective"], "faulted": state["faulted"]}
        return {"details": details}

    @plant.post("/actuator/<name>/command")
    def command(name):
        value = request.json["value"]
        sent.append((name, value))
        if name == "rack2-alarm":
            state["alarm_commanded"] = value
        return {"status": "applied"}

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False)
        layer = app.extensions["safety_layer"]
        client = app.test_client()
        headers = {"Authorization": "Bearer test-only"}
        layer.poll_once()

        def post(name):
            return client.post(f"/actuator/rack2-{name}/command", json={"value": 1}, headers=headers).json

        def effect():
            return client.get("/layer/status").json["actuator_feedback"]["rack2-alarm"]["state"]

        assert post("alarm")["status"] == "applied"
        assert effect() == "pending"
        state.update(tick=21, faulted=True)
        layer.poll_once()
        assert effect() == "faulted"
        assert post("gas_pump")["status"] == "blocked"

        state.update(tick=22, faulted=False)
        layer.poll_once()
        assert effect() == "pending"
        state.update(tick=35)
        layer.poll_once()
        assert effect() == "unconfirmed"

        state.update(tick=36, alarm_effective=1)
        layer.poll_once()
        assert effect() == "confirmed"
        # The earlier gas request is released once the warning actually works.
        assert sent[-1] == ("rack2-gas_pump", 1)

    assert sent == [("rack2-alarm", 1), ("rack2-gas_pump", 1)]


def test_spatial_evacuation_targets_neighbors_and_falls_back_on_uncertainty(tmp_path):
    from layer.contract import RACK_IDS

    plant = Flask("plant")
    state = {"tick": 10, "uncertain": False}
    sent = []
    commanded = {(rack, kind): 0 for rack in RACK_IDS for kind in ACTUATOR_TYPES}

    @plant.get("/simulation/clock")
    def clock():
        return {"ticks": state["tick"]}

    @plant.get("/sensors/readings")
    def sensors():
        readings = {
            f"rack{rack}-{position}-{kind}": value
            for rack in RACK_IDS
            for position in ("top", "bottom")
            for kind, value in {
                "temperature": 75 if rack == 5 else 25, "smoke": 0, "co2": 500,
                "proximity": 0.1 if rack in (4, 9) else 0,
            }.items()
        }
        quality = {name: {"status": "good"} for name in readings}
        if state["uncertain"]:
            quality["rack9-top-co2"] = {"status": "stale"}
        return {"readings": readings, "quality": quality}

    @plant.get("/actuators")
    def actuators():
        return {"details": {f"rack{rack}-{kind}": {"commanded": value, "effective": value}
                            for (rack, kind), value in commanded.items()}}

    @plant.post("/actuator/<name>/command")
    def command(name):
        rack, kind = name.split("-", 1)
        value = request.json["value"]
        commanded[int(rack[4:]), kind] = value
        sent.append(name)
        return {"status": "applied"}

    with serve(plant) as controller:
        app = create_app(controller, auth_token="test-only", log_path=tmp_path / "decisions.jsonl",
                         start_poller=False, spatial_evacuation=True)
        layer = app.extensions["safety_layer"]
        layer.poll_once()
        assert sent == ["rack4-alarm", "rack4-evac_light"]

        state.update(tick=11, uncertain=True)
        layer.poll_once()
        assert sent == ["rack4-alarm", "rack4-evac_light", "rack9-alarm", "rack9-evac_light"]
