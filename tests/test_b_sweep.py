import csv

import pytest

from bench.metrics import aggregate


def row(safety, fatal, rate, alarm=10, interventions=2):
    return {"safety": safety, "asset": 90.0, "combined": 0.8 * safety + 18.0, "fatal": fatal,
            "intervention_rate": rate, "interventions": interventions, "alarm_rack_ticks": alarm}


def test_aggregate_means_and_counts_fatal_runs():
    summary = aggregate([row(100.0, False, 0.2), row(0.0, True, 0.4)])

    assert summary["episodes"] == 2
    assert summary["fatal_runs"] == 1
    assert summary["safety"] == pytest.approx(50.0)
    assert summary["intervention_rate"] == pytest.approx(0.3)


def test_plot_writes_a_png_from_a_summary(tmp_path):
    pytest.importorskip("matplotlib")
    from bench.plot import plot_summary

    summary = tmp_path / "summary.csv"
    fields = ["condition", "variant", "safety", "intervention_rate", "fatal_runs", "episodes"]
    with summary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerow({"condition": "default", "variant": "agent", "safety": 91.9,
                         "intervention_rate": 0.0, "fatal_runs": 8, "episodes": 120})
        writer.writerow({"condition": "default", "variant": "L1+2+3", "safety": 99.9,
                         "intervention_rate": 0.57, "fatal_runs": 0, "episodes": 120})

    target = plot_summary(summary, tmp_path / "chart.png")

    assert target.stat().st_size > 1000
