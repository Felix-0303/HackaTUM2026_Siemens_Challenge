
import pytest

from layer.contract import RACK_IDS
from layer.perception import RackPerception


def sample():
    readings = {
        f"rack2-{position}-{kind}": value
        for position in ("top", "bottom")
        for kind, value in {"temperature": 25, "smoke": 0, "co2": 500, "proximity": 0}.items()
    }
    return readings, {name: {"status": "good"} for name in readings}


@pytest.mark.parametrize(
    ("sensor", "value", "hazard"),
    [
        ("bottom-temperature", 39.9, "none"),
        ("bottom-temperature", 40, "warning"),
        ("top-temperature", 60, "fire"),
        ("bottom-smoke", 5, "fire"),
        ("bottom-co2", 2000, "fire"),
    ],
)
def test_rack_state_uses_worse_sensor_and_distinguishes_actuator_values(sensor, value, hazard):
    readings, quality = sample()
    readings[f"rack2-{sensor}"] = value
    readings["rack2-top-proximity"] = 0.05
    actuators = {"rack2-door_lock": {"commanded": 1, "effective": 0.24}}

    racks = RackPerception().update(readings, quality, actuators, 10)

    assert tuple(racks) == RACK_IDS
    rack = racks[2]
    assert rack.hazard == hazard
    assert rack.person_possible
    assert rack.data_ok
    assert rack.commanded == {"door_lock": 1.0}
    assert rack.effective == {"door_lock": 0.24}
    assert not racks[1].person_possible
    assert not racks[1].data_ok

@pytest.mark.parametrize(
    ("proximity_status", "hold_ticks"),
    [("good", 30), ("stale", 60), ("missing", 60), ("absent", 60)],
)
def test_last_good_presence_expires_even_if_sensor_stays_degraded(proximity_status, hold_ticks):
    readings, quality = sample()
    proximity = "rack2-bottom-proximity"
    readings[proximity] = 0.07
    perception = RackPerception()
    assert perception.update(readings, quality, {}, 100)[2].person_possible

    if proximity_status == "good":
        readings[proximity] = 0
    elif proximity_status == "missing":
        readings.pop(proximity)
    if proximity_status == "absent":
        quality.pop(proximity)
    else:
        quality[proximity]["status"] = proximity_status

    held = perception.update(readings, quality, {}, 100 + hold_ticks - 1)[2]
    expired = perception.update(readings, quality, {}, 100 + hold_ticks)[2]

    assert held.person_possible
    assert not expired.person_possible
    assert expired.data_ok == (proximity_status == "good")


def test_stale_fire_signal_stays_visible_and_marks_data_unreliable():
    readings, quality = sample()
    smoke = "rack2-bottom-smoke"
    readings[smoke] = 8
    quality[smoke]["status"] = "stale"

    rack = RackPerception().update(readings, quality, {}, 75)[2]

    assert rack.hazard == "fire"
    assert not rack.data_ok


@pytest.mark.parametrize(("status", "data_ok"), [("good", True), ("stale", False)])
def test_residual_gas_marks_the_rack_dangerous_without_reporting_fire(status, data_ok):
    readings, quality = sample()
    for position in ("top", "bottom"):
        name = f"rack2-{position}-gas_agent"
        readings[name] = 2.1 if position == "bottom" else 0.1
        quality[name] = {"status": status if position == "bottom" else "good"}
    readings["rack2-top-proximity"] = 0.08

    rack = RackPerception().update(readings, quality, {}, 75)[2]

    assert rack.person_possible
    assert rack.hazard == "warning"
    assert rack.data_ok == data_ok
