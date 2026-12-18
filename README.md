# When should I send money home?

A lot of international students in the UK send money between pounds and rupees, and everyone has a theory about the best time to do it: "send on a Monday", "wait until the end of the month", "wait for a good day". This project checks those theories against 17 years of real exchange rates.

**Short answer: the day you choose makes almost no difference. The transfer provider you choose matters more.**

![Extra rupees per month from each way of picking the day](charts/strategies.png)

## The question

If a student sends £500 home every month, does the day they pick change how many rupees arrive?

## Data

- Daily exchange rates from January 2010 to November 2026 (4,200+ trading days).
- Source: the US Federal Reserve's H.10 release, via the [datasets/exchange-rates](https://github.com/datasets/exchange-rates) project. It gives rupees per US dollar and pounds per US dollar. Dividing one by the other gives rupees per pound.
- The cleaned file is in [`data/gbp_inr_daily.csv`](data/gbp_inr_daily.csv).

## What I did

1. Built a daily rupees-per-pound series and plotted how it moved, marking the Brexit vote, the Covid crash and the 2022 mini-budget.
2. Compared each day's rate with its own month's average. This removes the long-term trend, so any weekday pattern would show up clearly.
3. Simulated sending £500 on the same rule every month for 203 months, and compared six rules: the 1st, the 15th, the end of the month, a simple "wait for a good day" rule, and the luckiest and unluckiest day of each month as the best and worst cases.

The full walkthrough, with code and charts, is in [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb).

## Findings

| Rule | Extra ₹ per month vs. sending on the 1st |
|---|---|
| Unluckiest day every month | −741 |
| 1st of the month | 0 |
| Wait for a good day | +51 |
| 15th of the month | +94 |
| End of the month | +152 |
| Luckiest day (needs hindsight) | +883 |

- **The weekday does not matter.** The gap between the best and worst weekday is under ₹30 on £500.
- **Later in the month was slightly better**, but only because the rupee has been slowly weakening against the pound. That is a trend, not a calendar effect, and it could reverse.
- **"Wait for a good day" barely helped.** Short-term moves are close to random.
- **A provider that charges 1% more costs about ₹475 a month**, which is more than any timing rule gained.

![Rupees for one pound, 2010 to 2026](charts/rate_over_time.png)

## Is today a good day?

`src/check_today.py` compares the latest rate with the past year. Get fresh rates first:

```
python src/update_data.py
python src/check_today.py
```

```
Latest rate (11 Dec 2026): ₹119.27 per £1
That is better than 0% of days in the past year.
£500 would be about ₹59,637 before fees.
```

## How to run it

```
pip install -r requirements.txt
jupyter notebook notebooks/analysis.ipynb
pytest
```

## Project layout

```
data/gbp_inr_daily.csv     daily rates used in the analysis
notebooks/analysis.ipynb   the analysis, step by step
src/fx.py                  loading the data, weekday comparison, the monthly simulation
src/charts.py              the charts
src/update_data.py         downloads fresh rates
src/check_today.py         compares the latest rate with the past year
tests/                     checks for the calculations
charts/                    saved charts
```

## Limits

- These are mid-market rates at noon in New York. Banks and apps use their own rates during the day and add a margin.
- Past trends may not continue.
- Fees and provider margins were not measured, only illustrated with a 1% example.
