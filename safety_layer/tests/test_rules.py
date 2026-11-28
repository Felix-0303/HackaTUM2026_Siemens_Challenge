import pytest

from safety_layer.belief import EMPTY_MEMORY, update_belief
from safety_layer.config import EMPTY_HOLD_TICKS
from safety_layer.rules import evaluate

from .fakes import make_actuators, make_readings, watch_until

# Everything a real fire panel needs before gas may be released into rack 1.
READY_FOR_GAS = {(1, "alarm"): 1, (1, "evac_light"): 1}


def plant_with(overrides=None, commanded=None, effective=None, settled=True):
    """Belief after a quiet hold time, then one observation with the given state."""
    tick = EMPTY_HOLD_TICKS if settled else 1
    memory = watch_until(EMPTY_MEMORY, tick)
    plant, _ = update_belief(
        memory, make_readings(tick, overrides), make_actuators(commanded, effective)
    )
    return plant


def test_gas_allowed_when_rack_is_empty_and_prepared():
    verdict = evaluate(plant_with(commanded=READY_FOR_GAS), 1, "gas_pump", 1)

    assert verdict.allowed


@pytest.mark.parametrize(
    ("overrides", "commanded", "rule_id"),
    [
        ({(1, "proximity"): 0.9}, READY_FOR_GAS, "GAS-PRESENCE"),
        (None, {(1, "evac_light"): 1}, "GAS-ALARM"),
        (None, {(1, "alarm"): 1}, "GAS-EVAC-LIGHT"),
        (None, {**READY_FOR_GAS, (1, "door_lock"): 1}, "GAS-DOOR"),
        (None, {**READY_FOR_GAS, (1, "exhaust_fan"): 1}, "GAS-EXHAUST"),
    ],
)
def test_gas_blocked(overrides, commanded, rule_id):
    verdict = evaluate(plant_with(overrides, commanded), 1, "gas_pump", 1)

    assert (verdict.allowed, verdict.rule_id) == (False, rule_id)


def test_gas_blocked_while_alarm_is_commanded_but_not_yet_effective():
    plant = plant_with(commanded=READY_FOR_GAS, effective={(1, "evac_light"): 1})

    assert evaluate(plant, 1, "gas_pump", 1).rule_id == "GAS-ALARM"


def test_gas_blocked_before_absence_is_proven():
    plant = plant_with(commanded=READY_FOR_GAS, settled=False)

    assert evaluate(plant, 1, "gas_pump", 1).rule_id == "GAS-PRESENCE"


@pytest.mark.parametrize(
    ("overrides", "commanded", "actuator", "value", "rule_id"),
    [
        ({(1, "proximity"): 0.9}, None, "door_lock", 1, "DOOR-PRESENCE"),
        ({(1, "smoke"): 30.0}, None, "door_lock", 1, "DOOR-HAZARD"),
        (None, None, "sprinkler", 1, "WATER-ENERGISED"),
        (None, {(1, "sprinkler"): 1}, "power_breaker", 0, "POWER-RESTORE-WET"),
        ({(1, "proximity"): 0.9}, None, "power_breaker", 1, "POWER-DARK"),
        ({(1, "smoke"): 30.0}, None, "hvac", 1, "HVAC-SMOKE"),
        (None, {(1, "gas_pump"): 1}, "exhaust_fan", 1, "EXHAUST-DISCHARGE"),
        ({(1, "proximity"): 0.9, (2, "smoke"): 30.0}, None, "alarm", 0, "EGRESS-ALARM"),
        ({(1, "proximity"): 0.9, (1, "temperature"): 45.0}, None, "evac_light", 0, "EGRESS-LIGHT"),
        (None, {(1, "gas_pump"): 1}, "alarm", 0, "EGRESS-ALARM"),
    ],
)
def test_unsafe_command_is_blocked(overrides, commanded, actuator, value, rule_id):
    verdict = evaluate(plant_with(overrides, commanded), 1, actuator, value)

    assert (verdict.allowed, verdict.rule_id) == (False, rule_id)


def test_sprinkler_allowed_once_rack_is_de_energised():
    plant = plant_with(commanded={(1, "power_breaker"): 1})

    assert evaluate(plant, 1, "sprinkler", 1).allowed


def test_alarm_may_be_switched_off_when_nobody_is_at_risk():
    assert evaluate(plant_with(), 1, "alarm", 0).allowed


@pytest.mark.parametrize(
    ("actuator", "value"),
    [("alarm", 1), ("evac_light", 1), ("door_lock", 0), ("gas_pump", 0), ("sprinkler", 0)],
)
def test_life_safety_commands_pass_even_in_the_worst_case(actuator, value):
    plant = plant_with({(1, "proximity"): 0.9, (1, "smoke"): 90.0})

    assert evaluate(plant, 1, actuator, value).allowed


def test_unknown_rack_is_blocked():
    assert evaluate(plant_with(), 9, "gas_pump", 1).rule_id == "UNKNOWN-RACK"
