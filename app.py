"""Extended Sin Stocks: interactive backtest. Calculations live in src/ and follow the notebook."""
import altair as alt
import pandas as pd
import streamlit as st

from src.backtest import CATEGORIES, FREQUENCIES, run_strategy
from src.data import BENCHMARK, BENCHMARK_EW, load_data
from src.metrics import calendar_year_returns, drawdown, performance_table, wealth

NET, GROSS, SP, EW = 'Strategy (net)', 'Strategy (gross)', 'S&P 500 TR', 'S&P 500 EW (RSP)'
DEFAULTS = {**{f'share_{c}': 25 for c in CATEGORIES}, 'frequency': 'monthly', 'cost': 50, 'amount': 10_000}
PCT = {'Ann. average return', 'CAGR', 'Ann. volatility', 'Alpha (ann.)', 'Tracking error (ann.)', 'Max drawdown'}
REPO = 'https://github.com/marleenk03/Financial-Modeling-BQ'
METRICS = [  # (label, row in the performance table, definition as in the prospectus)
    ('Avg. return p.a.', 'Ann. average return', 'Annualized average monthly log return, net of transaction costs.'),
    ('Volatility p.a.', 'Ann. volatility', 'Annualized standard deviation of monthly log returns.'),
    ('Max drawdown', 'Max drawdown', 'Largest fall of the portfolio value from a previous peak.'),
    ('Sharpe ratio', 'Sharpe ratio', 'Annualized mean excess return over the 3-month T-bill per unit of volatility.'),
    ('Alpha p.a.', 'Alpha (ann.)', 'Annualized CAPM alpha against the S&P 500 TR (OLS on monthly excess returns).'),
    ('Beta', 'Beta', 'CAPM beta against the S&P 500 TR; not annualized.'),
]

st.set_page_config(page_title='Extended Sin Stocks', page_icon='📈', layout='wide')
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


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


def fmt(row, v, digits=2):
    if pd.isna(v):
        return '–'
    v = round(float(v), 10) + 0.0                       # no -0.00 for numerical zeros, as in the notebook
    return f'{v:.{digits}%}' if row in PCT else f'{v:.2f}'


def reset():
    st.session_state.update(DEFAULTS)


with st.sidebar:
    st.header('Assumptions')
    st.button('Reset to prospectus portfolio', on_click=reset, width='stretch')
    amount = st.number_input('Amount invested (USD)', 1_000, 10_000_000, step=1_000, key='amount')
    st.subheader('Industry weights')
    shares = tuple(col.slider(f'{c} (%)', 0, 100, step=5, key=f'share_{c}')
                   for col, c in zip(st.columns(2) * 2, CATEGORIES))
    total = sum(shares)
    if total == 100:
        st.caption('Total: 100% ✓')
    elif total:
        st.warning(f'Weights add up to {total}% and are scaled to 100%: ' + ' · '.join(
            f'{c} {s / total:.0%}' for c, s in zip(CATEGORIES, shares) if s))
    st.subheader('Implementation')
    frequency = st.radio('Rebalancing frequency', FREQUENCIES, key='frequency', format_func=str.capitalize,
                         help='Weights drift with prices between rebalancing dates.')
    cost = st.slider('Transaction costs', 0, 100, step=5, key='cost', format='%d bps',
                     help='Basis points (1 bp = 0.01%) per unit of turnover: charged on purchases plus sales as a '
                          'share of the portfolio; the initial purchase is free.')
    cost_note = st.empty()

st.markdown('<style>.block-container {padding-top: 1.5rem} [data-testid="stSidebarUserContent"] {padding-top: 0}'
            '[data-testid="stSidebarHeader"] {height: auto; padding-top: 0.75rem; padding-bottom: 0}'
            '.st-key-measures [data-testid="stMetricValue"] {font-size: clamp(1.2rem, 2.2vw, 2.25rem)}'
            '.st-key-measures [data-testid="stMetricDelta"] {font-size: 0.75rem}</style>',
            unsafe_allow_html=True)
st.title('Extended Sin Stocks')
st.caption('US tobacco, alcohol, gambling and defence stocks from the S&P 500, backtested against the S&P 500. '
           'Change the assumptions in the sidebar (on a phone: tap » at the top left).')

