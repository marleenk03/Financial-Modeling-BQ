"""Extended Sin Stocks: interactive backtest. Calculations live in src/ and follow the notebook."""
import altair as alt
import pandas as pd
import streamlit as st

from src.backtest import CATEGORIES, FREQUENCIES, run_strategy
from src.data import BENCHMARK, BENCHMARK_EW, load_data
from src.metrics import performance_table, wealth

NET, GROSS, SP, EW = 'Strategy (net)', 'Strategy (gross)', 'S&P 500 TR', 'S&P 500 EW (RSP)'
DEFAULTS = {**{f'share_{c}': 25 for c in CATEGORIES}, 'frequency': 'monthly', 'cost': 0.5, 'amount': 10_000}
PCT = {'Ann. average return', 'CAGR', 'Ann. volatility', 'Alpha (ann.)', 'Tracking error (ann.)', 'Max drawdown'}
REPO = 'https://github.com/marleenk03/Financial-Modeling-BQ'
METRICS = [  # (label, row in the performance table, plain-language explanation)
    ('Return per year', 'Ann. average return', 'The typical yearly gain, after trading costs.'),
    ('Volatility', 'Ann. volatility', 'How much the value swings from year to year. Higher means a bumpier ride.'),
    ('Biggest drop', 'Max drawdown', 'The largest fall from a previous high, e.g. in the 2008 crisis. It '
                                                 'is not the share of the amount you invested that you lost.'),
    ('Sharpe ratio', 'Sharpe ratio', 'Return above the risk-free rate per unit of volatility. Higher is better.'),
    ('Alpha per year', 'Alpha (ann.)', 'Extra return after adjusting for market risk. Positive means it beat what its '
                                       'market exposure would explain.'),
    ('Beta', 'Beta', 'How strongly the portfolio moves with the S&P 500: 1 means one for one, below 1 means less.'),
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


def fmt(row, v):
    if pd.isna(v):
        return '–'
    v = round(float(v), 10) + 0.0                       # no -0.00 for numerical zeros, as in the notebook
    return f'{v:.2%}' if row in PCT else f'{v:.2f}'


def reset():
    st.session_state.update(DEFAULTS)


with st.sidebar:
    st.header('Your settings')
    amount = st.number_input('Amount invested (USD)', 1_000, 10_000_000, step=1_000, key='amount')
    st.subheader('Share of your money per industry')
    shares = tuple(st.slider(f'{c} (%)', 0, 100, step=5, key=f'share_{c}') for c in CATEGORIES)
    total = sum(shares)
    if total == 100:
        st.caption('Total: 100% ✓')
    elif total:
        st.warning(f'Your shares add up to {total}%, so they are scaled to 100%: ' + ' · '.join(
            f'{c} {s / total:.0%}' for c, s in zip(CATEGORIES, shares) if s))
    st.subheader('Trading')
    frequency = st.radio('Bring the shares back to target', FREQUENCIES, key='frequency',
                         format_func=lambda f: {'monthly': 'Every month', 'quarterly': 'Every quarter',
                                                'annual': 'Once a year'}[f],
                         help='Prices move the shares away from your targets; rebalancing trades them back.')
    cost = st.slider('Trading costs (% of each trade)', 0.0, 1.0, step=0.05, format='%.2f%%', key='cost',
                     help='Broker fees and bid-ask spreads, charged on every purchase and sale.')
    st.button('Reset to prospectus settings', on_click=reset, width='stretch')

st.title('Extended Sin Stocks')
st.markdown('A portfolio of US tobacco, alcohol, gambling and defence stocks from the S&P 500, compared with the '
            'S&P 500. Choose your settings in the sidebar (on a phone: tap » at the top left) to see how this strategy '
            'would have done since 2007.')

try:
    data()
except FileNotFoundError:
    st.error('The data folder is missing. It is exported by the group notebook (Section 12).')
    st.stop()
if not total:
    st.warning('Give at least one industry a share above 0%.')
    st.stop()
cost_bps = round(cost * 100)
try:
    returns, perf, turnover = results(shares, frequency, cost_bps)
except ValueError as err:
    st.warning(f'This combination cannot be backtested: {err}.')
    st.stop()

s, b = perf[NET], perf[SP]
start, end = returns.index[0] - pd.DateOffset(months=1), returns.index[-1]
end_s, end_b = amount * s['Value of 1 at end'], amount * b['Value of 1 at end']
with st.container(border=True):
    st.markdown(f'**{amount:,.0f} USD invested from {start:%B %Y} to {end:%B %Y} would now be worth:**')
    c1, c2, c3 = st.columns(3)
    c1.metric('With this strategy', f'{end_s:,.0f} USD')
    c2.metric('With the S&P 500', f'{end_b:,.0f} USD')
    c3.metric('Difference', f'{end_s - end_b:+,.0f} USD', f'{end_s / end_b - 1:+.0%} vs the S&P 500')
    more = lambda row: 'higher' if s[row] > b[row] else 'lower'
    st.markdown(f'''
- **Ups and downs:** {"bigger" if s["Ann. volatility"] > b["Ann. volatility"] else "smaller"} than in the S&P 500
- **Biggest drop from a peak:** {"deeper" if s["Max drawdown"] > b["Max drawdown"] else "less deep"} than in the S&P 500
- **Return per unit of risk:** {more("Sharpe ratio")} than in the S&P 500
- **Extra return beyond market risk:** {"statistically proven" if abs(s["Alpha t-stat"]) >= 2 else "not statistically proven"}
''')

for col, (label, row, explanation) in zip(st.columns(len(METRICS)), METRICS):
    sign = '−' if row == 'Max drawdown' else ''
    col.metric(label, sign + fmt(row, s[row]), f'S&P 500: {sign}{fmt(row, b[row])}', delta_color='off', delta_arrow='off',
               help=explanation)

st.subheader(f'How {amount:,.0f} USD would have developed')
log_scale = st.toggle('Logarithmic scale', help='Shows percentage changes at the same size in every period.')
value = (amount * wealth(returns[[NET, SP, EW]])).rename(columns={NET: 'Strategy (after costs)', SP: 'S&P 500', EW: 'S&P 500 equal-weight'})
value = value.rename_axis('Month').reset_index().melt('Month', var_name='Portfolio', value_name='Value (USD)')
scale = (alt.Scale(type='log', domain=[value['Value (USD)'].min() * 0.9, value['Value (USD)'].max() * 1.1])
         if log_scale else alt.Scale(zero=False))
st.altair_chart(alt.Chart(value).mark_line().encode(
    x=alt.X('Month:T', title=None),
    y=alt.Y('Value (USD):Q', scale=scale, title='Value (USD)', axis=alt.Axis(format=',.0f')),
    color=alt.Color('Portfolio:N', sort=['Strategy (after costs)', 'S&P 500', 'S&P 500 equal-weight'],
                    legend=alt.Legend(orient='top', title=None), scale=alt.Scale(range=['#257de0', '#f47230', '#00b894'])),
    tooltip=['Portfolio', alt.Tooltip('Month:T', format='%b %Y'), alt.Tooltip('Value (USD):Q', format=',.0f')],
), width='stretch')

with st.expander('Details for experts'):
    st.dataframe(perf.apply(lambda c: pd.Series([fmt(r, v) for r, v in c.items()], index=c.index)), width='stretch')
    st.caption(f'Alpha, beta, tracking error and information ratio against the {SP}; beta is not annualized. '
               f'Alpha t-statistic {s["Alpha t-stat"]:.2f} (|t| ≥ 2 is significant at about 5%). Turnover '
               f'{turnover:.0%} a year, so trading costs reduce the return by {turnover * cost:.2f} percentage points '
               f'a year.')
    if (shares, frequency, cost_bps) == ((25, 25, 25, 25), 'monthly', 50):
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
- **Trading costs:** the chosen percentage of every purchase and sale; the initial purchase is free. No management
  fees or taxes.
- **Measures:** monthly log returns, annualized by 12 (average) and √12 (volatility). Sharpe ratio over the
  3-month T-bill (FRED). Alpha and beta from an OLS regression of excess returns on the {SP}'s excess returns.
- **Sample:** {returns.index[0]:%B %Y} to {returns.index[-1]:%B %Y}, monthly.
''')

st.caption(f'Historical simulation, not investment advice. Past performance does not predict future returns. '
           f'2270 Financial Modeling · Nova SBE · Moodle group BQ · [Source code]({REPO})')
