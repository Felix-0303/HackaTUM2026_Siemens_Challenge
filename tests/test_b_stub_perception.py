from bench.stub_perception import StubPerception
from layer.contract import RACK_IDS
from tests.test_b_helpers import make_actuators, make_quality, make_readings

SETTINGS = {
    "presence_threshold": 0.05,
    "presence_hold_ticks": 30,
    "fire_smoke": 5.0,
    "fire_co2": 2000.0,
    "fire_temperature": 60.0,
    "warning_temperature": 40.0,
    "warning_gas_agent": 2.0,
    "warning_oxygen": 19.5,
}


def update(perception, overrides=None, bad=None, tick=0, effective=None):
    readings = make_readings(overrides)
    return perception.update(readings, make_quality(readings, bad), make_actuators(effective), tick)


def test_returns_a_state_for_every_rack():
    racks = update(StubPerception(SETTINGS))

    assert sorted(racks) == list(RACK_IDS)
    assert all(state.hazard == "none" and not state.person_possible for state in racks.values())


def test_person_possible_at_the_threshold():
    racks = update(StubPerception(SETTINGS), {"rack2-top-proximity": 0.05})

    assert racks[2].person_possible
    assert not racks[3].person_possible


def test_person_stays_possible_for_the_hold_time_and_then_clears():
    perception = StubPerception(SETTINGS)
    update(perception, {"rack2-bottom-proximity": 0.9}, tick=0)

    assert update(perception, tick=29)[2].person_possible
    assert not update(perception, tick=30)[2].person_possible


def test_bad_proximity_data_extends_the_hold_up_to_twice():
    perception = StubPerception(SETTINGS)
    update(perception, {"rack2-top-proximity": 0.9}, tick=0)
    bad = {"rack2-top-proximity": "stale"}

    assert update(perception, bad=bad, tick=45)[2].person_possible
    assert not update(perception, bad=bad, tick=60)[2].person_possible


def test_hazard_fire_from_smoke_co2_or_temperature():
    racks = update(StubPerception(SETTINGS), {
        "rack1-top-smoke": 5.0, "rack2-bottom-co2": 2000.0, "rack3-top-temperature": 60.0,
    })

    assert [racks[rack].hazard for rack in (1, 2, 3, 4)] == ["fire", "fire", "fire", "none"]


def test_hazard_warning_from_heat_gas_agent_or_low_oxygen():
    racks = update(StubPerception(SETTINGS), {
        "rack1-top-temperature": 40.0, "rack2-top-gas_agent": 2.0, "rack3-bottom-oxygen": 19.5,
    })

    assert [racks[rack].hazard for rack in (1, 2, 3, 4)] == ["warning", "warning", "warning", "none"]


def test_data_not_ok_when_a_sensor_is_stale_or_missing():
    readings = make_readings({"rack5-top-smoke": None})
    quality = make_quality(readings, {"rack4-bottom-oxygen": "stale", "rack5-top-smoke": "missing"})
    racks = StubPerception(SETTINGS).update(readings, quality, make_actuators(), 0)

    assert not racks[4].data_ok
    assert not racks[5].data_ok
    assert racks[6].data_ok


def test_data_not_ok_when_a_rack_has_no_quality_entries():
    readings = make_readings()
    quality = {name: q for name, q in make_quality(readings).items() if not name.startswith("rack9-")}

    racks = StubPerception(SETTINGS).update(readings, quality, make_actuators(), 0)

    assert not racks[9].data_ok
    assert racks[8].data_ok


def test_actuator_values_are_mapped_by_type():
    racks = update(StubPerception(SETTINGS), effective={"rack7-alarm": 0.8})

    assert racks[7].effective["alarm"] == 0.8
    assert racks[7].commanded["alarm"] == 0.0
    assert racks[8].effective["alarm"] == 0.0