try:
    data()
except FileNotFoundError:
    st.error('The data folder is missing. It is exported by the group notebook (Section 12).')
    st.stop()
if not total:
    st.warning('Give at least one industry a share above 0%.')
    st.stop()
try:
    returns, perf, turnover = results(shares, frequency, cost)
except ValueError as err:
    st.warning(f'This combination cannot be backtested: {err}.')
    st.stop()
cost_note.caption(f'{cost} bps = {cost / 100:.2f}% of every amount bought or sold. With {frequency} rebalancing '
                  f'this lowers the return by {turnover * cost / 100:.2f} percentage points a year.')

s, b = perf[NET], perf[SP]
start, end = returns.index[0] - pd.DateOffset(months=1), returns.index[-1]
end_s, end_b = amount * s['Value of 1 at end'], amount * b['Value of 1 at end']
with st.container(border=True):
    st.markdown(f'**{amount:,.0f} USD invested from {start:%B %Y} to {end:%B %Y} would now be worth:**')
    c1, c2, c3 = st.columns(3)
    c1.metric('With this strategy', f'${end_s:,.0f}')
    c2.metric('With the S&P 500', f'${end_b:,.0f}')
    c3.metric('Difference', f'{"+" if end_s >= end_b else "−"}${abs(end_s - end_b):,.0f}',
              f'{end_s / end_b - 1:+.0%} vs the S&P 500')
    more = lambda row: 'higher' if s[row] > b[row] else 'lower'
    c1, c2 = st.columns(2)
    c1.markdown(f'- **Volatility:** {more("Ann. volatility")} than the S&P 500\n'
                f'- **Max drawdown:** {"deeper" if s["Max drawdown"] > b["Max drawdown"] else "smaller"} than the S&P 500\'s')
    c2.markdown(f'- **Sharpe ratio:** {more("Sharpe ratio")} than the S&P 500\'s\n'
                f'- **Alpha:** {"statistically significant" if abs(s["Alpha t-stat"]) >= 2 else "not statistically significant"}'
                f' (t = {s["Alpha t-stat"]:.2f})')

NAMES = {NET: 'Strategy (net)', SP: 'S&P 500 TR', EW: 'S&P 500 EW (RSP)'}
COLORS = dict(zip(NAMES.values(), ['#257de0', '#f47230', '#00b894']))


def color(names=tuple(COLORS)):
    """The same colour for each portfolio in every chart; the legend lists only the portfolios shown."""
    return alt.Color('Portfolio:N', sort=list(names), legend=alt.Legend(orient='top', title=None),
                     scale=alt.Scale(domain=list(names), range=[COLORS[n] for n in names]))


def long(df, name):
    """Wide table (one column per portfolio) to the long format Altair needs."""
    return df.rename(columns=NAMES).rename_axis('Month').reset_index().melt('Month', var_name='Portfolio', value_name=name)


growth, drawdowns, years = st.tabs([f'Growth of {amount:,.0f} USD', 'Drawdowns', 'Calendar-year returns'])
with growth:
    log_scale = st.toggle('Logarithmic scale', help='Shows percentage changes at the same size in every period.')
    value = long(amount * wealth(returns[[NET, SP, EW]]), 'Value (USD)')
    scale = (alt.Scale(type='log', domain=[value['Value (USD)'].min() * 0.9, value['Value (USD)'].max() * 1.1])
             if log_scale else alt.Scale(zero=False))
    st.altair_chart(alt.Chart(value).mark_line().encode(
        x=alt.X('Month:T', title=None), y=alt.Y('Value (USD):Q', scale=scale, axis=alt.Axis(format=',.0f')),
        color=color(), tooltip=['Portfolio', alt.Tooltip('Month:T', format='%b %Y'), alt.Tooltip('Value (USD):Q', format=',.0f')],
    ).properties(height=230), width='stretch')
