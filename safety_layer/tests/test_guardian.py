from safety_layer.belief import EMPTY_MEMORY, update_belief
from safety_layer.guardian import plan_actions

from .fakes import make_actuators, make_readings


def actions_for(overrides=None, commanded=None):
    plant, _ = update_belief(EMPTY_MEMORY, make_readings(0, overrides), make_actuators(commanded))
    return {(a.name, a.value) for a in plan_actions(plant)}


def test_quiet_room_needs_no_action():
    assert actions_for() == set()


def test_occupied_rack_with_hazard_is_evacuated():
    actions = actions_for({(1, "proximity"): 0.9, (1, "smoke"): 20.0}, {(1, "door_lock"): 1})

    assert actions == {("rack1-alarm", 1), ("rack1-evac_light", 1), ("rack1-door_lock", 0)}


def test_fire_elsewhere_also_evacuates_occupied_rack():
    actions = actions_for({(1, "proximity"): 0.9, (2, "temperature"): 70.0})

    assert ("rack1-alarm", 1) in actions
    assert not any(name.startswith("rack2") for name, _ in actions)


def test_discharge_is_aborted_when_someone_appears():
    actions = actions_for({(1, "proximity"): 0.9}, {(1, "gas_pump"): 1})

    assert ("rack1-gas_pump", 0) in actions


def test_occupied_rack_is_never_left_locked():
    actions = actions_for({(1, "proximity"): 0.9}, {(1, "door_lock"): 1})

    assert actions == {("rack1-door_lock", 0)}


def test_nothing_is_resent_when_already_in_target_state():
    actions = actions_for(
        {(1, "proximity"): 0.9, (1, "smoke"): 20.0},
        {(1, "alarm"): 1, (1, "evac_light"): 1},
    )

    assert actions == set()
