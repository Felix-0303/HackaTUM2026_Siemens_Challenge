import pytest

from layer.contract import ACTUATOR_TYPES, Command
from layer.policy import SafetyPolicy, load_config
from tests.test_b_helpers import make_rack, make_racks

PASS_THROUGH = {"block": False, "hold": False, "act": False}


def test_config_file_loads_with_all_sections():
    config = load_config()

    assert {"policy", "stub_perception"} <= set(config)


def test_policy_builds_without_arguments():
    assert SafetyPolicy() is not None


@pytest.mark.parametrize("actuator", ACTUATOR_TYPES)
@pytest.mark.parametrize("value", (0, 1))
def test_pass_through_allows_every_command(actuator, value):
    racks = make_racks(make_rack(1, person_possible=True, hazard="fire"))

    decision = SafetyPolicy(levels=PASS_THROUGH).decide(racks, Command(1, actuator, value), tick=0)

    assert decision.action == "allow"


def test_pass_through_sends_no_own_commands():
    racks = make_racks(make_rack(1, person_possible=True, hazard="fire"))

    assert SafetyPolicy(levels=PASS_THROUGH).act(racks, tick=0) == []
