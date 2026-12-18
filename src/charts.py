"""The charts used in the notebook and the README."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd

NAVY = "#1f3b57"
ORANGE = "#d0812f"
GREY = "#9a9a9a"
LIGHT = "#d9dee4"

def _font() -> str:
    """Arial if the computer has it (or its look-alike on Linux), otherwise the default."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in ("Arial", "Liberation Sans") if f in installed), "DejaVu Sans")


plt.rcParams.update(
    {
        "font.family": [_font(), "DejaVu Sans"],  # DejaVu fills in symbols like ₹
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": "#e6e6e6",
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "figure.dpi": 110,
        "savefig.bbox": "tight",
    }
)

EVENTS = {
    "2016-06-24": "Brexit vote",
    "2020-03-16": "Covid crash",
    "2022-09-26": "Mini-budget",
}


def rate_over_time(rates: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(rates.index, rates["gbp_inr"], color=NAVY, linewidth=1)
    for date, label in EVENTS.items():
        d = pd.Timestamp(date)
        y = rates["gbp_inr"].asof(d)
        ax.annotate(label, (d, y), xytext=(0, -45), textcoords="offset points", ha="center",
                    fontsize=8.5, color="#444", bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none"},
                    arrowprops={"arrowstyle": "-", "color": GREY})
    ax.set_title("Rupees for one pound, 2010 to 2026")
    ax.set_ylabel("₹ per £1")
    ax.margins(x=0.01)
    return fig


def best_vs_worst_day(backtest: pd.DataFrame):
    """How much a £500 transfer could swing inside each month."""
    swing = backtest["best"] - backtest["worst"]
    yearly = swing.groupby(swing.index.str[:4]).mean()
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.bar(yearly.index, yearly.values, color=LIGHT, edgecolor=NAVY, linewidth=0.6)
    ax.set_title("Gap between the luckiest and unluckiest day to send £500 in a month")
    ax.set_ylabel("₹ (yearly average)")
    ax.tick_params(axis="x", rotation=45)
    return fig


def strategy_comparison(backtest: pd.DataFrame, pounds_per_month: float = 500):
    """Average extra rupees per month compared with always sending on the 1st."""
    labels = {
        "worst": "Unluckiest day\n(every month)",
        "first": "1st of the\nmonth",
        "wait_for_good_day": "Wait for a\ngood day",
        "middle": "15th of the\nmonth",
        "last": "End of the\nmonth",
        "best": "Luckiest day\n(hindsight)",
    }
    extra = (backtest[list(labels)].sub(backtest["first"], axis=0)).mean()
    avg_rate = backtest["first"].mean() / pounds_per_month
    fee_1pct = 0.01 * pounds_per_month * avg_rate

    fig, ax = plt.subplots(figsize=(9, 4))
    colours = [GREY if k in ("best", "worst") else NAVY for k in labels]
    bars = ax.bar(list(labels.values()), extra.values, color=colours, width=0.6)
    ax.axhline(0, color="#333", linewidth=0.8)
    ax.axhline(-fee_1pct, color=ORANGE, linestyle="--", linewidth=1.2)
    ax.text(1.5, -fee_1pct - 25, f"Cost of a 1% higher transfer fee: about ₹{fee_1pct:,.0f}",
            ha="left", va="top", color=ORANGE, fontsize=9)
    for bar, value in zip(bars, extra.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + (15 if value >= 0 else -15), f"{'+' if value >= 0 else '−'}₹{abs(value):,.0f}",
                ha="center", va="bottom" if value >= 0 else "top", fontsize=9)
    ax.set_title("Sending £500 a month: extra rupees compared with sending on the 1st (2010 to 2026)")
    ax.set_ylabel("₹ per month, on average")
    ax.set_ylim(min(extra.min(), -fee_1pct) * 1.3, extra.max() * 1.25)
    return fig


def weekday_chart(effect: pd.DataFrame, pounds: float, avg_rate: float):
    rupees = effect["avg_gap_pct"] / 100 * pounds * avg_rate
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.bar(effect.index, rupees, color=NAVY, width=0.55)
    ax.axhline(0, color="#333", linewidth=0.8)
    ax.set_title(f"Does the weekday matter? Rupees vs. the month's average, on £{pounds:,.0f}")
    ax.set_ylabel("₹")
    ax.set_ylim(-60, 60)
    return fig
