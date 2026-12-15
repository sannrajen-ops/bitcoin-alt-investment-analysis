"""Run the full Bitcoin alternative-investment analysis.

Usage:
    python main.py                      # download data and run everything
    python main.py --start 2018-01-01   # custom period
    python main.py --rf 0.04            # custom risk-free rate
    python main.py --offline            # reuse data/prices.csv
"""

import argparse

import pandas as pd

from src import fetch_data, metrics, plots

PCT_COLS = [
    "Total Return", "CAGR", "Annual Volatility", "Max Drawdown",
    "Daily VaR (95%)", "Daily CVaR (95%)",
]


def format_table(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy().astype(object)
    for col in df.columns:
        if col in PCT_COLS:
            out[col] = df[col].map(lambda v: f"{v:.2%}")
        else:
            out[col] = df[col].map(lambda v: f"{v:.2f}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--start", default="2014-09-17", help="start date (YYYY-MM-DD)")
    parser.add_argument("--end", default=None, help="end date (YYYY-MM-DD), default today")
    parser.add_argument("--rf", type=float, default=0.02, help="annual risk-free rate, e.g. 0.04")
    parser.add_argument("--offline", action="store_true", help="use saved data/prices.csv")
    args = parser.parse_args()

    if args.offline:
        prices = fetch_data.load_prices()
    else:
        print("Downloading prices from Yahoo Finance...")
        prices = fetch_data.download_prices(args.start, args.end)

    prices = fetch_data.align_prices(prices)
    prices = prices.loc[args.start:args.end]
    print(f"Period: {prices.index[0].date()} to {prices.index[-1].date()} "
          f"({len(prices)} common trading days)\n")

    summary = metrics.summary_table(prices, rf=args.rf)
    yearly = metrics.yearly_returns(prices)
    portfolio = metrics.portfolio_analysis(prices, rf=args.rf)

    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)
    print("=== Risk & Return Summary ===")
    print(format_table(summary).T, "\n")
    print("=== Calendar-Year Returns ===")
    print((yearly * 100).round(1).astype(str).add("%"), "\n")
    print("=== Adding Bitcoin to a 60/40 Portfolio ===")
    print(format_table(portfolio), "\n")

    plots.RESULTS_DIR.mkdir(exist_ok=True)
    summary.to_csv(plots.RESULTS_DIR / "summary_metrics.csv")
    yearly.to_csv(plots.RESULTS_DIR / "yearly_returns.csv")
    portfolio.to_csv(plots.RESULTS_DIR / "portfolio_analysis.csv")

    charts = [
        plots.plot_growth(prices),
        plots.plot_rolling_volatility(prices),
        plots.plot_drawdowns(prices),
        plots.plot_risk_return(summary),
        plots.plot_correlation(prices),
        plots.plot_rolling_correlation(prices),
        plots.plot_yearly_returns(yearly),
        plots.plot_return_distribution(prices),
        plots.plot_portfolio(portfolio),
    ]
    print(f"Saved {len(charts)} charts and 3 CSV tables to {plots.RESULTS_DIR}")


if __name__ == "__main__":
    main()
