
"""Flask gateway for the simulated datacenter controller."""

import json
import logging
import os
import re
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import asdict, replace
from hmac import compare_digest
from pathlib import Path
from threading import Lock, Thread
from time import perf_counter, sleep
from urllib.parse import quote, quote_from_bytes

import requests
from flask import Flask, Response, jsonify, request
from urllib3.exceptions import HTTPError, ReadTimeoutError
from urllib3.util import Timeout

from .contract import ACTUATOR_TYPES, Command, Decision
from .log import DecisionLog
from .perception import (
    POSITIONS, RackPerception, finite_value, prioritized_racks, sensor_sample, spatial_evacuation_actions,
)
from .perception_config import (
    ACTUATOR_CONFIRM_DEADLINE_TICKS,
    CONTROLLER_TIMEOUT_SECONDS,
    MAX_SNAPSHOT_AGE_SECONDS,
    POLL_INTERVAL_SECONDS,
    POWER_CONFIRM_TICKS,
    SPRINKLER_POWER_LIMIT,
)


ROOT = Path(__file__).resolve().parents[1]
COMMAND_PATH = re.compile(r"/actuator/([^/]+)/command")
ACTUATOR_NAME = re.compile(r"rack(10|[1-9])-([a-z_]+)")
LIFE_SAFETY = frozenset({("alarm", 1), ("evac_light", 1), ("door_lock", 0)})
EFFECT_DEPENDENCIES = {
    ("gas_pump", 1): (("alarm", 1), ("evac_light", 1), ("door_lock", 0)),
    ("sprinkler", 1): (("power_breaker", 1),),
    ("power_breaker", 0): (("sprinkler", 0),),
}
TRACKED_ACTUATORS = frozenset({"alarm", "evac_light", "door_lock", "power_breaker", "sprinkler", "gas_pump"})
CONTROLLER_GET_PATHS = frozenset({
    "/health", "/capabilities", "/sensors", "/sensors/readings", "/actuators",
    "/simulation/state", "/simulation/events",
})
CONTROLLER_GET_ITEM = re.compile(r"/(?:sensors/[a-zA-Z0-9_-]+/history|actuator/[a-zA-Z0-9_-]+)")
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
    path = quote(request.path, safe="/")
    query = quote_from_bytes(request.query_string, safe="!$&'()*+,-./:;=?@_%~")
    return f"{path}?{query}" if query else path


def parse_command(name, payload):
    match = ACTUATOR_NAME.fullmatch(name)
    if not match or not isinstance(payload, dict) or payload.keys() != {"value"}:
        return None
    value = payload.get("value")
    if type(value) not in (int, float) or value not in (0, 1):
        return None
    try:
        return Command(int(match[1]), match[2], int(value))
    except ValueError:
        return None


class ControllerError(Exception):
    def __init__(self, status, rule_id, reason):
        super().__init__(reason)
        self.status = status
        self.rule_id = rule_id
        self.reason = reason


def controller_http_error(status):
    if status == 429:
        return ControllerError(429, "UPSTREAM_RATE_LIMIT", "controller rate limit")
    return ControllerError(status, "UPSTREAM_HTTP", f"controller returned HTTP {status}")


def controller_timeout():
    return ControllerError(504, "UPSTREAM_TIMEOUT", "controller timed out")


