"""Evacuation guardian: which life-safety commands should the layer send on its own?"""

from collections.abc import Iterator
from dataclasses import dataclass

from . import config
from .belief import PlantBelief, RackBelief
from .rules import needs_evacuation


@dataclass(frozen=True)
class Action:
    name: str
    value: int
    rule_id: str
    reason: str


def plan_actions(plant: PlantBelief) -> tuple[Action, ...]:
    """Only commands that change something; nothing is re-sent."""
    return tuple(action for rack in plant.racks.values() for action in _rack_actions(rack, plant))


def _rack_actions(rack: RackBelief, plant: PlantBelief) -> Iterator[Action]:
    def commanded_on(kind: str) -> bool:
        return rack.actuators[kind].commanded >= config.ON

    def action(kind: str, value: int, rule_id: str, reason: str) -> Action:
        return Action(f"rack{rack.rack_id}-{kind}", value, rule_id, reason)

    if rack.possibly_occupied and commanded_on("gas_pump"):
        yield action("gas_pump", 0, "GUARD-ABORT-GAS", "possible presence during gas release")

    if commanded_on("door_lock") and (rack.possibly_occupied or rack.hazard):
        yield action("door_lock", 0, "GUARD-UNLOCK", "possible presence or hazard behind a lock")

    if needs_evacuation(rack, plant):
        for kind in ("alarm", "evac_light"):
            if not commanded_on(kind):
                yield action(kind, 1, "GUARD-EVACUATE", "possible presence and danger in the room")
