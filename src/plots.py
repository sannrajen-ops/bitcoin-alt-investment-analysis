"""Charts for the analysis. Each function saves a PNG to the results folder."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from . import metrics

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
COLORS = {"Bitcoin": "#F7931A", "S&P 500": "#1f5fa8", "Gold": "#C9A227", "Bonds": "#6b7b8c"}

plt.rcParams.update({
    "figure.figsize": (11, 6),
    "figure.dpi": 110,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
})


def _save(fig, name: str) -> Path:
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def plot_growth(prices: pd.DataFrame) -> Path:
    """Growth of $1 invested at the start (log scale)."""
    fig, ax = plt.subplots()
    growth = prices / prices.iloc[0]
    for col in growth:
        ax.plot(growth.index, growth[col], label=col, color=COLORS.get(col), lw=1.6)
    ax.set_yscale("log")
    ax.set_title("Growth of $1 Invested (log scale)")
    ax.set_ylabel("Value of $1")
    ax.legend()
    return _save(fig, "01_growth_of_1.png")


def plot_rolling_volatility(prices: pd.DataFrame, window: int = 30) -> Path:
    fig, ax = plt.subplots()
    vol = metrics.rolling_volatility(prices, window)
    for col in vol:
        ax.plot(vol.index, vol[col] * 100, label=col, color=COLORS.get(col), lw=1.2)
    ax.set_title(f"{window}-Day Rolling Annualised Volatility")
    ax.set_ylabel("Volatility (%)")
    ax.legend()
    return _save(fig, "02_rolling_volatility.png")


def plot_drawdowns(prices: pd.DataFrame) -> Path:
    fig, ax = plt.subplots()
    for col in prices:
        dd = metrics.drawdown_series(prices[col]) * 100
        ax.fill_between(dd.index, dd, 0, alpha=0.25, color=COLORS.get(col))
        ax.plot(dd.index, dd, label=col, color=COLORS.get(col), lw=1)
    ax.set_title("Drawdown from Previous Peak")
    ax.set_ylabel("Drawdown (%)")
    ax.legend(loc="lower left")
    return _save(fig, "03_drawdowns.png")


def plot_risk_return(summary: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 6))
    for name, row in summary.iterrows():
        x, y = row["Annual Volatility"] * 100, row["CAGR"] * 100
        ax.scatter(x, y, s=180, color=COLORS.get(name), edgecolor="black", zorder=3)
        ax.annotate(f"{name}\nSharpe {row['Sharpe Ratio']:.2f}", (x, y),
                    textcoords="offset points", xytext=(10, 6))
    ax.set_xlabel("Annual Volatility (%)")
    ax.set_ylabel("CAGR (%)")
    ax.set_title("Risk vs Return")
    return _save(fig, "04_risk_return.png")


def plot_correlation(prices: pd.DataFrame) -> Path:
    corr = metrics.daily_returns(prices).corr()
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=30, ha="right")
    ax.set_yticks(range(len(corr)), corr.index)
    ax.grid(False)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center",
                    color="white" if abs(corr.iloc[i, j]) > 0.5 else "black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Correlation of Daily Returns")
    return _save(fig, "05_correlation_matrix.png")


def plot_rolling_correlation(prices: pd.DataFrame, window: int = 90) -> Path:
    fig, ax = plt.subplots()
    for other in [c for c in prices if c != "Bitcoin"]:
        rc = metrics.rolling_correlation(prices, "Bitcoin", other, window)
        ax.plot(rc.index, rc, label=f"BTC vs {other}", color=COLORS.get(other), lw=1.2)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_title(f"{window}-Day Rolling Correlation with Bitcoin")
    ax.set_ylabel("Correlation")
    ax.legend()
    return _save(fig, "06_rolling_correlation.png")


def plot_yearly_returns(yearly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(12, 6))
    n = len(yearly.columns)
    width = 0.8 / n
    x = np.arange(len(yearly))
    for i, col in enumerate(yearly):
        ax.bar(x + i * width - 0.4 + width / 2, yearly[col] * 100, width,
               label=col, color=COLORS.get(col))
    ax.set_xticks(x, yearly.index)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_title("Calendar-Year Returns")
    ax.set_ylabel("Return (%)")
    ax.legend()
    return _save(fig, "07_yearly_returns.png")


def plot_return_distribution(prices: pd.DataFrame) -> Path:
    rets = metrics.daily_returns(prices) * 100
    fig, ax = plt.subplots()
    bins = np.linspace(-15, 15, 121)
    for col in rets:
        ax.hist(rets[col].clip(-15, 15), bins=bins, alpha=0.45, label=col,
                color=COLORS.get(col), density=True)
    ax.set_title("Distribution of Daily Returns")
    ax.set_xlabel("Daily Return (%)")
    ax.set_ylabel("Density")
    ax.legend()
    return _save(fig, "08_return_distribution.png")


def plot_portfolio(portfolio: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    cols = [("Sharpe Ratio", "Sharpe Ratio", 1), ("CAGR", "CAGR (%)", 100),
            ("Max Drawdown", "Max Drawdown (%)", 100)]
    for ax, (col, label, scale) in zip(axes, cols):
        ax.bar(portfolio.index, portfolio[col] * scale, color="#F7931A")
        ax.set_title(label)
        ax.tick_params(axis="x", rotation=30)
    fig.suptitle("60/40 Portfolio with Bitcoin Added (quarterly rebalancing)")
    return _save(fig, "09_portfolio_allocation.png")
