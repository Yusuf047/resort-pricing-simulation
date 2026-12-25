"""One-day stochastic profit model for a 280-room resort.

All inputs are scenario assumptions, not records from a real business.
Money is in dollars per day.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd

# Online reservation requests per day and their probabilities, by base room rate.
DEMAND = {
    280: ([240, 280, 310, 340, 360], [0.05, 0.15, 0.60, 0.15, 0.05]),
    360: ([180, 220, 240, 260, 280], [0.05, 0.20, 0.50, 0.20, 0.05]),
}


@dataclass(frozen=True)
class Assumptions:
    rooms: int = 280
    overbooking: float = 0.05
    housekeeping: float = 45.0
    walk_in_premium: float = 0.15
    compensation: float = 400.0
    cancellation_fee: float = 50.0
    walk_in_mean: float = 25.0
    walk_in_sd: float = 5.0
    cancel_probability: float = 0.08
    misc_mean: float = 1800.0
    misc_sd: float = 300.0
    demand: dict = field(default_factory=lambda: DEMAND)


def daily_outcome(rate, reservations, walk_ins, cancellations, misc, a: Assumptions) -> pd.DataFrame:
    """Deterministic core: turn one or many days of drawn inputs into profit."""
    reservations, walk_ins, cancellations, misc = map(np.asarray, (reservations, walk_ins, cancellations, misc))
    cap = round(a.rooms * (1 + a.overbooking))
    confirmed = np.minimum(reservations, cap)
    arrivals = np.maximum(0, confirmed - cancellations)
    guests_served = np.minimum(arrivals, a.rooms)
    walk_ins_served = np.minimum(walk_ins, a.rooms - guests_served)
    occupied = guests_served + walk_ins_served
    turned_away = np.maximum(0, arrivals + walk_ins - a.rooms)
    revenue = (guests_served * rate + walk_ins_served * rate * (1 + a.walk_in_premium)
               + cancellations * a.cancellation_fee)
    compensation = turned_away * a.compensation
    cost = occupied * a.housekeeping + misc + compensation
    return pd.DataFrame({
        "confirmed": confirmed, "occupied": occupied, "turned_away": turned_away,
        "turned_away_booked": np.maximum(0, arrivals - a.rooms),
        "revenue": revenue, "compensation": compensation, "cost": cost,
        "profit": revenue - cost, "sold_out": occupied == a.rooms,
    })


def simulate(rate: int, trials: int = 100_000, seed: int = 42, a: Assumptions = Assumptions(),
             compensate_walk_ins: bool = True) -> pd.DataFrame:
    """Draw `trials` independent days. The same seed gives both rates matched random numbers."""
    rng = np.random.default_rng(seed)
    u = rng.random(trials)
    walk_ins = np.maximum(0, np.rint(rng.normal(a.walk_in_mean, a.walk_in_sd, trials))).astype(int)
    misc = np.maximum(0, rng.normal(a.misc_mean, a.misc_sd, trials))
    levels, probs = a.demand[rate]
    if not np.isclose(sum(probs), 1):
        raise ValueError("Demand probabilities must sum to 1")
    idx = np.minimum(np.searchsorted(np.cumsum(probs), u, side="right"), len(levels) - 1)
    reservations = np.asarray(levels)[idx]
    confirmed = np.minimum(reservations, round(a.rooms * (1 + a.overbooking)))
    cancellations = rng.binomial(confirmed, a.cancel_probability)
    out = daily_outcome(rate, reservations, walk_ins, cancellations, misc, a)
    if not compensate_walk_ins:
        relief = (out["turned_away"] - out["turned_away_booked"]) * a.compensation
        out["compensation"] -= relief
        out["cost"] -= relief
        out["profit"] += relief
    return out


def summarise(days: pd.DataFrame) -> dict:
    p = days["profit"]
    return {
        "mean_profit": p.mean(), "sd_profit": p.std(), "p5_profit": p.quantile(0.05),
        "p95_profit": p.quantile(0.95), "prob_loss": (p <= 0).mean(),
        "prob_below_55k": (p < 55_000).mean(), "prob_sold_out": days["sold_out"].mean(),
        "prob_turn_away": (days["turned_away"] > 0).mean(),
        "mean_compensation": days["compensation"].mean(), "mean_occupied": days["occupied"].mean(),
    }


def scale_demand(a: Assumptions, rate: int, factor: float) -> Assumptions:
    """Shift one rate's demand curve up or down by a percentage."""
    levels, probs = a.demand[rate]
    return replace(a, demand={**a.demand, rate: ([round(v * factor) for v in levels], probs)})


def break_even_demand(low=280, high=360, trials=40_000, seed=42, a: Assumptions = Assumptions()) -> float:
    """Demand multiplier on the high rate at which its mean profit equals the low rate's."""
    target = simulate(low, trials, seed, a)["profit"].mean()
    lo, hi = 0.3, 1.0
    for _ in range(25):
        mid = (lo + hi) / 2
        if simulate(high, trials, seed, scale_demand(a, high, mid))["profit"].mean() < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2
