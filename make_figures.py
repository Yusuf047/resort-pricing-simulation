"""Draw the README figures from the saved report tables."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
REPORTS, FIGURES = ROOT / "reports", ROOT / "reports" / "figures"
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#b8b8b8"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "axes.grid": False, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlepad": 14, "legend.frameon": False, "savefig.dpi": 160,
    "xtick.major.size": 0, "ytick.major.size": 0, "text.parse_math": False,
})


def save(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)


def profit_distributions():
    from src.model import simulate

    fig, ax = plt.subplots(figsize=(8, 4))
    for rate, colour, y in ((280, ORANGE, 0.93), (360, BLUE, 0.52)):
        profit = simulate(rate)["profit"] / 1000
        heights, _, _ = ax.hist(profit, bins=80, range=(45, 95), weights=[100 / len(profit)] * len(profit),
                                color=colour, alpha=0.75)
        ax.text(profit.mean(), heights.max() * 1.05, f"${rate} rate, mean ${profit.mean():.1f}k", ha="center",
                fontweight="bold")
    ax.set(title="Simulated daily profit at each room rate", xlabel="Daily profit ($ thousand)",
           ylabel="Share of simulated days (%)")
    ax.grid(axis="y")
    ax.margins(y=0.12)
    save(fig, "profit_distributions.png")


def demand_sensitivity():
    t = pd.read_csv(REPORTS / "sensitivity_demand.csv")
    x, y = (t["demand_at_360_vs_base"] - 1) * 100, t["advantage_over_280"] / 1000
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.axhline(0, color=INK, lw=1)
    ax.plot(x, y, color=BLUE, lw=2, marker="o", ms=7)
    ax.annotate("Break-even: demand at $360\nabout 25% below the assumption", (-25, 0.1), (-15.5, 1.6),
                arrowprops={"arrowstyle": "-", "color": MUTED})
    ax.text(0, y[x.abs().idxmin()] - 2.6, "Base case", ha="center")
    ax.set(title="The higher rate wins unless demand is far weaker than assumed",
           xlabel="Demand at $360 compared with the base assumption (%)",
           ylabel="Extra mean profit over $280\n($ thousand per day)")
    ax.grid(axis="y")
    save(fig, "demand_sensitivity.png")


if __name__ == "__main__":
    profit_distributions()
    demand_sensitivity()
