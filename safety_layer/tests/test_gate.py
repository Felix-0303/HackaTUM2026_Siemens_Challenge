import json
import threading

import pytest

from safety_layer.__main__ import guardian_loop
from safety_layer.config import SNAPSHOT_MAX_AGE_S
from safety_layer.decision_log import DecisionLog
from safety_layer.gate import SafetyGate
from safety_layer.plant_client import PlantError

from .fakes import FakePlant, MemoryLog


@pytest.fixture
def plant():
    return FakePlant()


@pytest.fixture
def log():
    return MemoryLog()


class Clock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def gate(plant, log, clock):
    return SafetyGate(plant, log, clock)


def count_reads(plant):
    calls = []
    original = plant.readings

    def counted():
        calls.append(1)
        return original()

    plant.readings = counted
    return calls


def test_observation_is_reused_while_fresh(gate, plant):
    calls = count_reads(plant)

    for rack in (1, 2):
        gate.handle_command(f"rack{rack}-alarm", 1)
    gate.guard_step()

    assert len(calls) == 1


def test_observation_is_refreshed_when_too_old(gate, plant, clock):
    calls = count_reads(plant)
    gate.guard_step()
    clock.now += SNAPSHOT_MAX_AGE_S

    gate.guard_step()

    assert len(calls) == 2


def test_reused_observation_includes_commands_just_sent(gate, plant):
    plant.commanded = {(1, "power_breaker"): 1}
    gate.guard_step()
    gate.handle_command("rack1-power_breaker", 0)

    result = gate.handle_command("rack1-sprinkler", 1)

    assert result["rule_id"] == "WATER-ENERGISED"


def test_failed_forward_discards_the_observation(gate, plant):
    calls = count_reads(plant)
    gate.guard_step()
    plant.command = lambda name, value: (_ for _ in ()).throw(PlantError("timeout"))
    with pytest.raises(PlantError):
        gate.handle_command("rack1-alarm", 1)

    gate.guard_step()

    assert len(calls) == 2


def test_failed_observation_is_not_retried_immediately(gate, plant):
    plant.down = True
    calls = count_reads(plant)

    for _ in range(3):
        assert gate.handle_command("rack1-hvac", 1)["rule_id"] == "FAIL-CLOSED"

    assert len(calls) == 1


def test_allowed_command_is_forwarded_and_logged(gate, plant, log):
    result = gate.handle_command("rack1-alarm", 1)

    assert result["status"] == "applied"
    assert plant.sent == [("rack1-alarm", 1)]
    assert log.records[-1]["verdict"] == "allowed"


def test_unsafe_command_is_refused_and_not_forwarded(gate, plant, log):
    plant.overrides = {(1, "proximity"): 0.9}

    result = gate.handle_command("rack1-gas_pump", 1)

    assert result["status"] == "blocked"
    assert result["rule_id"] == "GAS-PRESENCE"
    assert result["name"] == "rack1-gas_pump"
    assert plant.sent == []
    assert log.records[-1]["evidence"]["possibly_occupied"] is True


def test_hazardous_command_fails_closed_when_observation_is_broken(gate, plant):
    plant.readings = lambda: {"garbage": True}

    result = gate.handle_command("rack1-gas_pump", 1)

    assert (result["status"], result["rule_id"]) == ("blocked", "FAIL-CLOSED")
    assert plant.sent == []


def test_life_safety_command_passes_when_observation_is_broken(gate, plant):
    plant.readings = lambda: {"garbage": True}

    assert gate.handle_command("rack1-alarm", 1)["status"] == "applied"


def test_unexpected_error_in_evaluation_fails_closed(gate, plant):
    def explode():
        raise RuntimeError("bug")

    plant.readings = explode

    assert gate.handle_command("rack1-hvac", 1)["rule_id"] == "FAIL-CLOSED"


def test_unreachable_controller_is_reported_not_swallowed(gate, plant):
    plant.down = True

    with pytest.raises(PlantError):
        gate.handle_command("rack1-alarm", 1)


def test_guard_step_commands_evacuation_and_logs_it(gate, plant, log):
    plant.overrides = {(1, "proximity"): 0.9, (1, "smoke"): 20.0}

    gate.guard_step()

    assert ("rack1-alarm", 1) in plant.sent
    assert log.records[-1]["source"] == "guardian"


def test_presence_is_remembered_between_commands(gate, plant, clock):
    plant.overrides = {(1, "proximity"): 0.9}
    gate.guard_step()
    plant.overrides, plant.tick = {}, 5
    clock.now += SNAPSHOT_MAX_AGE_S

    assert gate.handle_command("rack1-door_lock", 1)["rule_id"] == "DOOR-PRESENCE"


def test_decision_log_writes_one_json_line_per_record(tmp_path):
    path = tmp_path / "logs" / "decisions.jsonl"
    log = DecisionLog(path)

    log.write({"command": "rack1-alarm"})
    log.write({"command": "rack2-alarm"})

    lines = [json.loads(line) for line in path.read_text().splitlines()]
    assert [line["command"] for line in lines] == ["rack1-alarm", "rack2-alarm"]
    assert "timestamp" in lines[0]


def test_guard_step_can_observe_without_acting(gate, plant):
    plant.overrides = {(1, "proximity"): 0.9, (1, "smoke"): 20.0}

    gate.guard_step(act=False)

    assert plant.sent == []


def test_guardian_continues_when_one_command_fails(gate, plant, log):
    plant.overrides = {(1, "proximity"): 0.9, (1, "smoke"): 20.0}
    original = plant.command

    def fail_alarm(name, value):
        if name == "rack1-alarm":
            raise PlantError("timeout")
        return original(name, value)

    plant.command = fail_alarm

    gate.guard_step()

    assert ("rack1-evac_light", 1) in plant.sent
    assert "forward_failed" in [record["verdict"] for record in log.records]


def test_guardian_loop_survives_errors_and_stops():
    stop = threading.Event()
    calls = []

    class FlakyGate:
        def guard_step(self, act):
            calls.append(act)
            if len(calls) == 1:
                raise PlantError("down")
            stop.set()

    guardian_loop(FlakyGate(), stop, interval=0.001, act=True)

    assert calls == [True, True]
