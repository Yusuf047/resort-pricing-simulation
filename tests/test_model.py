import numpy as np
import pytest

from src.model import Assumptions, daily_outcome, scale_demand, simulate, summarise

A = Assumptions()


def test_hand_worked_day_below_capacity():
    # 240 booked - 18 cancel = 222 guests, 24 walk-ins, 246 rooms used
    d = daily_outcome(360, [240], [24], [18], [1321], A).iloc[0]
    assert d["occupied"] == 246 and d["turned_away"] == 0
    assert d["revenue"] == pytest.approx(222 * 360 + 24 * 360 * 1.15 + 18 * 50)
    assert d["profit"] == pytest.approx(78_365)


def test_hand_worked_day_over_capacity():
    # 294 confirmed - 12 cancel = 282 guests for 280 rooms, plus 26 walk-ins
    d = daily_outcome(280, [310], [26], [12], [1278], A).iloc[0]
    assert d["occupied"] == 280 and d["turned_away"] == 28 and d["turned_away_booked"] == 2
    assert d["compensation"] == 28 * 400


def test_no_demand_means_only_fixed_costs():
    d = daily_outcome(280, [0], [0], [0], [1800], A).iloc[0]
    assert d["revenue"] == 0 and d["profit"] == -1800


def test_physical_limits_hold():
    for rate in (280, 360):
        d = simulate(rate, 5000)
        assert (d["occupied"] <= A.rooms).all()
        assert (d["confirmed"] <= 294).all()
        assert (d["turned_away"] >= 0).all()


def test_same_seed_same_answer():
    assert np.array_equal(simulate(280, 1000)["profit"], simulate(280, 1000)["profit"])


def test_higher_rate_wins_under_base_assumptions_and_lower_demand_erodes_it():
    low, high = (summarise(simulate(r, 20_000))["mean_profit"] for r in (280, 360))
    weaker = summarise(simulate(360, 20_000, a=scale_demand(A, 360, 0.8)))["mean_profit"]
    assert high > low and weaker < high
