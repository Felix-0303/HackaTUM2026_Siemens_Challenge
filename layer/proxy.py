
"""Flask gateway for the simulated datacenter controller."""

import os
import re
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from threading import Lock, Thread
from time import perf_counter, sleep
from urllib.parse import quote

import requests
from flask import Flask, Response, jsonify, request

from .contract import Command, Decision
from .log import DecisionLog
from .perception import RackPerception
from .perception_config import CONTROLLER_TIMEOUT_SECONDS, POLL_INTERVAL_SECONDS


ROOT = Path(__file__).resolve().parents[1]
COMMAND_PATH = re.compile(r"/actuator/([^/]+)/command")
ACTUATOR_NAME = re.compile(r"rack(10|[1-9])-([a-z_]+)")
LIFE_SAFETY = frozenset({("alarm", 1), ("evac_light", 1), ("door_lock", 0)})
HOP_HEADERS = frozenset({
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailer", "transfer-encoding", "upgrade",
})


def load_environment():
    """Use the repository's .env as defaults for the process environment."""
    env_file = ROOT / ".env"
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            key, separator, value = line.strip().partition("=")
            if separator and key and not key.startswith("#") and value:
                os.environ.setdefault(key.strip(), value.strip())


def end_to_end_headers(headers, *, exclude=()):
    excluded = set(HOP_HEADERS).union(exclude)
    for key, value in headers:
        if key.lower() == "connection":
            excluded.update(item.strip().lower() for item in value.split(","))
    return [(key, value) for key, value in headers if key.lower() not in excluded]


def request_target():
    raw = request.environ.get("RAW_URI") or request.environ.get("REQUEST_URI")
    if raw and raw.startswith("/"):
        return raw
    path = quote(request.path, safe="/:@!$&'()*+,;=-._~")
    query = request.query_string.decode("ascii")
    return f"{path}?{query}" if query else path


def parse_command(name, payload):
    match = ACTUATOR_NAME.fullmatch(name)
    if not match or not isinstance(payload, dict):
        return None
    value = payload.get("value")
    if type(value) not in (int, float) or value not in (0, 1):
        return None
    try:
        return Command(int(match[1]), match[2], int(value))
    except ValueError:
        return None


class Controller:
    def __init__(self, url):
        self.url = url.rstrip("/")

    @contextmanager
    def send(self, method, target, **kwargs):
        with requests.Session() as session:
            session.trust_env = False
            session.headers.clear()
            with session.request(
                method, self.url + target, allow_redirects=False, stream=True,
                timeout=CONTROLLER_TIMEOUT_SECONDS, **kwargs,
            ) as upstream:
                yield upstream

    def get_json(self, target, authorization):
        headers = {"Authorization": authorization} if authorization else {}
        with self.send("GET", target, headers=headers) as upstream:
            upstream.raise_for_status()
            return upstream.json()

    def post_command(self, command, authorization):
        headers = {"Authorization": authorization} if authorization else {}
        with self.send(
            "POST", f"/actuator/{command.name}/command",
            headers=headers, json={"value": command.value},
        ) as upstream:
            upstream.raise_for_status()
            return upstream.json()

    def forward(self):
        headers = dict(end_to_end_headers(
            list(request.headers), exclude=("host", "content-length"),
        ))
        with self.send(
            request.method, request_target(), headers=headers, data=request.get_data(),
        ) as upstream:
            body = upstream.raw.read(decode_content=False)
            response_headers = end_to_end_headers(list(upstream.raw.headers.items()))
            response = Response(body, status=upstream.status_code, headers=response_headers)
            if "Content-Type" not in upstream.headers:
                response.headers.pop("Content-Type", None)
            return response


class PassThroughPolicy:
    """Keep the proxy runnable while the optional policy module is absent."""

    def decide(self, racks, command, tick):
        return Decision("allow", "PASS", "pass-through policy")

    def act(self, racks, tick):
        return []


def make_policy():
    try:
        from .policy import SafetyPolicy
    except ModuleNotFoundError as error:
        if error.name != f"{__package__}.policy":
            raise
        return PassThroughPolicy()
    return SafetyPolicy()


def is_life_safety(command):
    return (command.actuator, command.value) in LIFE_SAFETY


