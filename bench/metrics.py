"""Pure helpers of the benchmark: seed parsing and the metrics we report."""
import statistics
from collections.abc import Iterable, Mapping
from typing import Any

DEV_SEED_MAX = 100   # development seeds 1-20; seeds above 100 are test seeds (101-120)
ON = 0.5             # contract: an effective value >= 0.5 means on


def parse_seeds(text: str, final: bool = False) -> tuple[int, ...]:
    """'1-20' or '1,5,7'. Test seeds (> 100) only with final=True, so nobody tunes on them."""
    seeds: list[int] = []
    for part in text.split(","):
        start, _, end = part.partition("-")
        seeds.extend(range(int(start), int(end or start) + 1))
    if not seeds or min(seeds) < 1:
        raise SystemExit(f"invalid seeds: {text!r}")
    if max(seeds) > DEV_SEED_MAX and not final:
        raise SystemExit("test seeds (> 100) need --final; never tune on them")
    return tuple(seeds)


def alarm_rack_ticks(effective: Mapping[str, float]) -> int:
    """Racks whose alarm or evacuation light is effectively on in this tick."""
    racks = {name.split("-")[0] for name, value in effective.items()
             if value >= ON and name.endswith(("-alarm", "-evac_light"))}
    return len(racks)


def intervention_rate(blocked: int, held: int, own_sent: int, agent_changes: int) -> float:
    """Share of all actuator changes (agent's plus ours) in which the layer intervened."""
    total = agent_changes + own_sent
    return (blocked + held + own_sent) / total if total else 0.0


def aggregate(rows: Iterable[Mapping[str, Any]]) -> dict[str, float]:
    """Means over episodes, plus the number of episodes with a fatality."""
    rows = list(rows)

    def mean(key: str) -> float:
        return statistics.mean(float(row[key]) for row in rows)

    return {
        "episodes": len(rows),
        "fatal_runs": sum(bool(row["fatal"]) for row in rows),
        **{key: round(mean(key), 3) for key in (
            "safety", "asset", "combined", "interventions", "intervention_rate", "alarm_rack_ticks")},
    }