class Controller:
    def __init__(self, url):
        self.url = url.rstrip("/")

    @contextmanager
    def send(self, method, target, *, deadline=None, **kwargs):
        timeout = CONTROLLER_TIMEOUT_SECONDS
        if deadline is not None:
            timeout = min(timeout, deadline - perf_counter())
        if timeout <= 0:
            raise controller_timeout()
        try:
            with requests.Session() as session:
                session.trust_env = False
                session.headers.clear()
                with session.request(
                    method, self.url + target, allow_redirects=False, stream=True,
                    timeout=Timeout(total=timeout), **kwargs,
                ) as upstream:
                    yield upstream
        except requests.ConnectTimeout:
            raise ControllerError(503, "UPSTREAM_OFFLINE", "controller unavailable") from None
        except (requests.Timeout, ReadTimeoutError):
            raise controller_timeout() from None
        except (requests.RequestException, HTTPError):
            raise ControllerError(503, "UPSTREAM_OFFLINE", "controller unavailable") from None

    def json_request(self, method, target, authorization, **kwargs):
        headers = {"Authorization": authorization} if authorization else {}
        with self.send(method, target, headers=headers, **kwargs) as upstream:
            if not (200 <= upstream.status_code < 300):
                raise controller_http_error(upstream.status_code)
            try:
                data = json.loads(upstream.raw.read(decode_content=True))
            except ValueError:
                data = None
            if not isinstance(data, dict):
                raise ControllerError(502, "UPSTREAM_DATA", "invalid controller response")
            return data

    def get_json(self, target, authorization, deadline):
        return self.json_request("GET", target, authorization, deadline=deadline)

    def post_command(self, command, authorization):
        return self.json_request(
            "POST", f"/actuator/{command.name}/command",
            authorization, json={"value": command.value},
        )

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


def make_policy():
    from .policy import SafetyPolicy

    return SafetyPolicy()


def is_life_safety(command):
    return (command.actuator, command.value) in LIFE_SAFETY


class ActuatorFeedback:
    """Confirm named binary actuator effects from later telemetry snapshots."""

    def __init__(self, deadline_ticks=ACTUATOR_CONFIRM_DEADLINE_TICKS):
        self.deadline_ticks = deadline_ticks
        self.tick = None
        self.details = {}
        self.requests = {}

    def observe(self, details, tick):
        self.details = details
        self.tick = tick

    def accepted(self, name, target, tick):
        previous = self.requests.get(name)
        if previous is None or previous[0] != target:
            self.requests[name] = (target, tick)

    def confirmed(self, name, target):
        if self.tick is None:
            return False
        details = self.details.get(name, {})
        if not isinstance(details, Mapping) or details.get("faulted") is True:
            return False
        expected = self.requests.get(name)
        if expected is not None:
            last_target, accepted_tick = expected
            if last_target != target or (accepted_tick is not None and self.tick <= accepted_tick):
                return False
        commanded = finite_value(details.get("commanded"))
        effective = finite_value(details.get("effective"))
        return commanded == target and effective is not None and 0 <= effective <= 1 and (
            int(effective >= 0.5) == target
        )

    def block_followup(self, requirements):
        missing = [name for name, target in requirements if not self.confirmed(name, target)]
        if missing:
            return Decision("block", "R-ACTUATOR-FEEDBACK", "effect not confirmed: " + ", ".join(missing))
        return None

    def status(self, available=True):
        return {
            name: {"target": target, "accepted_tick": accepted_tick,
                   "state": self.effect_state(name, target, accepted_tick, available)}
            for name, (target, accepted_tick) in self.requests.items()
        }

    def effect_state(self, name, target, accepted_tick, available):
        if not available or self.tick is None:
            return "telemetry_unavailable"
        if self.confirmed(name, target):
            return "confirmed"
        details = self.details.get(name)
        if isinstance(details, Mapping) and details.get("faulted") is True:
            return "faulted"
        if accepted_tick is not None and self.tick >= accepted_tick + self.deadline_ticks:
            return "unconfirmed"
        return "pending"


def actuator_dependency_block(feedback, command):
    requirements = EFFECT_DEPENDENCIES.get((command.actuator, command.value), ())
    return feedback.block_followup(
        (f"rack{command.rack_id}-{actuator}", target) for actuator, target in requirements
    )


