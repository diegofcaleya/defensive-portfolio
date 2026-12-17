# A prize-winning portfolio, put to the test

In April 2026 I built a defensive portfolio for a contest in UAM's portfolio management course. The brief was a falling market. I looked for the assets that held up best on the worst days, and it won an award.

This repository asks the next question: **does the rule still work on data it has not seen?**

![Results](results.png)

| | Defensive | Equal weight |
|---|---|---|
| **Same data used to choose**: Sharpe | 0.49 | 0.36 |
| Max drawdown | -22.4% | -29.8% |
| **Unseen data**: Sharpe | 0.28 | 1.11 |
| Max drawdown | -15.6% | -10.1% |

On the data I used to choose the assets, it looks great. On unseen data, splitting the money equally across all 60 assets wins, even on drawdown. Much of the edge looks like hindsight.

## How it works

1. A day is "bad" when the market's 63-day average return is in its lowest 10%.
2. Pick the five assets with the best average return on bad days.
3. Give them equal weights and keep 10% in cash.
4. Walk-forward test: choose with three years of data, hold for the next six months, repeat.

## What this doesn't prove

- It is a simplified version of the contest portfolio, not the exact weights I submitted.
- The unseen period has no big crash, which is when a defensive portfolio should earn its keep.
- There are no transaction costs, and 60 assets over seven years is a small sample.

## Run it

```bash
pip install -r requirements.txt
python defensive_portfolio.py                 # synthetic data
python defensive_portfolio.py returns.xlsx    # your own daily returns
```

The contest data belongs to the course, so it is not included. The numbers above come from that data. I used an AI assistant to clean the code and to build the walk-forward test.
