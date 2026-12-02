"""pytest: the app reproduces notebook Table 2 with the default settings (needs data/), plus engine checks."""
import numpy as np
import pandas as pd
import pytest

from src.backtest import CATEGORIES, run_strategy
from src.data import BENCHMARK, DATA_DIR, load_data
from src.metrics import calendar_year_returns, drawdown, performance_table

needs_data = pytest.mark.skipif(not (DATA_DIR / 'meta.json').exists(), reason='data/ not exported yet')


def test_benchmark_against_itself():
    r = pd.Series(np.random.default_rng(0).normal(0.008, 0.04, 120), pd.date_range('2010-01-01', periods=120, freq='MS'))
    t = performance_table(pd.DataFrame({'b': r}), r * 0 + 0.001, r)['b']
    assert abs(t['Beta'] - 1) < 1e-12 and abs(t['Alpha (ann.)']) < 1e-12 and np.isnan(t['Information ratio'])


@needs_data
def test_defaults_reproduce_table2():
    d = load_data()
    bt = run_strategy(d, dict.fromkeys(CATEGORIES, 25), 'monthly', d['meta']['COST'])
    p, ref = bt.index, d['reference']
    returns = pd.DataFrame({ref.columns[0]: bt['r_net'], ref.columns[1]: bt['r_gross']})
    perf = performance_table(returns, d['rf'].loc[p], d['bench_log'][BENCHMARK].loc[p])
    assert np.allclose(perf, ref[perf.columns].loc[perf.index], atol=1e-8, equal_nan=True)


@needs_data
@pytest.mark.parametrize('frequency', ['monthly', 'quarterly', 'annual'])
def test_every_single_category_runs(frequency):
    d = load_data()
    for c in CATEGORIES:
        assert run_strategy(d, {c: 100}, frequency, 0.005)['r_net'].notna().all()


@needs_data
def test_shares_are_rescaled():
    d = load_data()
    a = run_strategy(d, {'Tobacco': 40, 'Alcohol': 20, 'Gambling': 0, 'Defence': 20}, 'monthly', 0.005)
    b = run_strategy(d, {'Tobacco': 50, 'Alcohol': 25, 'Defence': 25}, 'monthly', 0.005)
    assert np.allclose(a['r_net'], b['r_net'], atol=1e-12)


@needs_data
def test_app_runs_and_reproduces_table2():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file('../app.py', default_timeout=60).run()
    assert not at.exception and any('Identical to Table 2' in c.value for c in at.caption)


def test_drawdown_and_calendar_years_match_the_table():
    r = pd.Series(np.random.default_rng(1).normal(0.008, 0.05, 30), pd.date_range('2010-01-01', periods=30, freq='MS'))
    t = performance_table(pd.DataFrame({'p': r}), r * 0, r)['p']
    assert abs(drawdown(pd.DataFrame({'p': r}))['p'].max() - t['Max drawdown']) < 1e-12
    assert abs((1 + calendar_year_returns(r)).prod() - t['Value of 1 at end']) < 1e-12
