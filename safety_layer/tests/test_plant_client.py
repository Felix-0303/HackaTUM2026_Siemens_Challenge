import pytest
import requests

from safety_layer.plant_client import PlantClient, PlantError


class Response:
    def __init__(self, status=200, payload=None, content=b"{}"):
        self.status_code = status
        self.content = content
        self.headers = {"Content-Type": "application/json"}
        self._payload = payload

    def json(self):
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


def client_returning(monkeypatch, outcome, calls=None):
    def fake_request(method, url, **kwargs):
        if calls is not None:
            calls.append((method, url, kwargs))
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(requests, "request", fake_request)
    return PlantClient("http://127.0.0.1:6060/", "token", timeout=1.0, command_timeout=4.0)


def test_reads_use_the_short_timeout(monkeypatch):
    calls = []
    client = client_returning(monkeypatch, Response(payload={}), calls)

    client.readings()

    assert calls[0][2]["timeout"] == 1.0


def test_command_posts_value_with_bearer_token(monkeypatch):
    calls = []
    client = client_returning(monkeypatch, Response(payload={"status": "applied"}), calls)

    assert client.command("rack1-alarm", 1) == {"status": "applied"}
    method, url, kwargs = calls[0]
    assert (method, url) == ("POST", "http://127.0.0.1:6060/actuator/rack1-alarm/command")
    assert kwargs["json"] == {"value": 1}
    assert kwargs["headers"]["Authorization"] == "Bearer token"
    assert kwargs["timeout"] == 4.0


@pytest.mark.parametrize(
    "outcome",
    [requests.ConnectionError(), Response(status=500, payload={}), Response(payload=None)],
)
def test_failures_become_plant_errors(monkeypatch, outcome):
    client = client_returning(monkeypatch, outcome)

    with pytest.raises(PlantError):
        client.readings()


def test_forward_get_returns_upstream_response_unchanged(monkeypatch):
    client = client_returning(monkeypatch, Response(status=404, content=b"nope"))

    assert client.forward_get("actuators", {}) == (404, b"nope", "application/json")
