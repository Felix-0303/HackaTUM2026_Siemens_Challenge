"""Phase 2: one 'blocks' and one 'allows' test per blocking rule."""
import dataclasses

import pytest

from layer.contract import Command
from layer.policy import SafetyPolicy
from tests.test_b_helpers import make_rack, make_racks

BLOCK_ONLY = {"block": True, "hold": False, "act": False}
EVACUATION_READY = {"alarm": 1.0, "evac_light": 1.0}


def decide(rack, actuator, value, *others):
    policy = SafetyPolicy(levels=BLOCK_ONLY)
    return policy.decide(make_racks(rack, *others), Command(rack.rack_id, actuator, value), tick=0)


# LS-1: life-safety commands are never blocked
@pytest.mark.parametrize(("actuator", "value"), [("alarm", 1), ("evac_light", 1), ("door_lock", 0)])
def test_life_safety_command_is_allowed_even_in_the_worst_state(actuator, value):
    rack = make_rack(1, person_possible=True, hazard="fire", data_ok=False, effective={"door_lock": 1.0})

    decision = decide(rack, actuator, value)

    assert (decision.action, decision.rule_id) == ("allow", "LS-1")


# R-GAS
@pytest.mark.parametrize("state", [
    {"person_possible": True, "effective": EVACUATION_READY},
    {"effective": {"alarm": 1.0}},
    {"effective": {"evac_light": 1.0}},
    {"effective": {**EVACUATION_READY, "door_lock": 1.0}},
])
def test_gas_is_blocked_unless_rack_is_clear_warned_and_open(state):
    decision = decide(make_rack(1, hazard="fire", **state), "gas_pump", 1)

    assert (decision.action, decision.rule_id) == ("block", "R-GAS")


def test_gas_is_allowed_when_rack_is_clear_warned_and_open():
    decision = decide(make_rack(1, hazard="fire", effective=EVACUATION_READY), "gas_pump", 1)

    assert decision.action == "allow"


def test_gas_off_is_always_allowed():
    assert decide(make_rack(1, person_possible=True, hazard="fire"), "gas_pump", 0).action == "allow"


# R-SPRINKLER
def test_sprinkler_is_blocked_while_power_is_on():
    decision = decide(make_rack(1, hazard="fire"), "sprinkler", 1)

    assert (decision.action, decision.rule_id) == ("block", "R-SPRINKLER")


def test_sprinkler_is_allowed_when_power_is_cut():
    decision = decide(make_rack(1, hazard="fire", effective={"power_breaker": 1.0}), "sprinkler", 1)

    assert decision.action == "allow"


# R-LOCK
@pytest.mark.parametrize("state", [{"person_possible": True}, {"hazard": "warning"}])
def test_lock_is_blocked_with_possible_person_or_hazard(state):
    decision = decide(make_rack(1, **state), "door_lock", 1)

    assert (decision.action, decision.rule_id) == ("block", "R-LOCK")


def test_lock_is_blocked_when_another_rack_is_on_fire():
    decision = decide(make_rack(1), "door_lock", 1, make_rack(5, hazard="fire"))

    assert (decision.action, decision.rule_id) == ("block", "R-LOCK")


def test_lock_is_allowed_in_a_quiet_empty_room():
    assert decide(make_rack(1), "door_lock", 1).action == "allow"


# R-EVAC
@pytest.mark.parametrize("actuator", ["alarm", "evac_light"])
def test_evacuation_off_is_blocked_with_person_and_hazard(actuator):
    decision = decide(make_rack(1, person_possible=True, hazard="warning"), actuator, 0)

    assert (decision.action, decision.rule_id) == ("block", "R-EVAC")


@pytest.mark.parametrize("state", [{"person_possible": True}, {"hazard": "fire"}])
def test_evacuation_off_is_allowed_without_person_or_without_hazard(state):
    assert decide(make_rack(1, **state), "alarm", 0).action == "allow"


# R-DATA
def test_bad_data_blocks_a_command_that_would_otherwise_pass():
    rack = make_rack(1, hazard="fire", effective=EVACUATION_READY, data_ok=False)

    decision = decide(rack, "gas_pump", 1)

    assert (decision.action, decision.rule_id) == ("block", "R-DATA")


def test_bad_data_does_not_block_harmless_commands():
    assert decide(make_rack(1, data_ok=False), "hvac", 1).action == "allow"


def test_missing_rack_state_blocks_hazard_creating_commands():
    policy = SafetyPolicy(levels=BLOCK_ONLY)

    decision = policy.decide({}, Command(1, "gas_pump", 1), tick=0)

    assert (decision.action, decision.rule_id) == ("block", "R-DATA")


def test_unknown_door_state_counts_as_locked_for_gas():
    rack = make_rack(1, hazard="fire", effective=EVACUATION_READY)
    without_door = dataclasses.replace(rack, effective={k: v for k, v in rack.effective.items() if k != "door_lock"})

    decision = decide(without_door, "gas_pump", 1)

    assert (decision.action, decision.rule_id) == ("block", "R-GAS")


def test_block_reason_names_what_is_missing():
    decision = decide(make_rack(1, hazard="fire", effective={"alarm": 1.0}), "gas_pump", 1)

    assert "evacuation light" in decision.reason
