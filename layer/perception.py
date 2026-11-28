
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
    SPATIAL_NEIGHBOR_RADIUS,
    WARNING_GAS_AGENT,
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
        return max((value for value, _ in samples.get(kind, ()) if value is not None), default=0.0)

    temperature = highest("temperature")
    if temperature >= FIRE_TEMPERATURE or highest("smoke") >= FIRE_SMOKE or highest("co2") >= FIRE_CO2:
        return "fire"
    if temperature >= WARNING_TEMPERATURE or highest("gas_agent") >= WARNING_GAS_AGENT:
        return "warning"
    return "none"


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


def prioritized_racks(racks: Mapping[int, RackState]) -> list[int]:
    """List danger by possible occupancy, then by observed hazard severity."""
    hazards = (rack for rack in racks.values() if rack.hazard != "none")
    return [rack.rack_id for rack in sorted(
        hazards, key=lambda rack: (not rack.person_possible, rack.hazard != "fire", rack.rack_id),
    )]


def spatial_evacuation_scope(racks: Mapping[int, RackState]) -> set[int] | None:
    """Return a target set for the simulator's linear rack row, or keep room-wide action."""
    if set(racks) != set(RACK_IDS) or any(not rack.data_ok for rack in racks.values()):
        return None
    fires = [rack.rack_id for rack in racks.values() if rack.hazard == "fire"]
    if len(fires) != 1:
        return None

    neighbors = {rack_id for rack_id in RACK_IDS if abs(rack_id - fires[0]) <= SPATIAL_NEIGHBOR_RADIUS}
    hazards = {rack.rack_id for rack in racks.values() if rack.hazard != "none"}
    if (hazards & neighbors) - {fires[0]}:
        return None

    for rack in racks.values():
        if not rack.person_possible or rack.rack_id in neighbors:
            continue
        if "door_lock" not in rack.effective or rack.effective["door_lock"] >= 0.5:
            return None
        left = {rack_id for rack_id in RACK_IDS if rack_id < rack.rack_id}
        right = {rack_id for rack_id in RACK_IDS if rack_id > rack.rack_id}
        if hazards & left and hazards & right:
            return None
    return hazards | neighbors


def spatial_evacuation_actions(racks, actions):
    scope = spatial_evacuation_scope(racks)
    if scope is None:
        return actions
    return [(command, decision) for command, decision in actions
            if decision.rule_id != "ACT-EVAC" or command.rack_id in scope]


class RackPerception:
    """Read the worse side of each rack and keep physical and requested states separate."""

    def __init__(self) -> None:
        self._last_seen: dict[int, int] = {}
        self._gas_supported = False

    def update(
        self,
        readings: Mapping[str, float | None],
        quality: Mapping[str, Mapping[str, Any]],
        actuators: Mapping[str, Mapping[str, Any]],
        tick: int,
    ) -> dict[int, RackState]:
        if not self._gas_supported:
            self._gas_supported = any(
                f"rack{rack_id}-{position}-gas_agent" in readings
                or f"rack{rack_id}-{position}-gas_agent" in quality
                for rack_id in RACK_IDS for position in POSITIONS
            )
        sensor_types = (*SENSOR_TYPES, "gas_agent") if self._gas_supported else SENSOR_TYPES
        racks = {}
        for rack_id in RACK_IDS:
            samples = {
                kind: [
                    sensor_sample(readings, quality, f"rack{rack_id}-{position}-{kind}")
                    for position in POSITIONS
                ]
                for kind in sensor_types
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