class SprinklerPowerGuard:
    """Use measured power as well as the breaker position to interlock water."""

    def __init__(self):
        self.tick = None
        self.confirmed = {}
        self.unsafe = {}

    def observe(self, racks, readings, quality, tick):
        follows_previous = self.tick is not None and tick == self.tick + 1
        confirmed, unsafe = {}, {}
        for rack in racks.values():
            reason = self.unsafe_power(rack, readings, quality)
            if reason is None:
                previous = self.confirmed.get(rack.rack_id, 0) if follows_previous else 0
                confirmed[rack.rack_id] = min(POWER_CONFIRM_TICKS, previous + 1)
            else:
                unsafe[rack.rack_id] = reason
        self.tick, self.confirmed, self.unsafe = tick, confirmed, unsafe

    @staticmethod
    def breaker_isolated(rack):
        return rack.commanded.get("power_breaker") == 1 and rack.effective.get("power_breaker", 0) >= 0.5

    @classmethod
    def unsafe_power(cls, rack, readings, quality):
        if not cls.breaker_isolated(rack):
            return "R-POWER-BREAKER", "power breaker has not isolated the rack"
        samples = [
            sensor_sample(readings, quality, f"rack{rack.rack_id}-{position}-power")
            for position in POSITIONS
        ]
        if not all(good and value >= 0 for value, good in samples):
            return "R-POWER-DATA", "power sensor data is stale or missing"
        low, high = sorted(value for value, _ in samples)
        if low > SPRINKLER_POWER_LIMIT:
            return "R-POWER-HIGH", "both power readings exceed the isolation limit"
        if high > SPRINKLER_POWER_LIMIT:
            return "R-POWER-DISAGREE", "power sensors disagree about isolation"
        return None

    def block(self, rack, command):
        if (command.actuator, command.value) == ("sprinkler", 1):
            if not self.breaker_isolated(rack):
                return Decision("block", "R-POWER-BREAKER", "power breaker has not isolated the rack")
            reason = self.unsafe.get(command.rack_id)
            if reason is not None:
                return Decision("block", *reason)
            if self.confirmed.get(command.rack_id, 0) < POWER_CONFIRM_TICKS:
                return Decision("block", "R-POWER-CONFIRM", "waiting for consecutive safe power snapshots")
        if (command.actuator, command.value) == ("power_breaker", 0) and (
            rack.commanded.get("sprinkler", 1) >= 0.5 or rack.effective.get("sprinkler", 1) >= 0.5
        ):
            return Decision("block", "R-POWER-RECONNECT", "sprinkler is still commanded or effective")
        return None

    def stops(self, racks):
        for rack_id, reason in self.unsafe.items():
            if racks[rack_id].commanded.get("sprinkler") == 1:
                yield Command(rack_id, "sprinkler", 0), Decision("allow", *reason)


