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

| Assumption | Options | Default (= notebook main rule) |
|---|---|---|
| Categories | any combination of tobacco, alcohol, gambling and defence | all four |
| Rebalancing frequency | monthly, quarterly, annual | monthly |
| Trading costs | 0–100 bps per unit of turnover, in steps of 5 | 50 bps |

The selected categories share the capital equally; the stocks within a category share its
capital equally. The app shows the cumulative value of 1 USD against both benchmarks, the
key measures next to the S&P 500's, and a table with annualized average return, CAGR,
volatility, Sharpe ratio, alpha (with t-statistic), beta (not annualized), tracking error,
information ratio, maximum drawdown and the value of 1 USD at the end.

## Consistency with the notebook

The notebook is the single source of truth. The functions in `src/` are copied from it
(Sections 3–5) and the app reads the data that notebook Section 12 exports. With the
default settings the app reproduces Table 2 of the notebook to within 1e-8 and says so
below the table; `tests/test_app.py` checks the same and that every category runs with
every rebalancing frequency.

- monthly **log** returns; risk-free rate = previous month's 3-month T-bill (FRED TB3MS)
- annualization × 12 (mean) and × √12 (volatility); beta is not annualized
- alpha and beta from an OLS regression of excess strategy returns on excess S&P 500 returns
- weights set at the end of a month use only information available then

## Data

The app downloads nothing. It reads the files that the notebook exports (`app_data.zip`,
Section 12) from the folder `data/`. That folder is **not in this repository**: it contains
returns from CRSP (WRDS), which are licensed and may not be published, so `data/` is listed
in `.gitignore`. Without it the app shows a notice instead of results.

Sources: Yahoo Finance (prices, benchmarks), FRED (risk-free rate), CRSP via WRDS (firms
that left the index), SEC EDGAR via SRAF (SIC codes), Wikipedia and GitHub `fja05680/sp500`
(index membership). Section 1 of the notebook documents all sources and adjustments.

## Run locally

```bash
git clone https://github.com/marleenk03/Financial-Modeling-BQ.git
cd Financial-Modeling-BQ
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Unzip `app_data.zip` from the notebook into a folder `data/`, then:

```bash
streamlit run app.py
```

Run the tests with `pip install pytest` and `pytest`. Without `data/` only the engine test
runs; the data tests are skipped.

## Repository layout

```
app.py                     Streamlit interface (no calculations)
src/backtest.py            allocation rule, rebalancing and trading costs (notebook Sections 3–4)
src/metrics.py             performance measures (notebook Section 5)
src/data.py                reads the notebook export in data/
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
