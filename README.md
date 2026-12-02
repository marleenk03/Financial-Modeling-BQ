# Extended Sin Stocks – Streamlit App

Interactive companion app to the investor prospectus of Moodle group **BQ**
(2270 Financial Modeling, Nova SBE). The app backtests the *Extended Sin Stocks* strategy
(US tobacco, alcohol, gambling and defence stocks in the S&P 500) and compares it with the
S&P 500 total return index and the S&P 500 Equal Weight ETF (RSP).

| | |
|---|---|
| **Live app** | https://sin-stocks-bq.streamlit.app |
| **Sample** | January 2007 to October 2026, monthly |
| **Group** | Moodle group BQ |

## What the user can change

| Setting | Options | Default (= notebook main rule) |
|---|---|---|
| Amount invested | 1,000 to 10,000,000 USD (only scales the results) | 10,000 USD |
| Industry weights | 0–100% each for tobacco, alcohol, gambling and defence, in steps of 5; scaled to 100% with a visible note, 0% leaves an industry out | 25% each |
| Rebalancing frequency | monthly, quarterly, annual | monthly |
| Transaction costs | 0–100 bps per unit of turnover, in steps of 5 | 50 bps |

The app opens with a summary for investors (what the amount would have grown to compared
with the S&P 500, and how volatility, maximum drawdown, Sharpe ratio and alpha compare),
shows three charts in tabs (growth of the amount in USD on a normal or logarithmic scale,
drawdowns, calendar-year returns against the S&P 500 TR) and six key measures next to the
S&P 500's with their definitions. The full table
(annualized average return, CAGR, volatility, Sharpe ratio, alpha with t-statistic, beta,
tracking error, information ratio, maximum drawdown, value of 1 USD at the end) is under
"Full performance table". A button resets all settings to the prospectus defaults.

## Consistency with the notebook

The notebook is the single source of truth. The functions in `src/` are copied from it
(Sections 3–5) and the app reads the data that notebook Section 12 exports. With the
default settings the app reproduces Table 2 of the notebook to within 1e-8 and says so
below the table; `tests/test_app.py` checks the same and that every industry runs on its own with
every rebalancing frequency and that shares are rescaled correctly.

- monthly **log** returns; risk-free rate = previous month's 3-month T-bill (FRED TB3MS)
- annualization × 12 (mean) and × √12 (volatility); beta is not annualized
- alpha and beta from an OLS regression of excess strategy returns on excess S&P 500 returns
- weights set at the end of a month use only information available then

## Data

The app downloads nothing. It reads the files in `data/`, which notebook Section 12 exports
(`app_data.zip`); only the files the app needs are kept. All data are freely available:
Yahoo Finance (prices, benchmarks), FRED (3-month T-bill rate) and a pinned list of S&P 500
members on GitHub (`fja05680/sp500`). Ten firms that were taken over before 2026 are left out
because no free source has their returns; Section 8.5 of the notebook discusses the
survivorship bias. Section 1 of the notebook documents all sources and adjustments.

To update the data, run the notebook in a fresh Colab session, download `app_data.zip` and
replace the files in `data/` in a pull request.

## Run locally

```bash
git clone https://github.com/marleenk03/Financial-Modeling-BQ.git
cd Financial-Modeling-BQ
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Then start the app:

```bash
streamlit run app.py
```

Run the tests with `pip install pytest` and `pytest`.

## Repository layout

```
app.py                     Streamlit interface (no calculations)
src/backtest.py            allocation rule, rebalancing and trading costs (notebook Sections 3–4)
src/metrics.py             performance measures, drawdowns, calendar-year returns (notebook Sections 5, 8.3)
src/data.py                reads the notebook export in data/
data/                      notebook export (Section 12): returns, benchmarks, risk-free rate, categories
tests/test_app.py          consistency with notebook Table 2 and engine checks
.streamlit/config.toml     no usage statistics, viewer toolbar
pytest.ini                 lets pytest find src/
.github/workflows/         runs the tests on every push and pull request
CONTRIBUTING.md            how the group works in this repository
```

## AI use

The strategy, its parameters and the choice of assumptions in the app are the group's own
decisions. We used Claude Code (Anthropic) to help write the app's code and reviewed every
change in a pull request; the test above checks every number against the notebook. See the
notebook and the prospectus for the full disclosure.

## Disclaimer

Academic project. Historical simulation, not investment advice. Past performance does not
predict future returns.
