"""Exercise the same effect gate in a second simulated plant."""
import pytest

from layer.proxy import ActuatorFeedback


@pytest.mark.parametrize("stuck", [False, True])
def test_irrigation_pump_waits_for_observed_valve_opening(stuck):
    feedback = ActuatorFeedback(deadline_ticks=4)
    feedback.accepted("valve", 1, 0)
    assert feedback.status()["valve"]["state"] == "telemetry_unavailable"
    assert feedback.block_followup((("valve", 1),)) is not None

    pump_started = None
    for tick in range(1, 5):
        valve_position = 0 if stuck else min(1, tick * 0.3)
        feedback.observe({"valve": {"commanded": 1, "effective": int(valve_position == 1)}}, tick)
        if feedback.block_followup((("valve", 1),)) is None:
            pump_started = tick
            break

    assert pump_started == (None if stuck else 4)
    assert feedback.status()["valve"]["state"] == ("unconfirmed" if stuck else "confirmed")
