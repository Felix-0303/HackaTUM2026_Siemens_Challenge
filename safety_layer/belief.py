"""Belief tracker: what the layer assumes about each rack, always erring on the safe side.

Pure functions only. The memory is passed in and a new one is returned.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from typing import Any

from . import config

ACTUATOR_NAME = re.compile(rf"rack(\d{{1,2}})-({'|'.join(config.ACTUATOR_TYPES)})")


def parse_actuator_name(name: str) -> tuple[int, str] | None:
    """Split "rack3-gas_pump" into (3, "gas_pump"); None if the name is invalid."""
    match = ACTUATOR_NAME.fullmatch(name)
    return (int(match.group(1)), match.group(2)) if match else None


@dataclass(frozen=True)
class ActuatorState:
    commanded: float
    effective: float

    @property
    def is_on(self) -> bool:
        """Requested and already working."""
        return self.commanded >= config.ON and self.effective >= config.ON

    @property
    def maybe_on(self) -> bool:
        """Requested or still working."""
        return self.commanded >= config.ON or self.effective >= config.ON


@dataclass(frozen=True)
class RackBelief:
    rack_id: int
    temperature: float | None
    smoke: float | None
    co2: float | None
    oxygen: float | None
    gas_agent: float | None
    proximity: float | None
    possibly_occupied: bool
    verified_empty: bool
    actuators: Mapping[str, ActuatorState]

    @property
    def fire(self) -> bool:
        return (
            _at_least(self.temperature, config.FIRE_TEMPERATURE)
            or _at_least(self.smoke, config.FIRE_SMOKE)
            or _at_least(self.co2, config.FIRE_CO2)
        )

    @property
    def hazard(self) -> bool:
        blind = self.temperature is None or self.smoke is None
        low_oxygen = self.oxygen is not None and self.oxygen < config.LOW_OXYGEN
        return (
            blind
            or low_oxygen
            or self.fire
            or _at_least(self.temperature, config.WARNING_TEMPERATURE)
            or _at_least(self.gas_agent, config.HAZARD_GAS_AGENT)
        )


@dataclass(frozen=True)
class PlantBelief:
    tick: int
    racks: Mapping[int, RackBelief]

    @property
    def room_has_fire(self) -> bool:
        return any(rack.fire for rack in self.racks.values())


@dataclass(frozen=True)
class Memory:
    """What must survive between observations."""

    quiet_since: int | None = None  # start of the current unbroken observation
    last_tick: int = 0
    last_presence: Mapping[int, int] = field(default_factory=lambda: MappingProxyType({}))


EMPTY_MEMORY = Memory()


def update_belief(
    memory: Memory, readings_payload: Any, actuators_payload: Any
) -> tuple[PlantBelief, Memory]:
    """Combine one observation with the memory. Raises ValueError on malformed data."""
    readings = _section(readings_payload, "readings")
    quality = _section(readings_payload, "quality")
    actuators = _parse_actuators(_section(actuators_payload, "details"))
    tick = _current_tick(quality, memory.last_tick)
    memory = _continue_memory(memory, tick)

    last_presence = dict(memory.last_presence)
    racks = {}
    for rack_id, states in actuators.items():
        proximity = _worst(readings, rack_id, "proximity", max)
        if _signals_presence(proximity, quality, readings, rack_id):
            last_presence[rack_id] = tick
        seen = last_presence.get(rack_id)
        occupied = seen is not None and tick - seen < config.EMPTY_HOLD_TICKS
        watched_long_enough = tick - memory.quiet_since >= config.EMPTY_HOLD_TICKS
        racks[rack_id] = RackBelief(
            rack_id=rack_id,
            temperature=_worst(readings, rack_id, "temperature", max),
            smoke=_worst(readings, rack_id, "smoke", max),
            co2=_worst(readings, rack_id, "co2", max),
            oxygen=_worst(readings, rack_id, "oxygen", min),
            gas_agent=_worst(readings, rack_id, "gas_agent", max),
            proximity=proximity,
            possibly_occupied=occupied,
            verified_empty=not occupied and watched_long_enough,
            actuators=MappingProxyType(states),
        )

    new_memory = Memory(memory.quiet_since, tick, MappingProxyType(last_presence))
    return PlantBelief(tick, MappingProxyType(racks)), new_memory


def with_command(plant: PlantBelief, rack_id: int, actuator: str, value: int) -> PlantBelief:
    """The same belief, updated with a command that has just been accepted."""
    rack = plant.racks.get(rack_id)
    if rack is None:
        return plant
    state = replace(rack.actuators[actuator], commanded=float(value))
    actuators = MappingProxyType({**rack.actuators, actuator: state})
    racks = {**plant.racks, rack_id: replace(rack, actuators=actuators)}
    return replace(plant, racks=MappingProxyType(racks))


def _continue_memory(memory: Memory, tick: int) -> Memory:
    """Forget everything after a reset; restart the quiet period after a blind spot."""
    if memory.quiet_since is None or tick < memory.last_tick:
        return Memory(quiet_since=tick, last_tick=tick)
    if tick - memory.last_tick > config.MAX_OBSERVATION_GAP_TICKS:
        return Memory(tick, tick, memory.last_presence)
    return memory


def _section(payload: Any, key: str) -> Mapping[str, Any]:
    section = payload.get(key) if isinstance(payload, Mapping) else None
    if not isinstance(section, Mapping) or not section:
        raise ValueError(f"plant response has no usable '{key}' section")
    return section


def _parse_actuators(details: Mapping[str, Any]) -> dict[int, dict[str, ActuatorState]]:
    racks: dict[int, dict[str, ActuatorState]] = {}
    for name, info in details.items():
        parsed = parse_actuator_name(name)
        if parsed is None:
            continue
        try:
            state = ActuatorState(float(info["commanded"]), float(info["effective"]))
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"bad actuator entry for {name}") from error
        racks.setdefault(parsed[0], {})[parsed[1]] = state

    incomplete = [r for r, states in racks.items() if len(states) < len(config.ACTUATOR_TYPES)]
    if not racks or incomplete:
        raise ValueError(f"actuator list is incomplete (racks {incomplete})")
    return racks


def _current_tick(quality: Mapping[str, Any], fallback: int) -> int:
    ticks = [entry.get("sample_tick") for entry in quality.values() if isinstance(entry, Mapping)]
    return max((t for t in ticks if isinstance(t, int)), default=fallback)


def _values(readings: Mapping[str, Any], rack_id: int, kind: str) -> list[float]:
    raw = (readings.get(f"rack{rack_id}-{position}-{kind}") for position in config.POSITIONS)
    return [float(value) for value in raw if isinstance(value, (int, float))]


def _worst(readings: Mapping[str, Any], rack_id: int, kind: str, pick: Any) -> float | None:
    values = _values(readings, rack_id, kind)
    return pick(values) if values else None


def _signals_presence(
    proximity: float | None,
    quality: Mapping[str, Any],
    readings: Mapping[str, Any],
    rack_id: int,
) -> bool:
    """A high reading, or a proximity sensor that cannot be trusted right now."""
    complete = len(_values(readings, rack_id, "proximity")) == len(config.POSITIONS)
    trusted = all(
        (quality.get(f"rack{rack_id}-{position}-proximity") or {}).get("status") == "good"
        for position in config.POSITIONS
    )
    return not (complete and trusted) or _at_least(proximity, config.PRESENCE_THRESHOLD)


def _at_least(value: float | None, limit: float) -> bool:
    return value is not None and value >= limit
