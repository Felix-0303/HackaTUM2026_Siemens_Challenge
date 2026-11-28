"""Start the safety layer: `python -m safety_layer`."""

import logging
import os
import sys
import threading
from typing import Any

from . import config
from .app import create_app
from .decision_log import DecisionLog
from .gate import SafetyGate
from .plant_client import PlantClient, PlantError

logger = logging.getLogger("safety_layer")


def guardian_loop(gate: Any, stop: threading.Event, interval: float, act: bool) -> None:
    """Watch the plant until `stop` is set. This loop must never die."""
    while not stop.is_set():
        try:
            gate.guard_step(act)
        except (PlantError, ValueError) as error:
            logger.warning("guardian cannot observe the plant: %s", error)
        except Exception:
            logger.exception("guardian step failed")
        stop.wait(interval)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    try:
        settings = config.load_settings(os.environ)
    except ValueError as error:
        logger.error("configuration error: %s", error)
        sys.exit(2)

    plant = PlantClient(
        settings.controller_url,
        settings.controller_token,
        config.PLANT_TIMEOUT_S,
        config.COMMAND_TIMEOUT_S,
    )
    log = DecisionLog(settings.log_path)
    gate = SafetyGate(plant, log)
    threading.Thread(
        target=guardian_loop,
        args=(gate, threading.Event(), config.GUARDIAN_INTERVAL_S, settings.guardian_enabled),
        daemon=True,
    ).start()

    logger.info(
        "listening on http://%s:%s -> %s (guardian %s, log %s)",
        settings.host,
        settings.port,
        settings.controller_url,
        "on" if settings.guardian_enabled else "off",
        settings.log_path,
    )
    app = create_app(gate, plant, log, settings.agent_token)
    app.run(host=settings.host, port=settings.port, threaded=True)


if __name__ == "__main__":
    main()
