# Extended Sin Stocks – Streamlit App

Interactive companion app to the investor prospectus of Moodle group **BQ**
(2270 Financial Modeling, Nova SBE). The app backtests the *Extended Sin Stocks*
strategy (US tobacco, alcohol, gambling and defence stocks in the S&P 500) and
compares it with the S&P 500 total return index and the S&P 500 Equal Weight ETF (RSP).

| | |
|---|---|
| **Live app** | https://sin-stocks-bq.streamlit.app |
| **Notebook** | `sin_stocks_model_v5.ipynb` (Colab link: *to be added*) |
| **Sample** | 2006-11 to 2026-10, monthly |
| **Group** | Moodle group BQ |

> **Status:** the app is under construction. Items marked *(planned)* below are not in the
> repository yet.

## What the user can change *(planned)*

| Assumption | Options | Default (= prospectus) |
|---|---|---|
| Universe / allocation variant | Main rule, 1/N per stock, max 12.5 % per stock, without defence, with RTX and L3, survivors only, hand-built universe | Main rule (25 % per category) |
| Transaction costs | 0 – 100 bp per unit of turnover | 50 bp |
| Rebalancing frequency | monthly, quarterly, annual | monthly |
| Benchmark | S&P 500 TR, S&P 500 EW (RSP) | S&P 500 TR |

The app shows the cumulative value of 1 against the benchmark, drawdowns and a table with
annualized average return, volatility, Sharpe ratio, alpha, beta (not annualized) and
information ratio.

## Consistency with the notebook

The notebook is the single source of truth. The app does **not** download data; it reads
the files in `data/`, which are exported by the notebook (`app_data.zip`). All formulas
follow Section 5 of the notebook:

- monthly **log** returns; risk-free rate = previous month's 3-month T-bill (FRED TB3MS)
- annualization × 12 (mean) and × √12 (volatility); beta is not annualized
- alpha and beta from an OLS regression of excess strategy returns on excess benchmark returns

With default settings the app must reproduce Prospectus Table 2
(`data/reference_table2.csv`); `tests/test_consistency.py` checks this *(planned)*.

## Run locally

```bash
git clone https://github.com/marleenk03/Financial-Modeling.git
cd Financial-Modeling
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Run the tests with `pytest` *(planned)*.

## Repository layout

```
app.py                 Streamlit entry point (UI only, no calculations)
requirements.txt       dependencies (versions to be pinned)
CONTRIBUTING.md        how the group works in this repository (branches, reviews, data)
src/metrics.py         performance measures, notebook Section 5      (planned)
src/backtest.py        rebalancing and transaction-cost engine, Section 4   (planned)
data/                  exported from the notebook – never edit by hand  (planned)
tests/                 consistency and unit tests                     (planned)
```

## Data sources

Yahoo Finance (prices, benchmarks), FRED (risk-free rate), SEC EDGAR via SRAF (SIC codes),
Wikipedia and GitHub `fja05680/sp500` (index membership). Full documentation, including
adjustments and the treatment of delisted firms, is in Section 1 of the notebook.

## AI use

The code of this app is written with the help of Claude Code (Anthropic). Every number is
checked against the notebook. See Section 11 of the notebook and the prospectus for the full
disclosure.

## Disclaimer

Academic project. Past performance does not predict future returns; this is not
investment advice.
