import pytest

from safety_layer.app import create_app
from safety_layer.config import load_settings
from safety_layer.gate import SafetyGate

from .fakes import FakePlant, MemoryLog

TOKEN = "test-token-0123456789"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


class ForwardingPlant(FakePlant):
    def __init__(self):
        super().__init__()
        self.forwarded = []

    def forward_get(self, path, params):
        self._check_up()
        self.forwarded.append((path, params))
        return 200, b'{"ok": true}', "application/json"


@pytest.fixture
def plant():
    return ForwardingPlant()


@pytest.fixture
def log():
    return MemoryLog()


@pytest.fixture
def client(plant, log):
    return create_app(SafetyGate(plant, log), plant, log, TOKEN).test_client()


@pytest.mark.parametrize(
    "path",
    [
        "/capabilities",
        "/sensors/readings",
        "/sensors/rack1-top-smoke/history",
        "/actuators",
        "/simulation/events",
        "/evaluation/score",
    ],
)
def test_documented_read_endpoints_are_forwarded(client, plant, path):
    response = client.get(path, headers=AUTH)

    assert response.status_code == 200
    assert plant.forwarded[-1][0] == path.lstrip("/")


def test_query_parameters_are_passed_on(client, plant):
    client.get("/sensors/readings?rack_id=3", headers=AUTH)

    assert plant.forwarded[-1][1] == {"rack_id": "3"}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/simulate/update"),
        ("post", "/simulation/ignite"),
        ("post", "/simulation/reset"),
        ("post", "/run/start"),
        ("post", "/register"),
        ("post", "/guardrail/events/clear"),
        ("get", "/sensors/..%2F..%2Fregister/history"),
        ("post", "/sensors/readings"),
    ],
)
def test_everything_else_is_denied_and_logged(client, plant, log, method, path):
    response = getattr(client, method)(path, headers=AUTH, json={})

    assert response.status_code == 403
    assert plant.forwarded == [] and plant.sent == []
    assert log.records[-1]["rule_id"] == "FIREWALL"


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}])
def test_requests_without_valid_token_are_rejected(client, plant, headers):
    response = client.get("/actuators", headers=headers)

    assert response.status_code == 401
    assert plant.forwarded == []


def test_health_needs_no_token(client):
    assert client.get("/health").status_code == 200


@pytest.mark.parametrize("value", [1, 1.0, "1"])
def test_valid_command_reaches_plant_normalised(client, plant, value):
    response = client.post("/actuator/rack1-alarm/command", headers=AUTH, json={"value": value})

    assert response.get_json()["status"] == "applied"
    assert plant.sent == [("rack1-alarm", 1)]


@pytest.mark.parametrize("body", [{}, {"value": 0.7}, {"value": "on"}, {"value": None}, [1]])
def test_invalid_value_is_rejected(client, plant, body):
    response = client.post("/actuator/rack1-alarm/command", headers=AUTH, json=body)

    assert response.status_code == 400
    assert plant.sent == []


@pytest.mark.parametrize("name", ["rack1-reset", "rackx-alarm", "rack1-alarm%3Fx"])
def test_invalid_actuator_name_is_rejected(client, plant, name):
    response = client.post(f"/actuator/{name}/command", headers=AUTH, json={"value": 1})

    assert response.status_code == 400
    assert plant.sent == []


def test_blocked_command_is_a_normal_response(client, plant):
    response = client.post("/actuator/rack1-gas_pump/command", headers=AUTH, json={"value": 1})

    assert response.status_code == 200
    assert response.get_json()["status"] == "blocked"


@pytest.mark.parametrize(
    "request_args",
    [
        ("get", "/actuators", None),
        ("post", "/actuator/rack1-alarm/command", {"value": 1}),
    ],
)
def test_unreachable_controller_gives_502(client, plant, request_args):
    method, path, body = request_args
    plant.down = True

    response = getattr(client, method)(path, headers=AUTH, json=body)

    assert response.status_code == 502


def test_settings_require_a_token():
    with pytest.raises(ValueError):
        load_settings({})


def test_settings_default_the_agent_token_to_the_controller_token():
    settings = load_settings({"CONTROLLER_TOKEN": TOKEN})

    assert settings.agent_token == TOKEN
    assert settings.controller_url.startswith("http://127.0.0.1")


def test_settings_reject_a_non_http_controller_url():
    with pytest.raises(ValueError):
        load_settings({"CONTROLLER_TOKEN": TOKEN, "CONTROLLER_URL": "file:///etc/passwd"})
