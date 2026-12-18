import pandas as pd
import pytest

from check_today import rank_latest
from fx import backtest, full_months, pick_day, vs_monthly_average, wait_for_a_good_day
from update_data import build


def make_rates(values, start="2024-01-01"):
    idx = pd.bdate_range(start, periods=len(values))
    return pd.DataFrame({"gbp_inr": values}, index=idx)


def test_build_divides_the_two_dollar_rates():
    raw = pd.DataFrame(
        {
            "Date": ["2024-01-02", "2024-01-02", "2024-01-03"],
            "Country": ["India", "United Kingdom", "India"],  # 3 Jan has no UK rate
            "Exchange rate": [83.0, 0.8, 83.1],
        }
    )
    out = build(raw, start="2024-01-01")
    assert len(out) == 1
    assert out.loc[0, "gbp_inr"] == pytest.approx(103.75)


def test_pick_day_rules():
    month = make_rates([100, 103, 99, 101], start="2024-01-15")["gbp_inr"]
    assert pick_day(month, "first") == month.index[0]
    assert pick_day(month, "last") == month.index[-1]
    assert month[pick_day(month, "best")] == 103
    assert month[pick_day(month, "worst")] == 99
    with pytest.raises(ValueError):
        pick_day(month, "lucky")


def test_wait_for_a_good_day_falls_back_to_last_day():
    month = make_rates([100, 100, 100])["gbp_inr"]
    trailing = pd.Series(200.0, index=month.index)  # never beaten
    assert wait_for_a_good_day(month, trailing) == month.index[-1]
    trailing = pd.Series([200.0, 50.0, 50.0], index=month.index)
    assert wait_for_a_good_day(month, trailing) == month.index[1]


def test_full_months_drops_a_month_in_progress():
    rates = make_rates(range(30), start="2024-01-01")  # 1 Jan to 9 Feb
    out = full_months(rates)
    assert out.index.max() == pd.Timestamp("2024-01-31")


def test_vs_monthly_average_is_zero_on_average():
    rates = make_rates([100, 102, 98, 100])
    assert vs_monthly_average(rates).sum() == pytest.approx(0)


def test_backtest_best_beats_worst_every_month():
    rates = make_rates([100 + (i % 7) for i in range(60)])
    bt = backtest(rates, pounds_per_month=10)
    assert (bt["best"] >= bt["worst"]).all()
    assert bt.loc["2024-01", "first"] == 1000  # £10 at ₹100


def test_rank_latest():
    rates = make_rates([1, 2, 3, 4, 5])
    latest, beats = rank_latest(rates)
    assert latest == 5
    assert beats == 80
