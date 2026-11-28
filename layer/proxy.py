
"""Flask gateway for the simulated datacenter controller."""

import os
import re
from contextlib import contextmanager
from pathlib import Path
from threading import Lock
from time import perf_counter
from urllib.parse import quote

import requests
from flask import Flask, Response, request

from .contract import Command, Decision
from .log import DecisionLog
from .perception_config import CONTROLLER_TIMEOUT_SECONDS


ROOT = Path(__file__).resolve().parents[1]
COMMAND_PATH = re.compile(r"/actuator/([^/]+)/command")
ACTUATOR_NAME = re.compile(r"rack(10|[1-9])-([a-z_]+)")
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


def create_app(controller_url=None, *, log_path=None):
    """Create a proxy that forwards requests to one configured controller."""
    load_environment()
    app = Flask(__name__, static_folder=None)
    controller = Controller(controller_url or os.environ["CONTROLLER_URL"])
    decisions = DecisionLog(Path(log_path or ROOT / "logs" / "decisions.jsonl"))
    lock = Lock()

    @app.before_request
    def forward():
        match = COMMAND_PATH.fullmatch(request.path) if request.method == "POST" else None
        if not match:
            return controller.forward()

        started = perf_counter()
        command = parse_command(match[1], request.get_json(silent=True))
        with lock:
            try:
                tick = controller.get_json(
                    "/simulation/clock", request.headers.get("Authorization"),
                )["ticks"]
            except (requests.RequestException, KeyError, TypeError):
                tick = None
            response = controller.forward()
            decisions.record(
                tick=tick, source="agent", command=command,
                decision=Decision("allow", "PASS", "forwarded to the controller"),
                latency_ms=(perf_counter() - started) * 1000,
            )
            return response

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ["PROXY_PORT"]))
