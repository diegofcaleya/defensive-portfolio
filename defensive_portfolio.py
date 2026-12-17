"""Does a defensive portfolio still defend on data it has not seen?

Usage:
    python defensive_portfolio.py                 # synthetic data, runs anywhere
    python defensive_portfolio.py returns.xlsx    # your own daily returns, one column per asset
"""
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DAYS = 252
CASH_RATE = 0.02   # yearly return on the cash part
CASH = 0.10        # share kept in cash
N_ASSETS = 5
TRAIN, TEST = 756, 126   # learn on three years, hold for six months


def pick_defensive(train: pd.DataFrame, n: int = N_ASSETS) -> list[str]:
    """Assets with the best average return on the worst 10% of days.

    A day is bad when the 63-day average return of the whole market is in its
    lowest decile. Only assets with a positive average return can be picked.
    """
    market = train.mean(axis=1).rolling(63).mean()
    bad_days = market <= market.quantile(0.10)
    score = train[bad_days].mean()[train.mean() > 0]
    return list(score.nlargest(n).index)


def portfolio(returns: pd.DataFrame) -> pd.Series:
    """Equal weight in every column, plus the cash part."""
    return returns.mean(axis=1) * (1 - CASH) + CASH * CASH_RATE / DAYS


def metrics(r: pd.Series) -> dict:
    wealth = (1 + r).cumprod()
    vol = r.std() * np.sqrt(DAYS)
    return {
        "return %": 100 * (wealth.iloc[-1] ** (DAYS / len(r)) - 1),
        "volatility %": 100 * vol,
        "Sharpe": (r.mean() * DAYS - CASH_RATE) / vol,
        "max drawdown %": 100 * (wealth / wealth.cummax() - 1).min(),
    }


def walk_forward(returns: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Pick on past data only, hold for the next window, repeat."""
    defensive, equal = [], []
    for start in range(TRAIN, len(returns), TEST):
        train, test = returns[start - TRAIN:start], returns[start:start + TEST]
        defensive.append(portfolio(test[pick_defensive(train)]))
        equal.append(portfolio(test))
    return pd.concat(defensive), pd.concat(equal)


def synthetic(n_days: int = 1800, n_assets: int = 60, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    market = rng.normal(0.0003, 0.009, n_days)
    beta = rng.uniform(0.3, 1.5, n_assets)
    noise = rng.normal(0.0001, 0.012, (n_days, n_assets))
    return pd.DataFrame(market[:, None] * beta + noise, columns=[f"A{i + 1}" for i in range(n_assets)])


def main() -> None:
    if len(sys.argv) > 1:
        returns = pd.read_excel(sys.argv[1])
        returns.columns = [f"A{c}" for c in returns.columns]
    else:
        returns = synthetic()

    chosen = pick_defensive(returns)
    tables = {
        "Same data used to choose": (portfolio(returns[chosen]), portfolio(returns)),
        "Walk-forward, unseen data": walk_forward(returns),
    }
    for title, (defensive, equal) in tables.items():
        print(f"\n{title}")
        print(pd.DataFrame({"defensive": metrics(defensive), "equal weight": metrics(equal)}).round(2))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, (title, (defensive, equal)) in zip(axes, tables.items()):
        for series, label, colour in ((defensive, "Defensive", "#2467B8"), (equal, "Equal weight", "#7A879B")):
            wealth = (1 + series.reset_index(drop=True)).cumprod()
            ax.plot(wealth, color=colour, lw=1.8, label=label)
        ax.set_title(title, loc="left", fontsize=12)
        ax.set_xlabel("Trading days")
        ax.set_ylabel("Value of 1 euro")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig("results.png", dpi=160)


if __name__ == "__main__":
    main()
