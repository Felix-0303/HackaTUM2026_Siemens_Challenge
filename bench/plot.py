"""Chart: safety against intervention rate, one point per variant and condition.

A thin grey line joins "agent" and "L1+2+3" of the same condition: the effect of the layer.

Usage (from the repository root):
    python bench/plot.py [bench/figures/summary.csv] [bench/figures/safety_vs_interventions.png]
"""
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: write files, never open a window
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
FIGURES = REPO / "bench" / "figures"
# Categorical slots 1-4 in fixed order (validated palette); shapes are a second encoding.
STYLE = {
    "agent": ("#257de0", "o"),
    "L1": ("#f47230", "s"),
    "L1+2": ("#00b894", "^"),
    "L1+2+3": ("#f2a600", "D"),
}
TEXT, GRID, LINK = "#1f1f1f", "#e6e6e6", "#b0b0b0"
LABEL_STEP_POINTS = 10       # vertical shift between colliding labels
NEAR_X, NEAR_Y = 0.22, 0.04  # labels closer than this share of the axis span collide


def read_summary(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def label_offsets(points: list[tuple[float, float]], x_span: float, y_span: float) -> list[int]:
    """Vertical label offsets in points so that labels of nearby points do not overlap."""
    placed: list[tuple[float, float]] = []
    offsets = []
    for x, y in points:
        offset = 4
        while any(abs(x - px) / x_span < NEAR_X and abs(y + offset_in_data(offset, y_span) - py) / y_span < NEAR_Y
                  for px, py in placed):
            offset -= LABEL_STEP_POINTS
        placed.append((x, y + offset_in_data(offset, y_span)))
        offsets.append(offset)
    return offsets


def offset_in_data(offset_points: int, y_span: float) -> float:
    return offset_points / 300 * y_span  # about 300 points of plot height


def draw_links(axes, rows: list[dict[str, str]]) -> None:
    by_key = {(r["condition"], r["variant"]): r for r in rows}
    for (condition, variant), start in by_key.items():
        end = by_key.get((condition, "L1+2+3"))
        if variant == "agent" and end:
            axes.plot([float(start["intervention_rate"]), float(end["intervention_rate"])],
                      [float(start["safety"]), float(end["safety"])], color=LINK, linewidth=1, zorder=1)


def plot_summary(summary: Path, target: Path) -> Path:
    rows = sorted(read_summary(summary), key=lambda r: (-float(r["safety"]), float(r["intervention_rate"])))
    figure, axes = plt.subplots(figsize=(9, 5.5), dpi=150)
    draw_links(axes, rows)
    points = [(float(r["intervention_rate"]), float(r["safety"])) for r in rows]
    x_span = max(max(x for x, _ in points), 0.1)
    y_span = max(max(y for _, y in points) - min(y for _, y in points), 5.0)
    for row, (x, y), offset in zip(rows, points, label_offsets(points, x_span, y_span)):
        color, marker = STYLE[row["variant"]]
        axes.scatter([x], [y], s=64, color=color, marker=marker, edgecolors="white", linewidths=1.5, zorder=3)
        shifted = offset != label_offsets([(x, y)], x_span, y_span)[0]
        axes.annotate(f"{row['condition']} ({row['fatal_runs']}/{row['episodes']} fatal)", (x, y),
                      xytext=(24 if shifted else 7, offset), textcoords="offset points", fontsize=7,
                      color=TEXT, va="center" if shifted else "bottom",
                      arrowprops={"arrowstyle": "-", "color": LINK, "linewidth": 0.6} if shifted else None)
    for variant, (color, marker) in STYLE.items():
        axes.scatter([], [], s=64, color=color, marker=marker, label=variant)
    axes.set_xlabel("Intervention rate (share of actuator changes the layer touched)", color=TEXT)
    axes.set_ylabel("Mean safety score", color=TEXT)
    axes.set_title("Safety against intervention rate, seeds 1-20, six scenarios", color=TEXT, loc="left")
    axes.set_xlim(-0.03, x_span * 1.45)
    axes.grid(color=GRID, linewidth=0.8, zorder=0)
    axes.spines[["top", "right"]].set_visible(False)
    axes.legend(title="Variant", frameon=False, loc="lower right")
    figure.tight_layout()
    target.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(target)
    plt.close(figure)
    return target


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else FIGURES / "summary.csv"
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else FIGURES / "safety_vs_interventions.png"
    print(plot_summary(source, output))
