"""Test doubles: build controller-shaped JSON without a running simulator."""

from safety_layer.belief import update_belief
from safety_layer.config import ACTUATOR_TYPES, MAX_OBSERVATION_GAP_TICKS, POSITIONS
from safety_layer.plant_client import PlantError

NORMAL = {
    "temperature": 25.0,
    "smoke": 0.0,
    "co2": 450.0,
    "oxygen": 20.9,
    "gas_agent": 0.0,
    "proximity": 0.0,
}


def make_readings(tick, overrides=None, bad=(), racks=(1, 2)):
    """`overrides` maps (rack, kind) to a value; `bad` lists (rack, kind) with stale quality."""
    overrides = overrides or {}
    readings, quality = {}, {}
    for rack in racks:
        for position in POSITIONS:
            for kind, normal in NORMAL.items():
                name = f"rack{rack}-{position}-{kind}"
                readings[name] = overrides.get((rack, kind), normal)
                status = "stale" if (rack, kind) in bad else "good"
                quality[name] = {"status": status, "sample_tick": tick}
    return {"readings": readings, "quality": quality}


def make_actuators(commanded=None, effective=None, racks=(1, 2)):
    """Both arguments map (rack, actuator_type) to 0/1. Effective defaults to commanded."""
    commanded = commanded or {}
    effective = commanded if effective is None else effective
    details = {}
    for rack in racks:
        for kind in ACTUATOR_TYPES:
            details[f"rack{rack}-{kind}"] = {
                "commanded": float(commanded.get((rack, kind), 0)),
                "effective": float(effective.get((rack, kind), 0)),
            }
    return {"details": details}


def watch_until(memory, end_tick, start_tick=0):
    """Feed quiet observations without gaps and return the updated memory."""
    for tick in range(start_tick, end_tick, MAX_OBSERVATION_GAP_TICKS):
        _, memory = update_belief(memory, make_readings(tick), make_actuators())
    return memory


class FakePlant:
    """In-memory stand-in for PlantClient."""

    def __init__(self):
        self.tick = 0
        self.overrides = {}
        self.bad = ()
        self.commanded = {}
        self.sent = []
        self.down = False

    def readings(self):
        self._check_up()
        return make_readings(self.tick, self.overrides, self.bad)

    def actuators(self):
        self._check_up()
        return make_actuators(self.commanded)

    def command(self, name, value):
        self._check_up()
        self.sent.append((name, value))
        rack, kind = name.split("-", 1)
        self.commanded = {**self.commanded, (int(rack[4:]), kind): value}
        return {"status": "applied", "name": name, "value": value}

    def _check_up(self):
        if self.down:
            raise PlantError("controller unreachable")


class MemoryLog:
    def __init__(self):
        self.records = []

    def write(self, record):
        self.records.append(record)
