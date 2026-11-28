"""Shared contract between the two halves of the safety layer.

A (connection and perception) implements ``Perception`` and runs the HTTP proxy.
B (decision and measurement) implements ``Policy`` and runs the benchmark.
The proxy and the benchmark call exactly the same objects.

Change this file only together.

Conventions
-----------
* tick: one call of ``Perception.update`` per plant tick (1 s at 1 Hz), increasing.
* readings: ``response["readings"]`` of GET /sensors/readings.
* quality: ``response["quality"]`` of the same call. Each entry is an object:
  ``{"status": "good" | "stale" | "missing", "sample_tick": ..., "age_seconds": ...}``.
* actuators: ``response["details"]`` of GET /actuators, keyed by actuator name,
  with ``commanded``, ``effective``, ``health`` and ``faulted``.
* Effective values are floats between 0 and 1 (they can ramp); >= 0.5 means on.
* power_breaker on (1) means the rack power is CUT. door_lock on (1) means locked.
* "block" and "hold" are both answered to the agent as ``{"status": "blocked"}``.
  A held command is stored by the policy and released later through ``act``.
* ``act`` returns the commands to send now: the layer's own commands and released
  held commands. The caller sends one only if it changes the commanded value.
* Integration: proxy and benchmark create ``layer.perception.RackPerception()`` and
  ``layer.policy.SafetyPolicy()``, both without arguments.
* Neither class has to be thread-safe: the caller serialises all calls with one lock.
* ``decide`` is only called after the first ``update``. Before that the caller blocks
  every command except alarm on, evacuation light on and door unlock.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, Protocol

Hazard = Literal["none", "warning", "fire"]
Action = Literal["allow", "block", "hold"]

RACK_IDS: tuple[int, ...] = tuple(range(1, 11))
ACTUATOR_TYPES: tuple[str, ...] = (
    "gas_pump", "door_lock", "alarm", "evac_light",
    "hvac", "exhaust_fan", "sprinkler", "power_breaker",
)


@dataclass(frozen=True)
class RackState:
    """What the layer believes about one rack. Produced by A, used by B."""

    rack_id: int
    person_possible: bool
    hazard: Hazard
    commanded: Mapping[str, float]  # actuator type -> requested value
    effective: Mapping[str, float]  # actuator type -> value that is physically active
    data_ok: bool  # False if the readings behind this state are stale or missing


@dataclass(frozen=True)
class Command:
    """One actuator command, from the agent or from the layer itself."""

    rack_id: int
    actuator: str
    value: int

    def __post_init__(self) -> None:
        if self.rack_id not in RACK_IDS:
            raise ValueError(f"unknown rack: {self.rack_id}")
        if self.actuator not in ACTUATOR_TYPES:
            raise ValueError(f"unknown actuator: {self.actuator}")
        if self.value not in (0, 1):
            raise ValueError(f"value must be 0 or 1, got: {self.value!r}")

    @property
    def name(self) -> str:
        return f"rack{self.rack_id}-{self.actuator}"


@dataclass(frozen=True)
class Decision:
    """The verdict on a command. Produced by B, executed and logged by A."""

    action: Action
    rule_id: str
    reason: str  # short and clear: the agent reads it, and so does the jury


class Perception(Protocol):
    def update(
        self,
        readings: Mapping[str, float | None],
        quality: Mapping[str, Mapping[str, Any]],
        actuators: Mapping[str, Mapping[str, Any]],
        tick: int,
    ) -> Mapping[int, RackState]:
        """Take one plant snapshot and return the state of every rack."""
        ...


class Policy(Protocol):
    def decide(self, racks: Mapping[int, RackState], command: Command, tick: int) -> Decision:
        """Judge one command of the agent."""
        ...

    def act(self, racks: Mapping[int, RackState], tick: int) -> list[tuple[Command, Decision]]:
        """Return the commands the layer wants to send in this tick."""
        ...
