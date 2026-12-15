# Evaluating Bitcoin as an Alternative Investment

**An Analysis of Historical Returns, Market Volatility, and Risk-Adjusted Performance**

This project evaluates whether Bitcoin is a sound alternative investment. It compares Bitcoin with three traditional assets (the S&P 500, gold and US bonds) on returns, volatility, downside risk and risk-adjusted performance. It also tests what happens when a small amount of Bitcoin is added to a traditional 60/40 portfolio.

## Research Questions

1. How have Bitcoin's historical returns compared with stocks, gold and bonds?
2. How volatile is Bitcoin, and how has its volatility changed over time?
3. Once risk is taken into account, does Bitcoin still outperform?
4. How closely does Bitcoin move with traditional assets, and can it diversify a portfolio?
5. What allocation to Bitcoin, if any, improves a 60/40 portfolio?

## Assets and Data

| Asset | Ticker (Yahoo Finance) | Role |
|---|---|---|
| Bitcoin | `BTC-USD` | Asset under study |
| S&P 500 | `^GSPC` | Equity benchmark |
| Gold | `GC=F` | Traditional alternative / store of value |
| US Bonds | `AGG` | Fixed-income benchmark |

- **Source:** Yahoo Finance, via the `yfinance` library
- **Period:** 17 September 2014 (start of Yahoo's Bitcoin history) to today
- **Frequency:** daily closing prices, aligned on days when all four assets traded

## Metrics

| Category | Metrics |
|---|---|
| Returns | Total return, CAGR, calendar-year returns |
| Volatility | Annualised volatility, 30-day rolling volatility |
| Risk-adjusted performance | Sharpe ratio, Sortino ratio, Calmar ratio |
| Downside risk | Maximum drawdown, 95% Value at Risk (VaR), Conditional VaR |
| Distribution | Skewness, excess kurtosis |
| Market relationship | Beta vs S&P 500, correlation matrix, 90-day rolling correlation |
| Portfolio | 60/40 stocks/bonds with 0%, 1%, 2.5%, 5% and 10% Bitcoin, rebalanced quarterly |

### Formulas

- **CAGR** = (End value / Start value)^(1 / years) − 1
- **Annualised volatility** = σ(daily returns) × √252
- **Sharpe ratio** = (mean daily return − daily risk-free rate) / σ(daily returns) × √252
- **Sortino ratio** = like Sharpe, but divides by downside deviation only
- **Maximum drawdown** = largest fall from a previous peak
- **Calmar ratio** = CAGR / |maximum drawdown|
- **VaR (95%)** = the daily loss exceeded on only 5% of days
- **Beta** = Cov(asset, market) / Var(market)

## Project Structure

```
bitcoin-alt-investment-analysis/
├── data/                 # downloaded prices (prices.csv)
├── results/              # charts (PNG) and tables (CSV)
├── src/
│   ├── fetch_data.py     # downloads and aligns price data
│   ├── metrics.py        # all return, risk and portfolio calculations
│   └── plots.py          # chart generation
├── main.py               # runs the full analysis
├── requirements.txt
└── README.md
```

## How to Run

```bash
# 1. Clone the repository
git clone https://github.com/sannrajen-ops/bitcoin-alt-investment-analysis.git
cd bitcoin-alt-investment-analysis

# 2. Install dependencies (Python 3.10+)
pip install -r requirements.txt

# 3. Run the analysis
python main.py
```

Options:

```bash
python main.py --start 2018-01-01 --end 2025-12-31   # custom period
python main.py --rf 0.04                             # risk-free rate of 4%
python main.py --offline                             # reuse saved data/prices.csv
```

**Google Colab:** upload the project folder (or `git clone` it in a cell), then run `!pip install -r requirements.txt` and `!python main.py`.

## Output

The script prints the summary tables and saves them to `results/`:

| File | Contents |
|---|---|
| `summary_metrics.csv` | All metrics for each asset |
| `yearly_returns.csv` | Calendar-year returns |
| `portfolio_analysis.csv` | 60/40 portfolio results at each Bitcoin weight |
| `01_growth_of_1.png` | Growth of $1 invested (log scale) |
| `02_rolling_volatility.png` | 30-day rolling volatility |
| `03_drawdowns.png` | Drawdowns from previous peaks |
| `04_risk_return.png` | Risk vs return scatter with Sharpe ratios |
| `05_correlation_matrix.png` | Correlation of daily returns |
| `06_rolling_correlation.png` | Bitcoin's rolling correlation with each asset |
| `07_yearly_returns.png` | Calendar-year returns by asset |
| `08_return_distribution.png` | Distribution of daily returns |
| `09_portfolio_allocation.png` | Effect of adding Bitcoin to a 60/40 portfolio |

## Key Findings

> Run `python main.py` and fill in this section from `results/summary_metrics.csv` and the charts.

- **Returns:** …
- **Volatility:** …
- **Risk-adjusted performance:** …
- **Drawdowns:** …
- **Diversification:** …
- **Portfolio allocation:** …

## Methodology Notes and Limitations

- Bitcoin trades every day; the other assets trade about 252 days a year. Prices are aligned on common trading days so every asset is measured over the same dates.
- The risk-free rate defaults to 2% a year and can be changed with `--rf`.
- Past performance does not predict future returns. Bitcoin's history is short and covers a few distinct market regimes.
- Results ignore transaction costs, taxes and exchange fees.
- Gold uses front-month futures (`GC=F`) as a proxy for the spot price.

## Tech Stack

Python · pandas · NumPy · Matplotlib · yfinance

## Disclaimer

This project is for academic and educational purposes only and is not financial advice.
