"""Extended Sin Stocks: interactive backtest. Calculations live in src/ and follow the notebook."""
import altair as alt
import pandas as pd
import streamlit as st

from src.backtest import CATEGORIES, FREQUENCIES, run_strategy
from src.data import BENCHMARK, BENCHMARK_EW, load_data
from src.metrics import performance_table, wealth

NET, GROSS, SP, EW = 'Strategy (net)', 'Strategy (gross)', 'S&P 500 TR', 'S&P 500 EW (RSP)'
DEFAULTS = ((25, 25, 25, 25), 'monthly', 50)
PCT = {'Ann. average return', 'CAGR', 'Ann. volatility', 'Alpha (ann.)', 'Tracking error (ann.)', 'Max drawdown'}
REPO = 'https://github.com/marleenk03/Financial-Modeling-BQ'

st.set_page_config(page_title='Extended Sin Stocks', page_icon='📈', layout='wide')


@st.cache_data(show_spinner=False)
def data():
    return load_data()


@st.cache_data(show_spinner='Running the backtest…')
def results(shares, frequency, cost_bps):
    d = data()
    bt = run_strategy(d, dict(zip(CATEGORIES, shares)), frequency, cost_bps / 1e4)
    p = bt.index
    returns = pd.DataFrame({NET: bt['r_net'], GROSS: bt['r_gross'],
                            SP: d['bench_log'][BENCHMARK].loc[p], EW: d['bench_log'][BENCHMARK_EW].loc[p]})
    return returns, performance_table(returns, d['rf'].loc[p], returns[SP]), 12 * bt['turnover'].mean()


def fmt(row, v):
    if pd.isna(v):
        return '–'
    v = round(float(v), 10) + 0.0                       # no -0.00 for numerical zeros, as in the notebook
    return f'{v:.2%}' if row in PCT else f'{v:.2f}'


st.title('Extended Sin Stocks')
st.markdown('A portfolio of US tobacco, alcohol, gambling and defence stocks from the S&P 500, backtested against '
            'the S&P 500. Change the assumptions in the sidebar to see how the results respond.')

with st.sidebar:
    st.header('Assumptions')
    st.caption('The defaults reproduce the prospectus.')
    st.subheader('Share of capital per industry')
    shares = tuple(st.slider(f'{c} (%)', 0, 100, 25, step=5) for c in CATEGORIES)
    if sum(shares):
        st.caption('Invested: ' + ' · '.join(f'{c} {s / sum(shares):.0%}' for c, s in zip(CATEGORIES, shares) if s)
                   + ('' if sum(shares) == 100 else ' (rescaled to 100%)'))
    st.subheader('Implementation')
    frequency = st.radio('Rebalancing frequency', FREQUENCIES, format_func=str.capitalize)
    cost_bps = st.slider('Trading costs (bps per unit of turnover)', 0, 100, 50, step=5)

try:
    data()
except FileNotFoundError:
    st.error('The data folder is missing. It is exported by the group notebook (Section 12).')
    st.stop()
if not sum(shares):
    st.warning('Give at least one industry a share above 0%.')
    st.stop()
try:
    returns, perf, turnover = results(shares, frequency, cost_bps)
except ValueError as err:
    st.warning(f'This combination cannot be backtested: {err}.')
    st.stop()

s, b = perf[NET], perf[SP]
cols = st.columns(6)
for col, (label, row) in zip(cols, [('Average return p.a.', 'Ann. average return'), ('Volatility p.a.', 'Ann. volatility'),
                                    ('Sharpe ratio', 'Sharpe ratio'), ('Alpha p.a.', 'Alpha (ann.)'),
                                    ('Beta', 'Beta'), ('Information ratio', 'Information ratio')]):
    col.metric(label, fmt(row, s[row]), f'S&P 500: {fmt(row, b[row])}', delta_color='off', delta_arrow='off')
st.caption(f'Strategy net of trading costs; alpha, beta and information ratio against the {SP}. '
           f'Alpha t-statistic {s["Alpha t-stat"]:.2f} (|t| ≥ 2 is significant at about 5%). '
           f'Annual turnover {turnover:.0%}, costing {turnover * cost_bps / 100:.2f} percentage points a year.')

value = wealth(returns[[NET, SP, EW]]).rename_axis('Month').reset_index().melt('Month', var_name='Portfolio',
                                                                                 value_name='Value of 1 USD')
st.subheader(f'1 USD invested at the end of {value.Month.min():%B %Y} became {s["Value of 1 at end"]:.1f} USD in the '
             f'strategy, against {b["Value of 1 at end"]:.1f} USD in the S&P 500')
st.altair_chart(alt.Chart(value).mark_line().encode(
    x=alt.X('Month:T', title=None),
    y=alt.Y('Value of 1 USD:Q', scale=alt.Scale(type='log', domain=[value['Value of 1 USD'].min() * 0.9, value['Value of 1 USD'].max() * 1.1]), title='Value of 1 USD (log scale)'),
    color=alt.Color('Portfolio:N', sort=[NET, SP, EW], legend=alt.Legend(orient='top', title=None),
                    scale=alt.Scale(range=['#257de0', '#f47230', '#00b894'])),
    tooltip=['Portfolio', alt.Tooltip('Month:T', format='%b %Y'), alt.Tooltip('Value of 1 USD:Q', format='.2f')],
), width='stretch')

st.subheader('Performance measures')
st.dataframe(perf.apply(lambda c: pd.Series([fmt(r, v) for r, v in c.items()], index=c.index)),
             width='stretch')
if (shares, frequency, cost_bps) == DEFAULTS:
    ref = data()['reference']
    diff = (perf.loc[ref.index, ref.columns] - ref).abs().max().max()
    st.caption('✅ Identical to Table 2 of the notebook.' if diff < 1e-8 else
               f'⚠️ Differs from Table 2 of the notebook by up to {diff:.2e}.')

with st.expander('Method and assumptions'):
    st.markdown(f'''
- **Universe:** at every month-end, the S&P 500 members whose industry is tobacco, alcohol, gambling or defence.
  Ten firms that were taken over before 2026 are left out because no free source has their returns; this
  survivorship bias is discussed in Section 8.5 of the notebook.
- **Allocation:** each industry gets its chosen share of the capital, rescaled to 100% (0% leaves it out); the
  stocks within an industry share its capital equally. If an industry has no eligible stock in a month, its share
  goes to the others in proportion. Weights set at the end of a month use only information available then and earn
  the next month's return.
- **Rebalancing:** back to the target weights at every month-, quarter- or year-end; in between, weights drift.
- **Trading costs:** the chosen cost times turnover (purchases plus sales as a share of the portfolio); the
  initial purchase is free. No management fees or taxes.
- **Measures:** monthly log returns, annualized by 12 (average) and √12 (volatility). Sharpe ratio over the
  3-month T-bill (FRED). Alpha and beta from an OLS regression of excess returns on the {SP}'s excess returns;
  beta is not annualized.
- **Sample:** {returns.index[0]:%B %Y} to {returns.index[-1]:%B %Y}, monthly.
''')

st.caption(f'Historical simulation, not investment advice. Past performance does not predict future returns. '
           f'2270 Financial Modeling · Nova SBE · Moodle group BQ · [Source code]({REPO})')
