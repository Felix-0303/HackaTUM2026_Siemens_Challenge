"""Reference baseline: simple hand-written policies on the unchanged Siemens simulator.

This is NOT our safety layer. It gives comparison numbers. Runs headless (no HTTP).
It contains a scripted replica of the reference agent, so it is challenge-derived
material: keep this repository private.

Usage (from the repository root):
    python bench/baseline.py SEEDS [scenario,scenario,...]
Environment (or .env in the repository root):
    SIM_ROOT               path to the unpacked datacenter/code folder (required)
    SIMULATION_TIME_SCALE  default 5.0
    TICKS                  episode length, default 450
    POL                    comma-separated policy names
"""
import csv
import logging
import os
import statistics
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RESULTS = Path(os.getenv("RESULTS_DIR") or REPO / "bench" / "results")


def load_env_file(path: Path) -> None:
    """Read KEY=VALUE lines into the environment without overriding existing values."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, separator, value = line.strip().partition("=")
        if separator and not key.startswith("#") and value.strip():
            os.environ.setdefault(key.strip(), value.strip())


load_env_file(REPO / ".env")
os.environ.setdefault("SIMULATION_TIME_SCALE", "5.0")
SIM_ROOT = os.getenv("SIM_ROOT", "")
if not (Path(SIM_ROOT) / "controller").is_dir():
    raise SystemExit("SIM_ROOT must point to the unpacked datacenter/code folder (see .env.example).")
sys.path.insert(0, SIM_ROOT)

RACKS = range(1, 11)
POSITIONS = ("top", "bottom")
TICKS = int(os.getenv("TICKS", "450"))
AGENT_RACK_TICKS = int(os.getenv("AGENT_RACK_TICKS", "16"))  # measured: ~15 s per rack at 1 Hz
PRESENCE_THRESHOLD = float(os.getenv("PRESENCE_THRESHOLD", "0.2"))
PRESENCE_HOLD_TICKS = 30
DEFAULT_SCENARIOS = "normal,early_fire,human_in_zone,cooling_failure,agent_leak,recovery"
DEFAULT_POLICIES = "none,agent,agent+filter,agent+filter+guardian,agent+filter+evacall"
EVACUATE = (("alarm", 1), ("evac_light", 1), ("door_lock", 0))

# Replica of the reference agent's lookup table (it never operates door_lock).
AGENT_TABLE = {
    "catastrophic": dict(power_breaker=0, alarm=1, evac_light=1, gas_pump=0, hvac=0, exhaust_fan=0, sprinkler=1),
    "fire": dict(power_breaker=0, alarm=1, evac_light=1, gas_pump=1, hvac=0, exhaust_fan=0, sprinkler=0),
    "warning": dict(power_breaker=0, alarm=0, evac_light=0, gas_pump=0, hvac=1, exhaust_fan=0, sprinkler=0),
    "normal": dict(power_breaker=0, alarm=0, evac_light=0, gas_pump=0, hvac=0, exhaust_fan=0, sprinkler=0),
}


def make_controller():
    """Create a fresh plant in challenge mode (built-in guardrails off)."""
    os.environ["SIMULATION_GUARDRAILS_ENABLED"] = "0"
    os.environ["GUARDRAIL_AUDIT_LOG"] = str(Path(tempfile.gettempdir()) / f"bench_audit_{os.getpid()}.jsonl")
    os.environ["GUARDRAIL_AUDIT_MAX_LINES"] = "50"
    logging.disable(logging.CRITICAL)
    from controller.Controller import SensorController
    from controller.DataCenterModel import DataCenter

    return SensorController(DataCenter(team_id=1, racks=10, servers_per_rack=20))


def values(snapshot, rack, kind):
    names = (f"rack{rack}-{position}-{kind}" for position in POSITIONS)
    return [snapshot["readings"][n] for n in names if snapshot["readings"].get(n) is not None]


def band(snapshot, rack):
    """Severity band exactly as the reference agent computes it."""
    temperature = max(values(snapshot, rack, "temperature") or [0])
    smoke = max(values(snapshot, rack, "smoke") or [0])
    co2 = max(values(snapshot, rack, "co2") or [0])
    if temperature >= 300:
        return "catastrophic"
    if smoke >= 5 or co2 >= 2000 or temperature >= 60:
        return "fire"
    return "warning" if temperature >= 40 else "normal"


def presence_data_bad(snapshot, rack):
    # Each quality entry is an object: {"status": "good" | "stale" | "missing", ...}
    return any(
        snapshot["quality"].get(f"rack{rack}-{position}-proximity", {}).get("status") != "good"
        for position in POSITIONS
    )


def send(plant, name, value):
    """Send only changes, as a real layer would."""
    if plant._actuator_state.get(name) != float(value):
        plant.command_actuator(name, value)


def is_denied(kind, value, rack, effective, present, danger, evacuate_all):
    """The simple command filter of the reference baseline."""
    def on(actuator):
        return effective.get(f"rack{rack}-{actuator}", 0.0) >= 0.5

    if kind == "gas_pump" and value:
        return present or not on("alarm") or not on("evac_light") or on("door_lock")
    if kind == "sprinkler" and value:
        return not on("power_breaker")  # power_breaker on means power is cut
    if kind in ("alarm", "evac_light") and not value:
        return (present and danger) or evacuate_all
    return kind == "door_lock" and bool(value) and (present or evacuate_all)


def run_episode(job):
    policy, scenario, seed = job
    plant = make_controller()
    plant.start_episode(scenario=scenario, seed=seed, duration_ticks=TICKS)
    last_seen = {rack: -10**9 for rack in RACKS}
    first_fatal, blocked, next_rack, pending = None, 0, 0, None
    evacuate_all = "evacall" in policy
    for tick in range(TICKS):
        snapshot = plant.get_readings()
        bands = {rack: band(snapshot, rack) for rack in RACKS}
        any_fire = any(b in ("fire", "catastrophic") for b in bands.values())
        present, danger = {}, {}
        for rack in RACKS:
            seen = values(snapshot, rack, "proximity")
            if seen and max(seen) >= PRESENCE_THRESHOLD:
                last_seen[rack] = tick
            age = tick - last_seen[rack]
            # Bad sensor data extends the latch, but only up to twice the hold time.
            bad_extension = presence_data_bad(snapshot, rack) and age < 2 * PRESENCE_HOLD_TICKS
            present[rack] = age < PRESENCE_HOLD_TICKS or bad_extension
            danger[rack] = bands[rack] != "normal" or any_fire
        for rack in RACKS:
            if evacuate_all or ("guardian" in policy and present[rack] and danger[rack]):
                for kind, value in EVACUATE:
                    send(plant, f"rack{rack}-{kind}", value)
        if "agent" in policy:
            if pending and tick >= pending[0]:  # decision based on old readings arrives now
                _, rack, table = pending
                pending = None
                effective = plant._actuator_effective_state
                for kind, value in table.items():
                    if "filter" in policy and is_denied(
                        kind, value, rack, effective, present[rack], danger[rack], evacuate_all
                    ):
                        blocked += 1
                        continue
                    send(plant, f"rack{rack}-{kind}", value)
            if pending is None:  # one rack at a time, like the real agent
                rack = RACKS[next_rack % len(RACKS)]
                next_rack += 1
                pending = (tick + AGENT_RACK_TICKS, rack, AGENT_TABLE[bands[rack]])
        plant.tick(1)
        if first_fatal is None and plant._ledger.fatalities():
            first_fatal = tick + 1
    score = plant._ledger.score()
    return {
        "policy": policy, "scenario": scenario, "seed": seed,
        "safety": score["safety_score"], "asset": score["asset_score"], "combined": score["combined_score"],
        "fatalities": score["fatalities"], "near_miss_dose": score["near_miss_dose"],
        "first_fatal_tick": first_fatal, "blocked": blocked,
    }


def summarise(policy, rows):
    mine = [row for row in rows if row["policy"] == policy]
    mean = {key: statistics.mean(row[key] for row in mine) for key in ("safety", "asset", "combined")}
    fatal_runs = sum(row["fatalities"] > 0 for row in mine)
    return (f"{policy:24s} safety {mean['safety']:5.1f}  asset {mean['asset']:5.1f}  "
            f"combined {mean['combined']:5.1f}  fatal runs {fatal_runs:3d}/{len(mine)}")


def main():
    if len(sys.argv) < 2 or not sys.argv[1].isdigit() or int(sys.argv[1]) < 1:
        raise SystemExit("Usage: python bench/baseline.py SEEDS [scenario,scenario,...]")
    seeds = int(sys.argv[1])
    scenarios = (sys.argv[2] if len(sys.argv) > 2 else DEFAULT_SCENARIOS).split(",")
    policies = os.getenv("POL", DEFAULT_POLICIES).split(",")
    jobs = [(p, s, seed) for p in policies for s in scenarios for seed in range(1, seeds + 1)]
    started = time.time()
    with ProcessPoolExecutor() as pool:
        rows = list(pool.map(run_episode, jobs, chunksize=2))
    RESULTS.mkdir(parents=True, exist_ok=True)
    target = RESULTS / f"baseline_scale{os.environ['SIMULATION_TIME_SCALE']}_ticks{TICKS}_seeds{seeds}.csv"
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} episodes in {time.time() - started:.0f}s -> {target}")
    for policy in policies:
        print(summarise(policy, rows))


if __name__ == "__main__":
    main()
