from dataclasses import FrozenInstanceError

import pytest

from layer.contract import Command


def test_command_builds_the_actuator_name():
    command = Command(rack_id=3, actuator="gas_pump", value=1)

    assert command.name == "rack3-gas_pump"


@pytest.mark.parametrize(
    ("rack_id", "actuator", "value"),
    [(0, "alarm", 1), (11, "alarm", 1), (1, "laser", 1), (1, "alarm", 2)],
)
def test_command_rejects_invalid_input(rack_id, actuator, value):
    with pytest.raises(ValueError):
        Command(rack_id=rack_id, actuator=actuator, value=value)


def test_command_cannot_be_modified():
    command = Command(rack_id=1, actuator="alarm", value=1)

    with pytest.raises(FrozenInstanceError):
        command.value = 0
