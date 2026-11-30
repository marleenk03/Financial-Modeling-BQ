"""Reads the files that notebook Section 12 exports to app_data.zip."""
import json
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / 'data'
BENCHMARK, BENCHMARK_EW = '^SP500TR', 'RSP'


def _csv(name, folder):
    return pd.read_csv(folder / name, index_col=0, parse_dates=True)


def load_data(folder=DATA_DIR):
    """Returns, benchmark and risk-free series, the main rule's categories and the notebook's reference table."""
    meta = json.loads((folder / 'meta.json').read_text())
    return {
        'simple_ret':     _csv('simple_ret.csv', folder),
        'hold_ret':       _csv('hold_ret.csv', folder),
        'bench_log':      _csv('bench_log.csv', folder)[[BENCHMARK, BENCHMARK_EW]],
        'rf':             _csv('rf.csv', folder).iloc[:, 0],
        'category_at':    _csv('category_Main_rule.csv', folder),
        'reference':      pd.read_csv(folder / 'reference_table2.csv', index_col=0),
        'first_eligible': meta['FIRST_ELIGIBLE'],
        'delisted':       meta['DELISTED'],
        'meta':           meta,
    }
