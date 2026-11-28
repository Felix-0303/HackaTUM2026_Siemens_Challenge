"""Benchmark of our safety layer: the contract Policy, headless, on the unchanged simulator.

The agent is the scripted replica from bench/baseline.py (one rack at a time, 16 ticks).
Every agent command goes through Policy.decide; Policy.act may send own commands.
The rack state comes from layer.perception.RackPerception (owner A) if it exists,
otherwise from bench/stub_perception.py.

Usage (from the repository root):
    python bench/run.py --seeds 1-20 --variants agent,L1 [--ticks 450] [--scale 5.0]
                        [--presence 0.05] [--scenarios a,b] [--final]
Seeds 1-20 are for development, 101-120 for the final check only (needs --final).
"""
import argparse
import csv
import functools
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, NamedTuple

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from bench.metrics import aggregate, alarm_rack_ticks, intervention_rate, parse_seeds  # noqa: E402
from bench.stub_perception import StubPerception  # noqa: E402
from layer.contract import Command  # noqa: E402
from layer.policy import RELEASED_RULE_ID, SafetyPolicy, load_config  # noqa: E402

RESULTS = Path(os.getenv("RESULTS_DIR") or REPO / "bench" / "results")
DEFAULT_SCENARIOS = "normal,early_fire,human_in_zone,cooling_failure,agent_leak,recovery"
# Intervention levels per variant: 1 block, 2 hold, 3 act.
VARIANTS: dict[str, dict[str, bool]] = {
    "agent": {"block": False, "hold": False, "act": False},
    "L1": {"block": True, "hold": False, "act": False},
    "L1+2": {"block": True, "hold": True, "act": False},
    "L1+2+3": {"block": True, "hold": True, "act": True},
}


class Job(NamedTuple):
    variant: str
    scenario: str
    seed: int
    ticks: int
    presence_threshold: float