with drawdowns:
    dd = long(-drawdown(returns[[NET, SP, EW]]), 'Drawdown')
    st.altair_chart(alt.Chart(dd).mark_line().encode(
        x=alt.X('Month:T', title=None), y=alt.Y('Drawdown:Q', axis=alt.Axis(format='.0%')),
        color=color(), tooltip=['Portfolio', alt.Tooltip('Month:T', format='%b %Y'), alt.Tooltip('Drawdown:Q', format='.1%')],
    ).properties(height=230), width='stretch')
    st.caption('Fall of the portfolio value from its previous peak; 0% means a new high.')
with years:
    annual = calendar_year_returns(returns[[NET, SP]])
    partial = returns.index[-1].month != 12
    annual.index = [f'{y}*' if partial and y == annual.index[-1] else str(y) for y in annual.index]
    bars = long(annual.rename_axis('Month'), 'Return').rename(columns={'Month': 'Year'})
    st.altair_chart(alt.Chart(bars).mark_bar().encode(
        x=alt.X('Year:N', title=None, axis=alt.Axis(labelAngle=0)), xOffset=alt.XOffset('Portfolio:N', sort=[NAMES[NET], NAMES[SP]]),
        y=alt.Y('Return:Q', axis=alt.Axis(format='.0%')), color=color((NAMES[NET], NAMES[SP])),
        tooltip=['Year', 'Portfolio', alt.Tooltip('Return:Q', format='.1%')],
    ).properties(height=230), width='stretch')
    ahead = (annual[NET] > annual[SP]).sum()
    st.caption(f'The strategy beat the S&P 500 TR in {ahead} of {len(annual)} calendar years.'
               + (f' *{returns.index[-1]:%Y}: January to {returns.index[-1]:%B}.' if partial else ''))

for col, (label, row, explanation) in zip(st.container(key='measures').columns(len(METRICS)), METRICS):
    sign = '−' if row == 'Max drawdown' else ''
    col.metric(label, sign + fmt(row, s[row], 1), f'S&P: {sign}{fmt(row, b[row], 1)}', delta_color='off',
               delta_arrow='off', help=explanation)

with st.expander('Full performance table'):
    st.dataframe(perf.apply(lambda c: pd.Series([fmt(r, v) for r, v in c.items()], index=c.index)), width='stretch')
    st.caption(f'Alpha, beta, tracking error and information ratio against the {SP}; beta is not annualized. '
               f'Alpha t-statistic {s["Alpha t-stat"]:.2f} (|t| ≥ 2 is significant at about 5%). Turnover '
               f'{turnover:.0%} a year, so transaction costs reduce the return by {turnover * cost / 100:.2f} percentage points '
               f'a year.')
    if (shares, frequency, cost) == ((25, 25, 25, 25), 'monthly', 50):
        ref = data()['reference']
        diff = (perf.loc[ref.index, ref.columns] - ref).abs().max().max()
        st.caption('✅ Identical to Table 2 of the notebook.' if diff < 1e-8 else
                   f'⚠️ Differs from Table 2 of the notebook by up to {diff:.2e}.')

with st.expander('Method and assumptions'):
    st.markdown(f'''
- **Universe:** at every month-end, the S&P 500 members whose industry is tobacco, alcohol, gambling or defence.
  Ten firms that were taken over before 2026 are left out because no free source has their returns; this
  survivorship bias is discussed in Section 8.5 of the notebook.
- **Allocation:** each industry gets its chosen share of the money, scaled to 100% (0% leaves it out); the stocks
  within an industry share it equally. If an industry has no eligible stock in a month, its share goes to the others
  in proportion. Weights set at the end of a month use only information available then and earn the next month's
  return.
- **Rebalancing:** back to the target shares at every month-, quarter- or year-end; in between, the shares drift
  with prices.
- **Transaction costs:** the chosen cost per unit of turnover (purchases plus sales as a share of the portfolio);
  the initial purchase is free. No management fees or taxes.
- **Measures:** monthly log returns, annualized by 12 (average) and √12 (volatility). Sharpe ratio over the
  3-month T-bill (FRED). Alpha and beta from an OLS regression of excess returns on the {SP}'s excess returns.
- **Sample:** {returns.index[0]:%B %Y} to {returns.index[-1]:%B %Y}, monthly.
''')

st.caption(f'Historical simulation, not investment advice. Past performance does not predict future returns. '
           f'2270 Financial Modeling · Nova SBE · Moodle group BQ · [Source code]({REPO})')
