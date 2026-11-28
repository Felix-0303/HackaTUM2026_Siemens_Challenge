"""All phase-3 measurements in one command: stages, presence threshold, length, time scale.

Usage (from the repository root, takes about 35 minutes):
    python bench/sweep.py
Writes bench/figures/summary.csv and bench/figures/safety_vs_interventions.png.
Development seeds 1-20 only.
"""
import csv
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from bench import run  # noqa: E402
from bench.metrics import aggregate  # noqa: E402
from bench.plot import FIGURES, plot_summary  # noqa: E402

SEEDS = "1-20"
BOTH = "agent,L1+2+3"
ALTERNATIVE_PRESENCE = "0.2"  # compared against the configured threshold (0.05)
LENGTH_AND_SCALE = {
    "450 ticks": [],
    "900 ticks": ["--ticks", "900"],
    "1800 ticks": ["--ticks", "1800"],
    "scale 1.0": ["--scale", "1.0"],
}


def conditions() -> dict[str, list[str]]:
    """Condition label -> arguments for bench/run.py."""
    result = {}
    for label, extra in LENGTH_AND_SCALE.items():
        variants = "agent,L1,L1+2,L1+2+3" if label == "450 ticks" else BOTH
        result[label] = ["--variants", variants, *extra]
        result[f"{label}, p{ALTERNATIVE_PRESENCE}"] = [
            "--variants", "L1+2+3", "--presence", ALTERNATIVE_PRESENCE, *extra]
    return result


def main() -> None:
    summary = []
    for condition, extra in conditions().items():
        rows = run.main(["--seeds", SEEDS, *extra])
        for variant in dict.fromkeys(row["variant"] for row in rows):
            mine = [row for row in rows if row["variant"] == variant]
            summary.append({"condition": condition, "variant": variant, **aggregate(mine)})
    FIGURES.mkdir(parents=True, exist_ok=True)
    target = FIGURES / "summary.csv"
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    print(target)
    print(plot_summary(target, FIGURES / "safety_vs_interventions.png"))


if __name__ == "__main__":
    main()
