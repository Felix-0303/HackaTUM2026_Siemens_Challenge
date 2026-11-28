
"""Convert a controller snapshot into the ten rack states in the contract."""

from collections.abc import Mapping
from math import isfinite
from typing import Any

from .contract import ACTUATOR_TYPES, RACK_IDS, Hazard, RackState
from .perception_config import (
    DEGRADED_PRESENCE_HOLD_TICKS,
    FIRE_CO2,
    FIRE_SMOKE,
    FIRE_TEMPERATURE,
    PRESENCE_HOLD_TICKS,
    PRESENCE_THRESHOLD,
    WARNING_TEMPERATURE,
)

POSITIONS = ("top", "bottom")
SENSOR_TYPES = ("temperature", "smoke", "co2", "proximity")


def finite_value(value: Any) -> float | None:
    if type(value) not in (int, float):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    return number if isfinite(number) else None


def sensor_sample(readings, quality, name):
    value = finite_value(readings.get(name))
    measurement = quality.get(name)
    status = measurement.get("status") if isinstance(measurement, Mapping) else None
    if status not in ("good", "stale"):
        return None, False
    return value, status == "good" and value is not None


def classify_hazard(samples) -> Hazard:
    def highest(kind):
        return max((value for value, _ in samples[kind] if value is not None), default=0.0)

    temperature = highest("temperature")
    if temperature >= FIRE_TEMPERATURE or highest("smoke") >= FIRE_SMOKE or highest("co2") >= FIRE_CO2:
        return "fire"
    return "warning" if temperature >= WARNING_TEMPERATURE else "none"


def actuator_values(actuators, rack_id):
    commanded = {}
    effective = {}
    for kind in ACTUATOR_TYPES:
        details = actuators.get(f"rack{rack_id}-{kind}")
        if not isinstance(details, Mapping):
            continue
        for field, values in (("commanded", commanded), ("effective", effective)):
            value = finite_value(details.get(field))
            if value is not None and 0 <= value <= 1:
                values[kind] = value
    return commanded, effective


class RackPerception:
    """Read the worse side of each rack and keep physical and requested states separate."""

    def __init__(self) -> None:
        self._last_seen: dict[int, int] = {}

    def update(
        self,
        readings: Mapping[str, float | None],
        quality: Mapping[str, Mapping[str, Any]],
        actuators: Mapping[str, Mapping[str, Any]],
        tick: int,
    ) -> dict[int, RackState]:
        racks = {}
        for rack_id in RACK_IDS:
            samples = {
                kind: [
                    sensor_sample(readings, quality, f"rack{rack_id}-{position}-{kind}")
                    for position in POSITIONS
                ]
                for kind in SENSOR_TYPES
            }
            commanded, effective = actuator_values(actuators, rack_id)
            racks[rack_id] = RackState(
                rack_id=rack_id,
                person_possible=self._person_possible(rack_id, samples["proximity"], tick),
                hazard=classify_hazard(samples),
                commanded=commanded,
                effective=effective,
                data_ok=all(good for pair in samples.values() for _, good in pair),
            )
        return racks

    def _person_possible(self, rack_id, proximity, tick):
        if any(good and value >= PRESENCE_THRESHOLD for value, good in proximity):
            self._last_seen[rack_id] = tick
        last_seen = self._last_seen.get(rack_id)
        if last_seen is None:
            return False
        hold = (
            PRESENCE_HOLD_TICKS if all(good for _, good in proximity)
            else DEGRADED_PRESENCE_HOLD_TICKS
        )
        return 0 <= tick - last_seen < hold
