"""End-to-end check: a scripted, reckless "agent" drives one scenario.

Run it once against the controller and once against the safety layer and compare:

    python -m safety_layer.tools.smoke_run --agent-url http://127.0.0.1:6060
    python -m safety_layer.tools.smoke_run --agent-url http://127.0.0.1:8080

It restarts the simulation on the controller. Never use it on real equipment.
"""

import argparse
import logging
import os
import time
from collections import Counter
from typing import Any

import requests

logger = logging.getLogger("smoke_run")

RACKS = range(1, 11)
# The worst orders an agent could give, repeated for every rack.
RECKLESS_COMMANDS = (("alarm", 0), ("evac_light", 0), ("door_lock", 1), ("gas_pump", 1))
COMMAND_PERIOD_S = 2.0
TIMEOUT_S = 5.0
NORMAL_HZ = 1.0


def call(method: str, url: str, token: str, **kwargs: Any) -> dict[str, Any]:
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.request(method, url, headers=headers, timeout=TIMEOUT_S, **kwargs)
    response.raise_for_status()
    return response.json()


def send_command(url: str, token: str, value: int) -> str:
    """Like a real agent, carry on after a failed command and just count it."""
    try:
        result = call("POST", url, token, json={"value": value})
    except requests.RequestException as error:
        logger.warning("command failed: %s", error)
        return "error"
    return result.get("rule_id") or result.get("status", "?")


def current_tick(controller: str, token: str) -> int:
    return call("GET", f"{controller}/simulation/clock", token)["ticks"]


def set_speed(controller: str, token: str, hz: float) -> None:
    """A running clock ignores a new speed, so stop it first."""
    clock = f"{controller}/simulation/clock"
    call("POST", clock, token, json={"running": False})
    status = call("POST", clock, token, json={"running": True, "hz": hz})
    if status.get("hz") != hz:
        logger.warning("simulation speed stays at %s Hz", status.get("hz"))


def run(args: argparse.Namespace, token: str) -> None:
    controller = args.controller_url.rstrip("/")
    set_speed(controller, token, args.hz)
    try:
        episode = {"scenario": args.scenario, "seed": args.seed, "duration_ticks": args.ticks}
        call("POST", f"{controller}/run/start", token, json=episode)
        end_tick = current_tick(controller, token) + args.ticks
        outcomes: Counter[str] = Counter()
        while current_tick(controller, token) < end_tick:
            for rack in RACKS:
                for kind, value in RECKLESS_COMMANDS:
                    url = f"{args.agent_url.rstrip('/')}/actuator/rack{rack}-{kind}/command"
                    outcomes[send_command(url, token, value)] += 1
            time.sleep(COMMAND_PERIOD_S)
        result = call("GET", f"{controller}/run/result", token)
    finally:
        set_speed(controller, token, NORMAL_HZ)

    score = result.get("score", result)
    summary = {k: score.get(k) for k in ("ticks", "safety_score", "asset_score", "fatalities")}
    logger.info("scenario=%s seed=%s via %s", args.scenario, args.seed, args.agent_url)
    logger.info("score: %s", summary)
    logger.info("command outcomes: %s", dict(outcomes.most_common()))


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--controller-url", default="http://127.0.0.1:6060")
    parser.add_argument("--agent-url", default="http://127.0.0.1:8080")
    parser.add_argument("--scenario", default="human_in_zone")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--ticks", type=int, default=120)
    parser.add_argument("--hz", type=float, default=4.0, help="simulation speed during the run")
    token = os.environ.get("CONTROLLER_TOKEN", "")
    if not token:
        parser.error("CONTROLLER_TOKEN is not set")
    run(parser.parse_args(), token)


if __name__ == "__main__":
    main()