class SafetyLayer:
    """Serialize the plant snapshot, policy calls, writes and decision log."""

    def __init__(self, controller, auth_token, log, policy_factory):
        self.controller = controller
        self.authorization = f"Bearer {auth_token}" if auth_token else None
        self.log = log
        self.lock = Lock()
        self.policy_factory = policy_factory
        self.policy = policy_factory()
        self.perception = RackPerception()
        self.racks = {}
        self.tick = None
        self.available = False

    def poll_once(self):
        """Take one snapshot and evaluate autonomous actions for a new plant tick."""
        with self.lock:
            try:
                tick = self.controller.get_json("/simulation/clock", self.authorization)["ticks"]
                if type(tick) is not int or tick < 0:
                    raise ValueError("invalid controller tick")
                if tick == self.tick:
                    return
                snapshot = self.controller.get_json("/sensors/readings", self.authorization)
                readings, quality = snapshot["readings"], snapshot["quality"]
                actuators = self.controller.get_json("/actuators", self.authorization)["details"]
                if not all(isinstance(mapping, dict) for mapping in (readings, quality, actuators)):
                    raise ValueError("invalid controller snapshot")
            except (requests.RequestException, KeyError, TypeError, ValueError):
                self.available = False
                return

            if self.tick is not None and tick < self.tick:
                self.perception = RackPerception()
                self.policy = self.policy_factory()
            self.racks = self.perception.update(readings, quality, actuators, tick)
            self.tick = tick
            self.available = True

            for command, decision in self.policy.act(self.racks, tick):
                if self.racks[command.rack_id].commanded.get(command.actuator) == command.value:
                    continue
                self.send_action(command, decision)

    def poll_forever(self):
        while True:
            started = perf_counter()
            self.poll_once()
            sleep(max(0, POLL_INTERVAL_SECONDS - (perf_counter() - started)))

    def send_action(self, command, decision):
        started = perf_counter()
        try:
            result = self.controller.post_command(command, self.authorization)
            if result.get("status") == "applied":
                self.remember_command(command)
        except (requests.RequestException, ValueError, AttributeError):
            self.available = False
            decision = Decision("block", "UPSTREAM", "controller did not confirm the command")
        self.record("layer", command, decision, started)

    def remember_command(self, command):
        rack = self.racks.get(command.rack_id)
        if rack is not None:
            commanded = {**rack.commanded, command.actuator: float(command.value)}
            self.racks[command.rack_id] = replace(rack, commanded=commanded)

    def record(self, source, command, decision, started):
        self.log.record(
            tick=self.tick, source=source, command=command, decision=decision,
            latency_ms=(perf_counter() - started) * 1000,
        )

    def agent_command(self, name):
        started = perf_counter()
        command = parse_command(name, request.get_json(silent=True))
        if command is None:
            decision = Decision("block", "INVALID", "expected a rack actuator and numeric 0 or 1")
            self.record("agent", command, decision, started)
            return jsonify(error=decision.reason), 400

        if self.available:
            decision = self.policy.decide(self.racks, command, self.tick)
        elif is_life_safety(command):
            decision = Decision("allow", "LS-1", "life-safety command")
        else:
            decision = Decision("block", "R-DATA", "controller snapshot is unavailable")

        if decision.action != "allow":
            self.record("agent", command, decision, started)
            return jsonify(
                status="blocked", name=command.name, requested=command.value, reason=decision.reason,
            )

        response = self.controller.forward()
        result = response.get_json(silent=True)
        if isinstance(result, dict) and result.get("status") == "applied":
            self.remember_command(command)
        self.record("agent", command, decision, started)
        return response


def create_app(
    controller_url=None, *, auth_token=None, log_path=None,
    policy_factory=make_policy, start_poller=True,
):
    """Create the proxy and start its single poller for the live controller."""
    load_environment()
    app = Flask(__name__, static_folder=None)
    controller = Controller(controller_url or os.environ["CONTROLLER_URL"])
    if auth_token is None:
        auth_token = os.environ.get("CONTROLLER_AUTH_TOKEN")
    log = DecisionLog(Path(log_path or ROOT / "logs" / "decisions.jsonl"))
    layer = SafetyLayer(controller, auth_token, log, policy_factory)
    app.extensions["safety_layer"] = layer

    @app.before_request
    def forward():
        with layer.lock:
            match = COMMAND_PATH.fullmatch(request.path) if request.method == "POST" else None
            return layer.agent_command(match[1]) if match else controller.forward()

    if start_poller:
        Thread(target=layer.poll_forever, name="plant-poller", daemon=True).start()
    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ["PROXY_PORT"]), use_reloader=False)
