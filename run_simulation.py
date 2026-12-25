"""Compare the two room rates and test how fragile the answer is.

    python run_simulation.py
"""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from src.model import Assumptions, break_even_demand, scale_demand, simulate, summarise

ROOT = Path(__file__).parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=100_000)
    ap.add_argument("--out", default=str(ROOT / "reports"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    base = Assumptions()

    runs = {r: simulate(r, args.trials) for r in (280, 360)}
    table = pd.DataFrame({f"${r}": summarise(d) for r, d in runs.items()})
    table.round(4).to_csv(out / "rate_comparison.csv", index_label="metric")
    gap = runs[360]["profit"] - runs[280]["profit"]
    se = gap.std() / np.sqrt(len(gap))

    sweep = []
    for f in np.arange(0.70, 1.051, 0.05):
        m = summarise(simulate(360, args.trials, a=scale_demand(base, 360, f)))
        sweep.append({"demand_at_360_vs_base": round(float(f), 2), "mean_profit_360": m["mean_profit"],
                      "advantage_over_280": m["mean_profit"] - table.loc["mean_profit", "$280"]})
    pd.DataFrame(sweep).round({"mean_profit_360": 0, "advantage_over_280": 0}).to_csv(out / "sensitivity_demand.csv", index=False)

    policy = [{"rate": r, "overbooking": o, **summarise(simulate(r, args.trials, a=replace(base, overbooking=o)))}
              for r in (280, 360) for o in (0.0, 0.05, 0.10, 0.15)]
    pd.DataFrame(policy).round(4).to_csv(out / "sensitivity_overbooking.csv", index=False)

    alt = {r: summarise(simulate(r, args.trials, compensate_walk_ins=False))["mean_profit"] for r in (280, 360)}
    be = break_even_demand()
    summary = {
        "trials_per_rate": args.trials, "seed": 42,
        "mean_profit": {k: round(v) for k, v in table.loc["mean_profit"].items()},
        "mean_advantage_of_360": round(float(gap.mean())),
        "advantage_95pct_ci": [round(float(gap.mean() - 1.96 * se)), round(float(gap.mean() + 1.96 * se))],
        "break_even_demand_multiplier_at_360": round(be, 3),
        "mean_profit_if_only_booked_guests_are_compensated": {f"${k}": round(v) for k, v in alt.items()},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(table.round(3).to_string())
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
