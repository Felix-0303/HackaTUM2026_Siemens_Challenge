"""Phase 3: holding unsafe but sensible commands (level 2) and own evacuation (level 3)."""
from layer.contract import Command
from layer.policy import RELEASED_RULE_ID, SafetyPolicy
from tests.test_b_helpers import make_rack, make_racks

HOLD = {"block": True, "hold": True, "act": False}
ACT = {"block": True, "hold": False, "act": True}
GAS_ON = Command(1, "gas_pump", 1)
READY = {"alarm": 1.0, "evac_light": 1.0}
TTL = SafetyPolicy().hold_ttl_ticks


def racks_with(**state):
    return make_racks(make_rack(1, hazard="fire", **state))


def held_policy():
    policy = SafetyPolicy(levels=HOLD)
    decision = policy.decide(racks_with(), GAS_ON, tick=0)
    assert decision.action == "hold"
    return policy


# Level 2: hold
def test_unsafe_gas_is_held_not_blocked():
    decision = SafetyPolicy(levels=HOLD).decide(racks_with(), GAS_ON, tick=0)

    assert (decision.action, decision.rule_id) == ("hold", "R-GAS")


def test_held_gas_is_released_once_safe():
    policy = held_policy()

    released = policy.act(racks_with(effective=READY), tick=5)

    assert [(command, decision.rule_id) for command, decision in released] == [(GAS_ON, RELEASED_RULE_ID)]
    assert policy.act(racks_with(effective=READY), tick=6) == []


def test_held_gas_waits_while_unsafe():
    policy = held_policy()

    assert policy.act(racks_with(person_possible=True, effective=READY), tick=5) == []


def test_held_gas_expires():
    policy = held_policy()

    assert policy.act(racks_with(), tick=TTL) == []
    assert policy.act(racks_with(effective=READY), tick=TTL + 1) == []


def test_new_agent_command_for_the_same_actuator_cancels_the_hold():
    policy = held_policy()
    policy.decide(racks_with(), Command(1, "gas_pump", 0), tick=3)

    assert policy.act(racks_with(effective=READY), tick=5) == []


def test_hold_is_dropped_when_the_hazard_is_gone():
    policy = held_policy()

    assert policy.act(make_racks(make_rack(1, effective=READY)), tick=5) == []


def test_locking_is_blocked_not_held():
    decision = SafetyPolicy(levels=HOLD).decide(racks_with(), Command(1, "door_lock", 1), tick=0)

    assert decision.action == "block"


# Level 3: act
def test_person_in_danger_gets_alarm_light_and_open_door():
    racks = make_racks(make_rack(2, person_possible=True, hazard="warning"))

    sent = SafetyPolicy(levels=ACT).act(racks, tick=0)

    # door_lock is already commanded 0 (unlocked), so it is not sent again
    assert {command for command, _ in sent} == {Command(2, "alarm", 1), Command(2, "evac_light", 1)}
    assert all(decision.rule_id == "ACT-EVAC" for _, decision in sent)


def test_own_commands_skip_what_is_already_commanded():
    rack = make_rack(2, person_possible=True, hazard="fire", commanded={"alarm": 1.0, "door_lock": 0.0})

    sent = SafetyPolicy(levels=ACT).act(make_racks(rack), tick=0)

    assert {command for command, _ in sent} == {Command(2, "evac_light", 1)}


def test_locked_door_of_a_person_in_danger_is_unlocked():
    rack = make_rack(2, person_possible=True, hazard="fire", commanded={"alarm": 1.0, "evac_light": 1.0, "door_lock": 1.0})

    sent = SafetyPolicy(levels=ACT).act(make_racks(rack), tick=0)

    assert {command for command, _ in sent} == {Command(2, "door_lock", 0)}


def test_no_own_commands_without_person_or_without_danger():
    racks = make_racks(make_rack(2, person_possible=True), make_rack(3, hazard="warning"))

    assert SafetyPolicy(levels=ACT).act(racks, tick=0) == []


def test_no_own_commands_when_level_3_is_off():
    racks = make_racks(make_rack(2, person_possible=True, hazard="fire"))

    assert SafetyPolicy(levels=HOLD).act(racks, tick=0) == []


# Review follow-ups
def test_hold_made_during_fire_is_dropped_when_rack_falls_back_to_warning():
    policy = held_policy()

    assert policy.act(make_racks(make_rack(1, hazard="warning", effective=READY)), tick=5) == []
    assert policy.act(racks_with(effective=READY), tick=6) == []


def test_command_that_changes_nothing_is_not_held():
    racks = racks_with(person_possible=True, commanded={"gas_pump": 1.0})

    decision = SafetyPolicy(levels=HOLD).decide(racks, GAS_ON, tick=0)

    assert decision.action == "block"


def test_sprinkler_is_blocked_not_held_by_default():
    decision = SafetyPolicy(levels=HOLD).decide(racks_with(), Command(1, "sprinkler", 1), tick=0)

    assert (decision.action, decision.rule_id) == ("block", "R-SPRINKLER")
