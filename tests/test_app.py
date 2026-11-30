"""pytest: the app reproduces notebook Table 2 with the default settings (needs data/), plus engine checks."""
import numpy as np
import pandas as pd
import pytest

from src.backtest import CATEGORIES, run_strategy
from src.data import BENCHMARK, DATA_DIR, load_data
from src.metrics import performance_table

needs_data = pytest.mark.skipif(not (DATA_DIR / 'meta.json').exists(), reason='data/ not exported yet')


def test_benchmark_against_itself():
    r = pd.Series(np.random.default_rng(0).normal(0.008, 0.04, 120), pd.date_range('2010-01-01', periods=120, freq='MS'))
    t = performance_table(pd.DataFrame({'b': r}), r * 0 + 0.001, r)['b']
    assert abs(t['Beta'] - 1) < 1e-12 and abs(t['Alpha (ann.)']) < 1e-12 and np.isnan(t['Information ratio'])


@needs_data
def test_defaults_reproduce_table2():
    d = load_data()
    bt = run_strategy(d, CATEGORIES, 'monthly', d['meta']['COST'])
    p, ref = bt.index, d['reference']
    returns = pd.DataFrame({ref.columns[0]: bt['r_net'], ref.columns[1]: bt['r_gross']})
    perf = performance_table(returns, d['rf'].loc[p], d['bench_log'][BENCHMARK].loc[p])
    assert np.allclose(perf, ref[perf.columns].loc[perf.index], atol=1e-8, equal_nan=True)


@needs_data
@pytest.mark.parametrize('frequency', ['monthly', 'quarterly', 'annual'])
def test_every_single_category_runs(frequency):
    d = load_data()
    for c in CATEGORIES:
        assert run_strategy(d, [c], frequency, 0.005)['r_net'].notna().all()
