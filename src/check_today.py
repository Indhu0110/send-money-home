"""Is today's rate good or bad compared with the last year?

    python src/check_today.py

Run src/update_data.py first to get the latest rates.
"""

from __future__ import annotations

import pandas as pd

from fx import load_rates


def rank_latest(rates, days: int = 365) -> tuple[float, float]:
    """Return the latest rate and the share of the last `days` days it beats."""
    recent = rates["gbp_inr"][rates.index > rates.index.max() - pd.Timedelta(days=days)]
    latest = recent.iloc[-1]
    return latest, (recent < latest).mean() * 100


def main() -> None:
    rates = load_rates()
    latest, beats = rank_latest(rates)
    print(f"Latest rate ({rates.index.max():%d %b %Y}): ₹{latest:.2f} per £1")
    print(f"That is better than {beats:.0f}% of days in the past year.")
    print(f"£500 would be about ₹{latest * 500:,.0f} before fees.")


if __name__ == "__main__":
    main()
