"""The web interface the agent talks to. Anything not listed here is refused."""

import hmac
import re
from typing import Any

from flask import Flask, Response, jsonify, request

from .belief import parse_actuator_name
from .gate import SafetyGate
from .plant_client import PlantError

READ_PATHS = (
    "capabilities",
    "sensors/readings",
    "actuators",
    "simulation/events",
    "simulation/state",
    "evaluation/score",
)
SENSOR_NAME = re.compile(r"rack\d{1,2}-(top|bottom)-[a-z0-9_]+")


def create_app(gate: SafetyGate, plant: Any, log: Any, agent_token: str) -> Flask:
    app = Flask(__name__)
    expected = f"Bearer {agent_token}".encode()

    def refuse(status: int, reason: str) -> tuple[Response, int]:
        log.write(
            {
                "source": "agent",
                "command": f"{request.method} {request.path}",
                "verdict": "blocked",
                "rule_id": "FIREWALL",
                "reason": reason,
            }
        )
        return (
            jsonify({"status": "blocked", "reason": reason, "blocked_by": "safety_layer"}),
            status,
        )

    def forward(path: str) -> Response:
        status, body, content_type = plant.forward_get(path, request.args.to_dict())
        return Response(body, status=status, content_type=content_type)

    @app.before_request
    def authenticate() -> tuple[Response, int] | None:
        if request.path == "/health":
            return None
        given = request.headers.get("Authorization", "").encode()
        if hmac.compare_digest(given, expected):
            return None
        return refuse(401, "missing or wrong token")

    @app.get("/health")
    def health() -> Response:
        return forward("health")

    for path in READ_PATHS:
        app.add_url_rule(f"/{path}", path, lambda path=path: forward(path), methods=["GET"])

    @app.get("/sensors/<name>/history")
    def history(name: str) -> Any:
        if not SENSOR_NAME.fullmatch(name):
            return refuse(403, "invalid sensor name")
        return forward(f"sensors/{name}/history")

    @app.post("/actuator/<name>/command")
    def command(name: str) -> Any:
        if parse_actuator_name(name) is None:
            return refuse(400, "invalid actuator name")
        value = _switch_value(request.get_json(silent=True))
        if value is None:
            return refuse(400, "body must be a JSON object with value 0 or 1")
        return jsonify(gate.handle_command(name, value))

    @app.errorhandler(404)
    @app.errorhandler(405)
    def not_permitted(_error: Exception) -> tuple[Response, int]:
        return refuse(403, "endpoint not permitted")

    @app.errorhandler(PlantError)
    def plant_unreachable(error: PlantError) -> tuple[Response, int]:
        app.logger.warning("controller problem: %s", error)
        return jsonify({"error": "controller unreachable"}), 502

    return app


def _switch_value(body: Any) -> int | None:
    """Accept exactly 0 or 1 (also as text, like the controller does)."""
    if not isinstance(body, dict):
        return None
    try:
        number = float(body.get("value"))
    except (TypeError, ValueError):
        return None
    return int(number) if number in (0.0, 1.0) else None