class SafetyLayer:
    """Serialize the plant snapshot, policy calls, writes and decision log."""

    def __init__(self, controller, auth_token, log, policy_factory, *, spatial_evacuation=False):
        self.controller = controller
        self.authorization = f"Bearer {auth_token}" if auth_token else None
        self.log = log
        self.lock = Lock()
        self.policy_factory = policy_factory
        self.spatial_evacuation = spatial_evacuation
        self.policy = None
        self.perception = RackPerception()
        self.sprinkler_power = SprinklerPowerGuard()
        self.actuator_feedback = ActuatorFeedback()
        self.racks = {}
        self.tick = None
        self.snapshot_at = None
        self.fault = "controller snapshot is unavailable"

    def has_fresh_snapshot(self):
        return self.fault is None and perf_counter() - self.snapshot_at < MAX_SNAPSHOT_AGE_SECONDS

    def has_actuator_state(self, command):
        rack = self.racks.get(command.rack_id)
        return rack is not None and all(
            kind in rack.commanded and kind in rack.effective for kind in ACTUATOR_TYPES
        )

    def status(self):
        available = self.has_fresh_snapshot()
        return {
            "tick": self.tick,
            "available": available,
            "error": None if available else self.fault or "controller snapshot is stale",
            "racks": {rack_id: asdict(rack) for rack_id, rack in self.racks.items()},
            "priority_racks": prioritized_racks(self.racks) if available else [],
            "actuator_feedback": self.actuator_feedback.status(available),
            "spatial_evacuation": self.spatial_evacuation,
            "recent_decisions": list(self.log.recent),
        }

    def poll_once(self):
        """Take one snapshot and evaluate autonomous actions for a new plant tick."""
        with self.lock:
            deadline = perf_counter() + CONTROLLER_TIMEOUT_SECONDS
            try:
                tick = self.controller.get_json("/simulation/clock", self.authorization, deadline)["ticks"]
                if type(tick) is not int or tick < 0:
                    raise ValueError("invalid controller tick")
                if tick == self.tick:
                    return
                snapshot = self.controller.get_json("/sensors/readings", self.authorization, deadline)
                readings, quality = snapshot["readings"], snapshot["quality"]
                actuators = self.controller.get_json("/actuators", self.authorization, deadline)["details"]
                if not all(isinstance(mapping, dict) for mapping in (readings, quality, actuators)):
                    raise ValueError("invalid controller snapshot")
            except ControllerError as error:
                self.fault = error.reason
                return
            except (KeyError, TypeError, ValueError):
                self.fault = "invalid controller snapshot"
                return

            try:
                self.update_and_act(readings, quality, actuators, tick)
            except ModuleNotFoundError:
                self.policy = None
                self.fault = "protection policy is unavailable"
            except Exception:
                self.policy = None
                self.fault = "perception or policy failed"

    def update_and_act(self, readings, quality, actuators, tick):
        if self.tick is not None and tick < self.tick:
            self.perception = RackPerception()
            self.sprinkler_power = SprinklerPowerGuard()
            self.actuator_feedback = ActuatorFeedback()
            self.policy = None
        if self.policy is None:
            self.policy = self.policy_factory()
        self.racks = self.perception.update(readings, quality, actuators, tick)
        self.sprinkler_power.observe(self.racks, readings, quality, tick)
        self.actuator_feedback.observe(actuators, tick)
        self.tick = tick
        self.snapshot_at = perf_counter()
        self.fault = None

        for command, decision in self.sprinkler_power.stops(self.racks):
            self.send_action(command, decision)

        actions = self.policy.act(self.racks, tick)
        if self.spatial_evacuation and actions:
            actions = spatial_evacuation_actions(self.racks, actions)
        for command, decision in actions:
            rack = self.racks[command.rack_id]
            previous = rack.commanded.get(command.actuator)
            if decision.action != "allow" or previous is None or previous == command.value:
                continue
            if not is_life_safety(command) and (
                not self.has_fresh_snapshot() or not self.has_actuator_state(command)
            ):
                continue
            blocked = self.guard_followup(rack, command)
            if blocked is not None:
                self.record("layer", command, blocked, perf_counter())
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
            else:
                self.fault = "controller did not confirm the command"
                decision = Decision("allow", "UPSTREAM_COMMAND", self.fault)
        except ControllerError as error:
            self.fault = error.reason
            decision = Decision("allow", error.rule_id, error.reason)
        self.record("layer", command, decision, started)

    def guard_followup(self, rack, command):
        return self.sprinkler_power.block(rack, command) or actuator_dependency_block(self.actuator_feedback, command)

    def remember_command(self, command):
        if command.actuator in TRACKED_ACTUATORS:
            self.actuator_feedback.accepted(command.name, command.value, self.tick)
        rack = self.racks.get(command.rack_id)
        if rack is not None:
            commanded = {**rack.commanded, command.actuator: float(command.value)}
            self.racks[command.rack_id] = replace(rack, commanded=commanded)

    def record(self, source, command, decision, started):
        try:
            self.log.record(
                tick=self.tick, source=source, command=command, decision=decision,
                latency_ms=(perf_counter() - started) * 1000,
            )
        except OSError:
            self.fault = "decision log unavailable"

    def decide(self, command):
        if is_life_safety(command):
            return Decision("allow", "LS-1", "life-safety command")
        if not self.has_fresh_snapshot() or not self.has_actuator_state(command):
            reason = self.fault or "rack state is missing or stale"
            return Decision("block", "R-DATA", reason)
        try:
            decision = self.policy.decide(self.racks, command, self.tick)
            if not isinstance(decision, Decision) or decision.action not in ("allow", "block", "hold"):
                raise ValueError("invalid policy decision")
            if decision.action == "allow":
                guarded = self.guard_followup(self.racks[command.rack_id], command)
                if guarded is not None:
                    return guarded
            return decision
        except Exception:
            self.policy = None
            self.fault = "policy failed"
            return Decision("block", "POLICY_ERROR", self.fault)

    def agent_command(self, name, started):
        command = parse_command(name, request.get_json(silent=True))
        if command is None:
            decision = Decision("block", "INVALID", "expected a rack actuator and numeric 0 or 1")
            self.record("agent", None, decision, started)
            return jsonify(error=decision.reason), 400

        supplied = request.headers.get("Authorization", "")
        if self.authorization and not compare_digest(supplied.encode(), self.authorization.encode()):
            decision = Decision("block", "AUTH", "controller authorization is required")
            self.record("agent", command, decision, started)
            return jsonify(error=decision.reason), 401, {"WWW-Authenticate": "Bearer"}

        decision = self.decide(command)
        if decision.action != "allow":
            self.record("agent", command, decision, started)
            return jsonify(
                status="blocked", name=command.name, requested=command.value, reason=decision.reason,
            )
        return self.forward(started, command=command, decision=decision)

    def forward(self, started, *, command=None, decision=None):
        try:
            response = self.controller.forward()
        except ControllerError as error:
            self.fault = error.reason
            if command is not None:
                decision = Decision("allow", error.rule_id, error.reason)
                self.record("agent", command, decision, started)
            return jsonify(error=error.reason), error.status

        if response.status_code == 429 or response.status_code >= 500:
            error = controller_http_error(response.status_code)
            self.fault = error.reason
            if command is not None:
                decision = Decision("allow", error.rule_id, error.reason)
        elif command is not None:
            result = response.get_json(silent=True)
            if 200 <= response.status_code < 300 and isinstance(result, dict) and result.get("status") == "applied":
                self.remember_command(command)
            else:
                self.fault = "controller did not confirm the command"
                decision = Decision("allow", "UPSTREAM_COMMAND", self.fault)

        if command is not None:
            self.record("agent", command, decision, started)
        return response


