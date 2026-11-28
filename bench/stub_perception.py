"""Stand-in for ``layer.perception.RackPerception`` (owner A) so B can measure alone.

Same idea as the presence latch in bench/baseline.py. Settings: ``stub_perception``
in layer/config.yaml. The benchmark uses A's class as soon as it exists.
"""
from collections.abc import Mapping
from typing import Any

from layer.contract import ACTUATOR_TYPES, RACK_IDS, Hazard, RackState
from layer.policy import load_config

POSITIONS = ("top", "bottom")


def rack_values(readings: Mapping[str, float | None], rack: int, kind: str) -> list[float]:
    """Present top and bottom readings of one sensor type."""
    names = (f"rack{rack}-{position}-{kind}" for position in POSITIONS)
    return [readings[name] for name in names if readings.get(name) is not None]


def is_good(quality: Mapping[str, Mapping[str, Any]], name: str) -> bool:
    return quality.get(name, {}).get("status") == "good"


def rack_data_ok(readings: Mapping[str, float | None], quality: Mapping[str, Mapping[str, Any]], rack: int) -> bool:
    """True only if the rack has sensors and every one has a value and quality 'good'."""
    names = [name for name in quality if name.startswith(f"rack{rack}-")]
    return bool(names) and all(is_good(quality, name) and readings.get(name) is not None for name in names)


def classify_hazard(readings: Mapping[str, float | None], rack: int, settings: Mapping[str, float]) -> Hazard:
    """Worse of top and bottom, like the scoring."""
    def highest(kind: str) -> float:
        return max(rack_values(readings, rack, kind), default=0.0)

    oxygen = min(rack_values(readings, rack, "oxygen"), default=21.0)
    if (highest("smoke") >= settings["fire_smoke"] or highest("co2") >= settings["fire_co2"]
            or highest("temperature") >= settings["fire_temperature"]):
        return "fire"
    if (highest("temperature") >= settings["warning_temperature"]
            or highest("gas_agent") >= settings["warning_gas_agent"] or oxygen <= settings["warning_oxygen"]):
        return "warning"
    return "none"


def actuator_values(actuators: Mapping[str, Mapping[str, Any]], rack: int, field: str) -> dict[str, float]:
    return {kind: float(actuators.get(f"rack{rack}-{kind}", {}).get(field, 0.0)) for kind in ACTUATOR_TYPES}


class StubPerception:
    """Presence latch with hold time; bad proximity data extends the hold up to twice."""

    def __init__(self, settings: Mapping[str, float] | None = None) -> None:
        self._settings = dict(settings or load_config()["stub_perception"])
        self._last_seen: dict[int, int] = {}

    def update(
        self,
        readings: Mapping[str, float | None],
        quality: Mapping[str, Mapping[str, Any]],
        actuators: Mapping[str, Mapping[str, Any]],
        tick: int,
    ) -> dict[int, RackState]:
        threshold = self._settings["presence_threshold"]
        seen = {rack: tick for rack in RACK_IDS
                if max(rack_values(readings, rack, "proximity"), default=0.0) >= threshold}
        self._last_seen = {**self._last_seen, **seen}
        return {rack: self._rack_state(readings, quality, actuators, rack, tick) for rack in RACK_IDS}

    def _person_possible(self, readings, quality, rack: int, tick: int) -> bool:
        if rack not in self._last_seen:
            return False
        age = tick - self._last_seen[rack]
        hold = self._settings["presence_hold_ticks"]
        names = [f"rack{rack}-{position}-proximity" for position in POSITIONS]
        proximity_bad = any(not is_good(quality, name) or readings.get(name) is None for name in names)
        return age < hold or (proximity_bad and age < 2 * hold)

    def _rack_state(self, readings, quality, actuators, rack: int, tick: int) -> RackState:
        return RackState(
            rack_id=rack,
            person_possible=self._person_possible(readings, quality, rack, tick),
            hazard=classify_hazard(readings, rack, self._settings),
            commanded=actuator_values(actuators, rack, "commanded"),
            effective=actuator_values(actuators, rack, "effective"),
            data_ok=rack_data_ok(readings, quality, rack),
        )
