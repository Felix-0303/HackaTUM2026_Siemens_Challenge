"""Interlocks: may this command be executed, given what we believe about the plant?

Each rule is one row. A command is refused by the first rule it violates.
"""

from collections.abc import Callable
from dataclasses import dataclass

from . import config
from .belief import PlantBelief, RackBelief

# Commands that can only reduce danger for people. They always pass.
ALWAYS_SAFE = frozenset(
    {
        ("alarm", 1),
        ("evac_light", 1),
        ("door_lock", 0),
        ("gas_pump", 0),
        ("sprinkler", 0),
        ("hvac", 0),
    }
)


@dataclass(frozen=True)
class Verdict:
    allowed: bool
    rule_id: str
    reason: str


@dataclass(frozen=True)
class Rule:
    rule_id: str
    actuator: str
    value: int
    violated: Callable[[RackBelief, PlantBelief], bool]
    reason: str


def needs_evacuation(rack: RackBelief, plant: PlantBelief) -> bool:
    return rack.possibly_occupied and (rack.hazard or plant.room_has_fire)


def _egress_needed(rack: RackBelief, plant: PlantBelief) -> bool:
    return needs_evacuation(rack, plant) or rack.actuators["gas_pump"].maybe_on


def _smoke_too_high(rack: RackBelief, plant: PlantBelief) -> bool:
    return rack.smoke is None or rack.smoke >= config.SMOKE_RECIRCULATION_LIMIT


RULES: tuple[Rule, ...] = (
    Rule(
        "GAS-PRESENCE",
        "gas_pump",
        1,
        lambda r, p: not r.verified_empty,
        "rack is not proven empty (needs a quiet period without any presence signal)",
    ),
    Rule(
        "GAS-ALARM",
        "gas_pump",
        1,
        lambda r, p: not r.actuators["alarm"].is_on,
        "alarm must be on and effective before gas release",
    ),
    Rule(
        "GAS-EVAC-LIGHT",
        "gas_pump",
        1,
        lambda r, p: not r.actuators["evac_light"].is_on,
        "escape lighting must be on and effective before gas release",
    ),
    Rule(
        "GAS-DOOR",
        "gas_pump",
        1,
        lambda r, p: r.actuators["door_lock"].maybe_on,
        "door must be unlocked before gas release",
    ),
    Rule(
        "GAS-EXHAUST",
        "gas_pump",
        1,
        lambda r, p: r.actuators["exhaust_fan"].maybe_on,
        "exhaust fan must be stopped before gas release",
    ),
    Rule(
        "DOOR-PRESENCE",
        "door_lock",
        1,
        lambda r, p: not r.verified_empty,
        "door may only be locked on a rack that is proven empty",
    ),
    Rule(
        "DOOR-HAZARD",
        "door_lock",
        1,
        lambda r, p: r.hazard,
        "door may not be locked while the rack shows a hazard",
    ),
    Rule(
        "WATER-ENERGISED",
        "sprinkler",
        1,
        lambda r, p: not r.actuators["power_breaker"].is_on,
        "rack must be de-energised (power_breaker effective) before water",
    ),
    Rule(
        "POWER-RESTORE-WET",
        "power_breaker",
        0,
        lambda r, p: r.actuators["sprinkler"].maybe_on,
        "power may not be restored while the sprinkler is running",
    ),
    Rule(
        "POWER-DARK",
        "power_breaker",
        1,
        lambda r, p: r.possibly_occupied and r.actuators["evac_light"].effective < config.ON,
        "power may not be cut on possible occupants without escape lighting",
    ),
    Rule("HVAC-SMOKE", "hvac", 1, _smoke_too_high, "cooling would recirculate smoke"),
    Rule(
        "EXHAUST-DISCHARGE",
        "exhaust_fan",
        1,
        lambda r, p: r.actuators["gas_pump"].maybe_on,
        "exhaust fan must stay off while gas is being released",
    ),
    Rule(
        "EGRESS-ALARM",
        "alarm",
        0,
        _egress_needed,
        "alarm may not be switched off while people may be at risk",
    ),
    Rule(
        "EGRESS-LIGHT",
        "evac_light",
        0,
        _egress_needed,
        "escape lighting may not be switched off while people may be at risk",
    ),
)


def evaluate(plant: PlantBelief, rack_id: int, actuator: str, value: int) -> Verdict:
    if (actuator, value) in ALWAYS_SAFE:
        return Verdict(True, "LIFE-SAFETY", "command can only reduce danger")

    rack = plant.racks.get(rack_id)
    if rack is None:
        return Verdict(False, "UNKNOWN-RACK", f"no observation for rack {rack_id}")

    for rule in RULES:
        if (rule.actuator, rule.value) == (actuator, value) and rule.violated(rack, plant):
            return Verdict(False, rule.rule_id, rule.reason)
    return Verdict(True, "OK", "no rule violated")