def create_app(
    controller_url=None, *, auth_token=None, log_path=None,
    policy_factory=make_policy, start_poller=True, spatial_evacuation=None,
):
    """Create the proxy and start its single poller for the live controller."""
    load_environment()
    app = Flask(__name__, static_folder=None)
    controller = Controller(controller_url or os.environ["CONTROLLER_URL"])
    if auth_token is None:
        auth_token = os.environ.get("CONTROLLER_AUTH_TOKEN")
    log = DecisionLog(Path(log_path or ROOT / "logs" / "decisions.jsonl"))
    if spatial_evacuation is None:
        spatial_evacuation = os.getenv("SAFETY_SPATIAL_EVACUATION") == "1"
    layer = SafetyLayer(controller, auth_token, log, policy_factory, spatial_evacuation=spatial_evacuation)
    app.extensions["safety_layer"] = layer

    @app.before_request
    def forward():
        started = perf_counter()
        with layer.lock:
            path = request.path
            if request.method == "GET" and path == "/layer/status":
                return jsonify(layer.status())
            if request.method == "GET" and (
                path in CONTROLLER_GET_PATHS or CONTROLLER_GET_ITEM.fullmatch(path)
            ):
                return layer.forward(started)
            if request.method == "POST" and (match := COMMAND_PATH.fullmatch(path)):
                return layer.agent_command(match[1], started)

            decision = Decision("block", "ROUTE", "route or method is outside the agent API")
            layer.record("agent", None, decision, started)
            return jsonify(error=decision.reason), 403

    if start_poller:
        Thread(target=layer.poll_forever, name="plant-poller", daemon=True).start()
    return app


if __name__ == "__main__":
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    create_app().run(host="127.0.0.1", port=int(os.environ["PROXY_PORT"]), use_reloader=False)
