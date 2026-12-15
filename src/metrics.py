"""Return, volatility and risk-adjusted performance metrics."""

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Simple daily percentage returns."""
    return prices.pct_change().dropna()


def cagr(prices: pd.Series) -> float:
    """Compound annual growth rate."""
    years = (prices.index[-1] - prices.index[0]).days / 365.25
    return (prices.iloc[-1] / prices.iloc[0]) ** (1 / years) - 1


def annual_volatility(returns: pd.Series) -> float:
    return returns.std() * np.sqrt(TRADING_DAYS)


def sharpe_ratio(returns: pd.Series, rf: float = 0.02) -> float:
    """Annualised Sharpe ratio; rf is the annual risk-free rate."""
    excess = returns - rf / TRADING_DAYS
    return excess.mean() / returns.std() * np.sqrt(TRADING_DAYS)


def sortino_ratio(returns: pd.Series, rf: float = 0.02) -> float:
    """Like Sharpe, but penalises only downside volatility."""
    excess = returns - rf / TRADING_DAYS
    downside = np.sqrt((np.minimum(excess, 0) ** 2).mean())
    return excess.mean() / downside * np.sqrt(TRADING_DAYS)


def drawdown_series(prices: pd.Series) -> pd.Series:
    """Percentage fall from the running peak at each date."""
    return prices / prices.cummax() - 1


def max_drawdown(prices: pd.Series) -> float:
    return drawdown_series(prices).min()


def calmar_ratio(prices: pd.Series) -> float:
    """CAGR divided by the size of the worst drawdown."""
    return cagr(prices) / abs(max_drawdown(prices))


def value_at_risk(returns: pd.Series, level: float = 0.95) -> float:
    """Historical one-day VaR: the loss exceeded on (1 - level) of days."""
    return returns.quantile(1 - level)


def conditional_var(returns: pd.Series, level: float = 0.95) -> float:
    """Average loss on the days worse than VaR (expected shortfall)."""
    var = value_at_risk(returns, level)
    return returns[returns <= var].mean()


def beta(asset: pd.Series, market: pd.Series) -> float:
    return asset.cov(market) / market.var()


def summary_table(prices: pd.DataFrame, rf: float = 0.02, market: str = "S&P 500") -> pd.DataFrame:
    """One row per asset with all the headline metrics."""
    rets = daily_returns(prices)
    rows = {}
    for col in prices.columns:
        p, r = prices[col], rets[col]
        rows[col] = {
            "Total Return": p.iloc[-1] / p.iloc[0] - 1,
            "CAGR": cagr(p),
            "Annual Volatility": annual_volatility(r),
            "Sharpe Ratio": sharpe_ratio(r, rf),
            "Sortino Ratio": sortino_ratio(r, rf),
            "Max Drawdown": max_drawdown(p),
            "Calmar Ratio": calmar_ratio(p),
            "Daily VaR (95%)": value_at_risk(r),
            "Daily CVaR (95%)": conditional_var(r),
            "Skewness": r.skew(),
            "Excess Kurtosis": r.kurt(),
            f"Beta vs {market}": beta(r, rets[market]) if market in rets else np.nan,
        }
    return pd.DataFrame(rows).T


def rolling_volatility(prices: pd.DataFrame, window: int = 30) -> pd.DataFrame:
    return daily_returns(prices).rolling(window).std() * np.sqrt(TRADING_DAYS)


def rolling_correlation(prices: pd.DataFrame, a: str, b: str, window: int = 90) -> pd.Series:
    rets = daily_returns(prices)
    return rets[a].rolling(window).corr(rets[b])


def yearly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Calendar-year returns for each asset."""
    yearly = prices.resample("YE").last()
    first = prices.iloc[[0]]
    yearly = pd.concat([first, yearly])
    out = yearly.pct_change().dropna()
    out.index = out.index.year
    return out[~out.index.duplicated(keep="last")]


def portfolio_analysis(
    prices: pd.DataFrame,
    btc_weights=(0.0, 0.01, 0.025, 0.05, 0.10),
    base: dict | None = None,
    rf: float = 0.02,
    rebalance: str = "QE",
) -> pd.DataFrame:
    """Effect of adding Bitcoin to a traditional 60/40 portfolio.

    Bitcoin's weight is taken proportionally from the base assets, and the
    portfolio is rebalanced back to target weights every quarter.
    """
    base = base or {"S&P 500": 0.6, "Bonds": 0.4}
    rets = daily_returns(prices)
    rebalance_dates = set(rets.resample(rebalance).last().index)
    rows = {}
    for w in btc_weights:
        target = {k: v * (1 - w) for k, v in base.items()}
        target["Bitcoin"] = w
        target = pd.Series(target)
        holdings = target.copy()
        values = []
        value = 1.0
        for date, r in rets[target.index].iterrows():
            holdings = holdings * (1 + r)
            value = holdings.sum()
            values.append(value)
            if date in rebalance_dates:
                holdings = target * value
        curve = pd.Series(values, index=rets.index)
        prets = curve.pct_change().dropna()
        rows[f"{w:.1%} BTC"] = {
            "CAGR": cagr(curve),
            "Annual Volatility": annual_volatility(prets),
            "Sharpe Ratio": sharpe_ratio(prets, rf),
            "Sortino Ratio": sortino_ratio(prets, rf),
            "Max Drawdown": max_drawdown(curve),
        }
    return pd.DataFrame(rows).T
