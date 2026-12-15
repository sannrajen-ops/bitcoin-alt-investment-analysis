"""Download and prepare daily price data for Bitcoin and benchmark assets."""

from pathlib import Path

import pandas as pd

# Display name -> Yahoo Finance ticker
TICKERS = {
    "Bitcoin": "BTC-USD",
    "S&P 500": "^GSPC",
    "Gold": "GC=F",
    "Bonds": "AGG",
}

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PRICES_CSV = DATA_DIR / "prices.csv"


def download_prices(start: str = "2014-09-17", end: str | None = None) -> pd.DataFrame:
    """Download daily adjusted close prices from Yahoo Finance and save them to data/prices.csv."""
    import yfinance as yf  # imported here so offline mode works without it

    raw = yf.download(
        list(TICKERS.values()),
        start=start,
        end=end,
        auto_adjust=True,
        progress=False,
    )["Close"]
    prices = raw.rename(columns={v: k for k, v in TICKERS.items()})[list(TICKERS)]
    DATA_DIR.mkdir(exist_ok=True)
    prices.to_csv(PRICES_CSV)
    return prices


def load_prices(path: Path = PRICES_CSV) -> pd.DataFrame:
    """Load previously saved prices from CSV."""
    if not Path(path).exists():
        raise FileNotFoundError(
            f"{path} not found. Run without --offline to download data first."
        )
    return pd.read_csv(path, index_col=0, parse_dates=True)


def align_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Keep only days on which every asset traded.

    Bitcoin trades 7 days a week while stocks, gold and bonds trade about
    252 days a year, so aligning on common trading days makes the
    comparison fair.
    """
    return prices.dropna(how="any").sort_index()
