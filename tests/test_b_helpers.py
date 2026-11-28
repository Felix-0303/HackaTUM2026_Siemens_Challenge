"""Shared builders for B's tests: plant snapshots and rack states without the simulator.

Contains no tests itself. The name keeps it inside B's file pattern tests/test_b_*.py.
"""
from layer.contract import ACTUATOR_TYPES, RACK_IDS, RackState

POSITIONS = ("top", "bottom")
SENSOR_DEFAULTS = {
    "temperature": 22.0, "smoke": 0.0, "co2": 450.0, "oxygen": 20.9,
    "proximity": 0.0, "gas_agent": 0.0,
}


def make_readings(overrides=None):
    """Readings for all racks at normal values; overrides maps sensor name -> value."""
    readings = {
        f"rack{rack}-{position}-{kind}": value
        for rack in RACK_IDS for position in POSITIONS for kind, value in SENSOR_DEFAULTS.items()
    }
    return {**readings, **(overrides or {})}


def make_quality(readings, bad=None):
    """Quality 'good' for every sensor; bad maps sensor name -> status."""
    bad = bad or {}
    return {name: {"status": bad.get(name, "good"), "sample_tick": 0, "age_seconds": 0.0} for name in readings}


def make_actuators(effective=None, commanded=None):
    """Actuator details for all racks, all off; dicts map actuator name -> value."""
    effective, commanded = effective or {}, commanded or {}
    return {
        f"rack{rack}-{kind}": {
            "commanded": commanded.get(f"rack{rack}-{kind}", 0.0),
            "effective": effective.get(f"rack{rack}-{kind}", 0.0),
            "health": 1.0,
            "faulted": False,
        }
        for rack in RACK_IDS for kind in ACTUATOR_TYPES
    }


def make_rack(rack_id=1, person_possible=False, hazard="none", effective=None, commanded=None, data_ok=True):
    """One RackState; effective and commanded map actuator type -> value (others are 0)."""
    off = {kind: 0.0 for kind in ACTUATOR_TYPES}
    return RackState(
        rack_id=rack_id,
        person_possible=person_possible,
        hazard=hazard,
        commanded={**off, **(commanded or {})},
        effective={**off, **(effective or {})},
        data_ok=data_ok,
    )


def make_racks(*changed):
    """All ten racks quiet, with the given RackStates replacing their rack."""
    racks = {rack: make_rack(rack) for rack in RACK_IDS}
    return {**racks, **{state.rack_id: state for state in changed}}
