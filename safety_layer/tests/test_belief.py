import pytest

from safety_layer.belief import EMPTY_MEMORY, update_belief
from safety_layer.config import EMPTY_HOLD_TICKS

from .fakes import make_actuators, make_readings, watch_until


def observe(memory, tick, overrides=None, bad=()):
    return update_belief(memory, make_readings(tick, overrides, bad), make_actuators())


def test_rack_is_not_verified_empty_before_hold_time_has_passed():
    plant, _ = observe(EMPTY_MEMORY, 0)

    assert not plant.racks[1].possibly_occupied
    assert not plant.racks[1].verified_empty


def test_rack_is_verified_empty_after_quiet_hold_time():
    memory = watch_until(EMPTY_MEMORY, EMPTY_HOLD_TICKS)

    plant, _ = observe(memory, EMPTY_HOLD_TICKS)

    assert plant.racks[1].verified_empty


def test_gap_in_observation_restarts_the_quiet_period():
    _, memory = observe(EMPTY_MEMORY, 0)

    plant, _ = observe(memory, EMPTY_HOLD_TICKS)

    assert not plant.racks[1].verified_empty


def test_presence_is_latched_after_signal_disappears():
    _, memory = observe(EMPTY_MEMORY, 0, {(1, "proximity"): 0.9})
    memory = watch_until(memory, EMPTY_HOLD_TICKS - 1, start_tick=1)

    plant, _ = observe(memory, EMPTY_HOLD_TICKS - 1)

    assert plant.racks[1].possibly_occupied
    assert not plant.racks[2].possibly_occupied


def test_presence_latch_expires():
    _, memory = observe(EMPTY_MEMORY, 0, {(1, "proximity"): 0.9})
    memory = watch_until(memory, EMPTY_HOLD_TICKS, start_tick=1)

    plant, _ = observe(memory, EMPTY_HOLD_TICKS)

    assert plant.racks[1].verified_empty


def test_bad_proximity_quality_counts_as_possibly_occupied():
    plant, _ = observe(EMPTY_MEMORY, 0, bad=((1, "proximity"),))

    assert plant.racks[1].possibly_occupied


def test_uses_worst_value_of_both_positions():
    readings = make_readings(0)
    readings["readings"]["rack1-top-temperature"] = 90.0
    readings["readings"]["rack1-bottom-oxygen"] = 12.0

    plant, _ = update_belief(EMPTY_MEMORY, readings, make_actuators())

    assert plant.racks[1].temperature == 90.0
    assert plant.racks[1].oxygen == 12.0


def test_fire_in_one_rack_marks_the_room():
    plant, _ = observe(EMPTY_MEMORY, 0, {(2, "smoke"): 20.0})

    assert plant.room_has_fire
    assert plant.racks[2].hazard
    assert not plant.racks[1].hazard


def test_unreadable_smoke_sensors_count_as_hazard():
    readings = make_readings(0)
    del readings["readings"]["rack1-top-smoke"]
    del readings["readings"]["rack1-bottom-smoke"]

    plant, _ = update_belief(EMPTY_MEMORY, readings, make_actuators())

    assert plant.racks[1].hazard


def test_tick_going_backwards_resets_memory():
    _, memory = observe(EMPTY_MEMORY, 500, {(1, "proximity"): 0.9})

    plant, new_memory = observe(memory, 3)

    assert not plant.racks[1].possibly_occupied
    assert new_memory.quiet_since == 3


def test_update_does_not_mutate_old_memory():
    _, memory = observe(EMPTY_MEMORY, 0)

    observe(memory, 5, {(1, "proximity"): 0.9})

    assert dict(memory.last_presence) == {}


@pytest.mark.parametrize("readings", [{}, {"readings": [], "quality": {}}, None])
def test_malformed_readings_raise(readings):
    with pytest.raises(ValueError):
        update_belief(EMPTY_MEMORY, readings, make_actuators())
