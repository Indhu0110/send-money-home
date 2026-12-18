"""Helpers for the pound-to-rupee analysis.

Everything here works on a DataFrame with one row per trading day and a
`gbp_inr` column (rupees you get for one pound).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data" / "gbp_inr_daily.csv"


def load_rates(path: Path = DATA) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    return df.set_index("date").sort_index()


def full_months(rates: pd.DataFrame) -> pd.DataFrame:
    """Drop the last month if it is still in progress, so every month is complete."""
    last = rates.index.max()
    if (last + pd.offsets.BDay(1)).month == last.month:
        rates = rates[rates.index < last.to_period("M").start_time]
    return rates


def vs_monthly_average(rates: pd.DataFrame) -> pd.Series:
    """How far each day's rate is from that month's average, in percent.

    Comparing each day to its own month removes the long-term trend, so what
    is left shows whether some days are better than others.
    """
    month_avg = rates["gbp_inr"].groupby(rates.index.to_period("M")).transform("mean")
    return (rates["gbp_inr"] / month_avg - 1) * 100


def weekday_effect(rates: pd.DataFrame) -> pd.DataFrame:
    """Average and spread of the daily gap to the month's average, by weekday."""
    gap = vs_monthly_average(rates)
    out = gap.groupby(rates.index.day_name()).agg(["mean", "std", "count"])
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    return out.reindex([d for d in order if d in out.index]).rename(
        columns={"mean": "avg_gap_pct", "std": "spread_pct", "count": "days"}
    )


def pick_day(month: pd.Series, rule: str) -> pd.Timestamp:
    """Choose which trading day in one month the money is sent on.

    rule:
        "first"   first trading day of the month
        "middle"  first trading day on or after the 15th
        "last"    last trading day of the month
        "best"    the day with the highest rate (only possible with hindsight)
        "worst"   the day with the lowest rate (bad luck every month)
    """
    if rule == "first":
        return month.index[0]
    if rule == "middle":
        return month.index[month.index.day >= 15][0]
    if rule == "last":
        return month.index[-1]
    if rule == "best":
        return month.idxmax()
    if rule == "worst":
        return month.idxmin()
    raise ValueError(f"unknown rule: {rule}")


def wait_for_a_good_day(month: pd.Series, trailing_avg: pd.Series) -> pd.Timestamp:
    """A rule a real person could follow, with no hindsight.

    From the 1st, send on the first day the rate beats its own 20-day average.
    If that never happens, send on the last trading day.
    """
    above = month[month > trailing_avg.reindex(month.index)]
    return above.index[0] if len(above) else month.index[-1]


def backtest(rates: pd.DataFrame, pounds_per_month: float = 500) -> pd.DataFrame:
    """Rupees received each month under each sending rule."""
    rates = full_months(rates)
    rate = rates["gbp_inr"]
    # Trailing 20-day average, using only days before today.
    trailing = rate.rolling(20).mean().shift(1)

    rows = []
    for period, month in rate.groupby(rate.index.to_period("M")):
        row = {"month": str(period)}
        for rule in ["first", "middle", "last", "best", "worst"]:
            row[rule] = month[pick_day(month, rule)] * pounds_per_month
        row["wait_for_good_day"] = month[wait_for_a_good_day(month, trailing)] * pounds_per_month
        rows.append(row)
    return pd.DataFrame(rows).set_index("month")