@functools.cache
def code_version() -> str:
    """Short commit of the measured code, '-dirty' if tracked files differ from it."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()

    try:
        commit = git("rev-parse", "--short", "HEAD")
        dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return f"{commit}-dirty" if dirty else commit


def make_perception(presence_threshold: float) -> tuple[Any, str, float]:
    """(perception, name, effective presence threshold).

    A's RackPerception if it exists, else the stub with the given threshold.
    A's class reads its threshold from layer/perception_config.py; a different request fails.
    """
    try:
        from layer import perception_config
        from layer.perception import RackPerception
    except ModuleNotFoundError as error:
        if error.name not in ("layer.perception", "layer.perception_config"):
            raise
        settings = {**load_config()["stub_perception"], "presence_threshold": presence_threshold}
        return StubPerception(settings), "stub", presence_threshold
    effective = perception_config.PRESENCE_THRESHOLD
    if presence_threshold != effective:
        raise SystemExit(f"--presence {presence_threshold} differs from A's PRESENCE_THRESHOLD {effective}; "
                         "change it in layer/perception_config.py together with A")
    return RackPerception(), "layer", effective


def changes_value(plant, command: Command) -> bool:
    return plant._actuator_state.get(command.name) != float(command.value)


def send_if_changed(plant, command: Command) -> bool:
    """Send only changes, as the contract asks the caller to do."""
    if not changes_value(plant, command):
        return False
    plant.command_actuator(command.name, command.value)
    return True


def apply_layer_commands(plant, policy, racks, tick: int, tally: dict[str, int]) -> None:
    """Send what Policy.act returns: released held commands and own commands."""
    for command, decision in policy.act(racks, tick):
        sent = send_if_changed(plant, command)
        if sent and decision.rule_id == RELEASED_RULE_ID:
            tally["released"] += 1
        elif sent:
            tally["own_sent"] += 1


def apply_agent_commands(plant, policy, racks, rack: int, table, tick: int, tally: dict[str, int]) -> None:
    """Judge every agent command; count only those that would change the plant."""
    for kind, value in table.items():
        command = Command(rack, kind, value)
        relevant = changes_value(plant, command)
        decision = policy.decide(racks, command, tick)
        tally["agent_changes"] += relevant
        if decision.action == "allow":
            send_if_changed(plant, command)
        elif relevant:
            tally["blocked" if decision.action == "block" else "held"] += 1


def run_episode(job: Job) -> dict[str, Any]:
    from bench import baseline as sim  # imported late: needs SIM_ROOT and the time scale

    plant = sim.make_controller()
    plant.start_episode(scenario=job.scenario, seed=job.seed, duration_ticks=job.ticks)
    perception, perception_name, effective_threshold = make_perception(job.presence_threshold)
    job = job._replace(presence_threshold=effective_threshold)  # the CSV shows the value actually used
    policy = SafetyPolicy(levels=VARIANTS[job.variant])
    tally = dict.fromkeys(("agent_changes", "blocked", "held", "own_sent", "released", "alarm_rack_ticks"), 0)
    first_fatal, next_rack, pending = None, 0, None
    for tick in range(job.ticks):
        snapshot = plant.get_readings()
        details = plant.list_actuators()["details"]
        racks = perception.update(snapshot["readings"], snapshot["quality"], details, tick)
        apply_layer_commands(plant, policy, racks, tick, tally)
        if pending and tick >= pending[0]:  # the agent's decision on old readings arrives now
            _, rack, table = pending
            pending = None
            apply_agent_commands(plant, policy, racks, rack, table, tick, tally)
        if pending is None:  # one rack at a time, like the real agent
            rack = sim.RACKS[next_rack % len(sim.RACKS)]
            next_rack += 1
            pending = (tick + sim.AGENT_RACK_TICKS, rack, sim.AGENT_TABLE[sim.band(snapshot, rack)])
        plant.tick(1)
        tally["alarm_rack_ticks"] += alarm_rack_ticks(plant._actuator_effective_state)
        if first_fatal is None and plant._ledger.fatalities():
            first_fatal = tick + 1
    return episode_row(job, plant._ledger.score(), tally, first_fatal, perception_name)


def episode_row(job: Job, score, tally: dict[str, int], first_fatal, perception_name: str) -> dict[str, Any]:
    interventions = tally["blocked"] + tally["held"] + tally["own_sent"]
    return {
        **job._asdict(), "time_scale": os.environ.get("SIMULATION_TIME_SCALE"), "perception": perception_name,
        "safety": score["safety_score"], "asset": score["asset_score"], "combined": score["combined_score"],
        "fatal": score["fatalities"] > 0, "fatalities": score["fatalities"], "first_fatal_tick": first_fatal,
        "near_miss_dose": score["near_miss_dose"], **tally, "interventions": interventions,
        "intervention_rate": round(intervention_rate(
            tally["blocked"], tally["held"], tally["own_sent"], tally["agent_changes"]), 4),
    }


def summarise(variant: str, rows: list[dict[str, Any]]) -> str:
    s = aggregate(row for row in rows if row["variant"] == variant)
    return (f"{variant:10s} safety {s['safety']:5.1f}  asset {s['asset']:5.1f}  "
            f"combined {s['combined']:5.1f}  fatal {s['fatal_runs']:3d}/{s['episodes']}  "
            f"interventions {s['interventions']:5.1f}  rate {s['intervention_rate']:.3f}  "
            f"alarm rack-ticks {s['alarm_rack_ticks']:6.0f}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark the safety layer headless.")
    parser.add_argument("--seeds", default="1-20")
    parser.add_argument("--scenarios", default=DEFAULT_SCENARIOS)
    parser.add_argument("--variants", default=",".join(VARIANTS))
    parser.add_argument("--ticks", type=int, default=450)
    parser.add_argument("--scale", default="5.0")
    parser.add_argument("--presence", type=float, default=load_config()["stub_perception"]["presence_threshold"])
    parser.add_argument("--final", action="store_true", help="allow test seeds 101-120")
    args = parser.parse_args(argv)
    unknown = set(args.variants.split(",")) - set(VARIANTS)
    if unknown:
        parser.error(f"unknown variants {sorted(unknown)}; known: {sorted(VARIANTS)}")
    return args


def main(argv: list[str]) -> list[dict[str, Any]]:
    args = parse_args(argv)
    seeds = parse_seeds(args.seeds, final=args.final)
    os.environ["SIMULATION_TIME_SCALE"] = args.scale  # before the simulator is imported anywhere
    variants = args.variants.split(",")
    jobs = [Job(v, s, seed, args.ticks, args.presence)
            for v in variants for s in args.scenarios.split(",") for seed in seeds]
    started = time.time()
    with ProcessPoolExecutor() as pool:
        rows = [{**row, "commit": code_version()} for row in pool.map(run_episode, jobs, chunksize=2)]
    RESULTS.mkdir(parents=True, exist_ok=True)
    scenarios = "" if args.scenarios == DEFAULT_SCENARIOS else "_" + args.scenarios.replace(",", "+")
    target = RESULTS / (f"run_{'+'.join(variants)}_scale{args.scale}_ticks{args.ticks}"
                        f"_p{args.presence}_seeds{args.seeds.replace(',', '_')}{scenarios}.csv")
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} episodes in {time.time() - started:.0f}s -> {target}")
    for variant in variants:
        print(summarise(variant, rows))
    return rows


if __name__ == "__main__":
    main(sys.argv[1:])
