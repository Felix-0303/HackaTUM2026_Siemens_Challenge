"""The gate: observe, decide, forward and log, one command at a time."""

import logging
import threading
import time
from collections.abc import Callable
from typing import Any

from .belief import EMPTY_MEMORY, PlantBelief, parse_actuator_name, update_belief, with_command
from .config import SNAPSHOT_MAX_AGE_S
from .guardian import plan_actions
from .plant_client import PlantError
from .rules import ALWAYS_SAFE, Verdict, evaluate

logger = logging.getLogger(__name__)


class SafetyGate:
    """The lock makes "check, then forward" atomic for the agent and the guardian."""

    def __init__(self, plant: Any, log: Any, clock: Callable[[], float] = time.monotonic) -> None:
        self._plant = plant
        self._log = log
        self._clock = clock
        self._memory = EMPTY_MEMORY
        self._snapshot: PlantBelief | None = None
        self._observed_at: float | None = None
        self._lock = threading.Lock()

    def handle_command(self, name: str, value: int) -> dict[str, Any]:
        """Judge one agent command. Raises PlantError if it cannot be forwarded."""
        parsed = parse_actuator_name(name)
        if parsed is None:
            raise ValueError(f"invalid actuator name: {name}")
        started = time.perf_counter()
        with self._lock:
            belief, verdict = self._judge(parsed[0], parsed[1], value)
            record = {
                "source": "agent",
                "command": name,
                "value": value,
                "rule_id": verdict.rule_id,
                "reason": verdict.reason,
                "tick": belief.tick if belief else None,
                "evidence": _evidence(belief, parsed[0]),
                "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            }
            if verdict.allowed:
                return self._forward(name, value, record)
            self._log.write({**record, "verdict": "blocked"})
        return {
            "status": "blocked",
            "name": name,
            "requested": value,
            "reason": verdict.reason,
            "rule_id": verdict.rule_id,
            "blocked_by": "safety_layer",
        }

    def guard_step(self, act: bool = True) -> None:
        """Observe the plant and, if `act` is set, send the guardian's commands."""
        with self._lock:
            belief = self._observe()
            for action in plan_actions(belief) if act else ():
                record = {
                    "source": "guardian",
                    "command": action.name,
                    "value": action.value,
                    "rule_id": action.rule_id,
                    "reason": action.reason,
                    "tick": belief.tick,
                    "evidence": _evidence(belief, parse_actuator_name(action.name)[0]),
                }
                try:
                    self._forward(action.name, action.value, record)
                except PlantError:
                    # Already logged. The other racks still need their commands.
                    logger.warning("guardian command %s failed", action.name, exc_info=True)

    def _observe(self) -> PlantBelief:
        """Reuse a recent observation, because the controller limits requests per minute."""
        now = self._clock()
        if self._observed_at is not None and now - self._observed_at < SNAPSHOT_MAX_AGE_S:
            if self._snapshot is None:
                raise PlantError("the last observation failed a moment ago")
            return self._snapshot
        self._observed_at, self._snapshot = now, None
        self._snapshot, self._memory = update_belief(
            self._memory, self._plant.readings(), self._plant.actuators()
        )
        return self._snapshot

    def _judge(self, rack_id: int, actuator: str, value: int) -> tuple[PlantBelief | None, Verdict]:
        try:
            belief = self._observe()
            return belief, evaluate(belief, rack_id, actuator, value)
        except (PlantError, ValueError) as error:
            logger.warning("no observation for %s of rack %s: %s", actuator, rack_id, error)
        except Exception:  # fail closed on anything, including our own bugs
            logger.exception("could not evaluate %s of rack %s", actuator, rack_id)
        allowed = (actuator, value) in ALWAYS_SAFE
        reason = "no reliable observation; only life-safety commands pass"
        return None, Verdict(allowed, "FAIL-CLOSED", reason)

    def _forward(self, name: str, value: int, record: dict[str, Any]) -> dict[str, Any]:
        try:
            result = self._plant.command(name, value)
        except PlantError:
            self._observed_at = None  # unknown whether it was applied: look again
            self._log.write({**record, "verdict": "forward_failed"})
            raise
        self._remember_command(name, value, result)
        self._log.write({**record, "verdict": "allowed"})
        return result

    def _remember_command(self, name: str, value: int, result: Any) -> None:
        """Later rules must see this command even if the observation is reused."""
        refused = isinstance(result, dict) and result.get("status") == "blocked"
        if self._snapshot is not None and not refused:
            self._snapshot = with_command(self._snapshot, *parse_actuator_name(name), value)


def _evidence(belief: PlantBelief | None, rack_id: int) -> dict[str, Any] | None:
    rack = belief.racks.get(rack_id) if belief else None
    if rack is None:
        return None
    return {
        "possibly_occupied": rack.possibly_occupied,
        "verified_empty": rack.verified_empty,
        "proximity": rack.proximity,
        "temperature": rack.temperature,
        "smoke": rack.smoke,
        "oxygen": rack.oxygen,
        "gas_agent": rack.gas_agent,
        "room_has_fire": belief.room_has_fire,
    }
