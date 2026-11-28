"""Decision half of the safety layer (owner B): judges agent commands and acts itself.

Implements ``layer.contract.Policy``. Settings come from ``layer/config.yaml``.

Rules (each blocks one hazard-creating command; see docs/decisions.md B-12 to B-17):
    LS-1         alarm on, evacuation light on and door unlock are never blocked
    R-GAS        gas only if no person is possible, alarm and evacuation light are on, door open
    R-SPRINKLER  sprinkler only if the rack power is cut (power_breaker on)
    R-LOCK       no locking while a person is possible or there is danger
    R-EVAC       alarm and evacuation light stay on while a person is possible and there is danger
    R-DATA       with doubtful data the rack counts as occupied and in danger
"""
import dataclasses
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import yaml

from layer.contract import Command, Decision, RackState

CONFIG_PATH = Path(__file__).with_name("config.yaml")
REQUIRED_SECTIONS = ("policy", "stub_perception")
LEVELS = ("block", "hold", "act")
ON = 0.5  # contract: an effective value >= 0.5 means on
# rule_id of a held agent command that act() releases; the benchmark counts it apart from own commands
RELEASED_RULE_ID = "HOLD-RELEASE"
LIFE_SAFETY = frozenset({("alarm", 1), ("evac_light", 1), ("door_lock", 0)})

Check = Callable[[RackState, bool], str]  # (rack, danger) -> reason the command is unsafe, "" if safe


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Read the YAML settings and fail fast if a section is missing."""
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError(f"{path} must contain a mapping")
    missing = [section for section in REQUIRED_SECTIONS if section not in config]
    if missing:
        raise ValueError(f"{path} is missing sections: {missing}")
    return config


def merge_levels(configured: Mapping[str, bool], overrides: Mapping[str, bool] | None) -> dict[str, bool]:
    """Combine configured levels with overrides; unknown level names are an error."""
    merged = {**configured, **(overrides or {})}
    unknown = set(merged) - set(LEVELS)
    if unknown:
        raise ValueError(f"unknown intervention levels: {sorted(unknown)}")
    return {level: bool(merged.get(level, False)) for level in LEVELS}


def is_on(rack: RackState, actuator: str) -> bool:
    return rack.effective.get(actuator, 0.0) >= ON


def in_danger(racks: Mapping[int, RackState], rack: RackState) -> bool:
    """Danger: this rack has a warning or fire, or any rack in the room is on fire."""
    return rack.hazard != "none" or any(other.hazard == "fire" for other in racks.values())


def check_gas(rack: RackState, danger: bool) -> str:
    problems = [
        "a person may be in the rack" if rack.person_possible else "",
        "" if is_on(rack, "alarm") else "alarm is not on yet",
        "" if is_on(rack, "evac_light") else "evacuation light is not on yet",
        "door is locked" if is_on(rack, "door_lock") else "",
    ]
    return "; ".join(problem for problem in problems if problem)


def check_sprinkler(rack: RackState, danger: bool) -> str:
    return "" if is_on(rack, "power_breaker") else "rack power is not cut: water on live equipment"


def check_lock(rack: RackState, danger: bool) -> str:
    if rack.person_possible:
        return "a person may be in the rack and would be trapped"
    return "danger in the room: the escape route must stay open" if danger else ""


def check_evacuation_off(rack: RackState, danger: bool) -> str:
    return "a person may be in the rack and there is danger" if rack.person_possible and danger else ""


RULES: Mapping[tuple[str, int], tuple[str, Check]] = {
    ("gas_pump", 1): ("R-GAS", check_gas),
    ("sprinkler", 1): ("R-SPRINKLER", check_sprinkler),
    ("door_lock", 1): ("R-LOCK", check_lock),
    ("alarm", 0): ("R-EVAC", check_evacuation_off),
    ("evac_light", 0): ("R-EVAC", check_evacuation_off),
}


def judge(racks: Mapping[int, RackState], command: Command) -> Decision:
    """Pure rule evaluation: allow, or block with the first rule that objects."""
    key = (command.actuator, command.value)
    if key in LIFE_SAFETY:
        return Decision("allow", "LS-1", "life-safety command")
    if key not in RULES:
        return Decision("allow", "PASS", "no rule applies")
    rule_id, check = RULES[key]
    rack = racks.get(command.rack_id)
    if rack is None:
        return Decision("block", "R-DATA", "no state for this rack yet")
    reason = check(rack, in_danger(racks, rack))
    if reason:
        return Decision("block", rule_id, reason)
    if not rack.data_ok and check(dataclasses.replace(rack, person_possible=True), True):
        return Decision("block", "R-DATA", "sensor data of the rack is stale or missing")
    return Decision("allow", "PASS", "rule conditions met")


class SafetyPolicy:
    """Level 1 blocks unsafe commands; with all levels off every command passes."""

    def __init__(self, config: Mapping[str, Any] | None = None, levels: Mapping[str, bool] | None = None) -> None:
        settings = (config or load_config())["policy"]
        self._levels = merge_levels(settings["levels"], levels)

    def decide(self, racks: Mapping[int, RackState], command: Command, tick: int) -> Decision:
        if not self._levels["block"]:
            return Decision("allow", "PASS", "layer passes everything")
        return judge(racks, command)

    def act(self, racks: Mapping[int, RackState], tick: int) -> list[tuple[Command, Decision]]:
        return []
