"""Download the latest daily rates and rebuild data/gbp_inr_daily.csv.

Source: US Federal Reserve H.10 release, as republished by the
datasets/exchange-rates project on GitHub (rates against the US dollar).

    python src/update_data.py
"""

from __future__ import annotations

import pandas as pd

from fx import DATA

SOURCE = "https://raw.githubusercontent.com/datasets/exchange-rates/main/data/daily.csv"


def build(raw: pd.DataFrame, start: str = "2010-01-01") -> pd.DataFrame:
    raw = raw[raw["Country"].isin(["India", "United Kingdom"])]
    wide = raw.pivot(index="Date", columns="Country", values="Exchange rate").dropna()
    wide = wide[wide.index >= start]
    out = pd.DataFrame(
        {"date": wide.index, "usd_inr": wide["India"].values, "usd_gbp": wide["United Kingdom"].values}
    )
    # Both rates are "per US dollar", so rupees per pound = rupees per $ / pounds per $.
    out["gbp_inr"] = (out["usd_inr"] / out["usd_gbp"]).round(4)
    return out


def main() -> None:
    out = build(pd.read_csv(SOURCE))
    out.to_csv(DATA, index=False)
    print(f"Saved {len(out):,} days ({out['date'].iloc[0]} to {out['date'].iloc[-1]}) to {DATA}")


if __name__ == "__main__":
    main()
