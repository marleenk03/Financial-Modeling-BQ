"""Allocation rule and backtest engine, copied from notebook Sections 3 and 4 (main rule only)."""
import numpy as np
import pandas as pd

CATEGORIES = ['Tobacco', 'Alcohol', 'Gambling', 'Defence']
FREQUENCIES = ['monthly', 'quarterly', 'annual']


def eligibility(category_at, returns, first_eligible):
    """Category of each stock that may be held from the next month on (NaN otherwise), notebook Section 3."""
    eligible = category_at.where(returns.reindex(index=category_at.index, columns=category_at.columns).notna())
    for t, first_month in first_eligible.items():
        if t in eligible.columns:
            eligible.loc[:pd.Timestamp(first_month) - pd.DateOffset(months=2), t] = np.nan
    return eligible


def target_weights(eligible, shares):
    """Each category gets its share of the capital, rescaled over the categories with an eligible stock (equal
    shares give the notebook's 1/k rule); 1/n within a category. Rows without any eligible stock are NaN."""
    counts = pd.DataFrame({c: (eligible == c).sum(axis=1) for c in CATEGORIES})
    active = pd.DataFrame({c: (counts[c] > 0) * shares.get(c, 0.0) for c in CATEGORIES})
    total = active.sum(axis=1)
    w = pd.DataFrame(0.0, index=eligible.index, columns=eligible.columns)
    for c in CATEGORIES:
        per_stock = (active[c] / total.where(total > 0)).div(counts[c].where(counts[c] > 0)).fillna(0)
        w = w + (eligible == c).astype(float).mul(per_stock, axis=0)
    w.loc[eligible.notna().sum(axis=1) == 0] = np.nan
    return w


def rebalancing_dates(months, frequency):
    """True at the month-ends on which the portfolio trades back to its targets."""
    rules = {'monthly': np.ones(len(months), dtype=bool),
             'quarterly': np.isin(months.month, [3, 6, 9, 12]),
             'annual': np.asarray(months.month == 12)}
    return pd.Series(rules[frequency], index=months)


def simulate(targets, simple_ret, schedule):
    """Weights drift with returns and are traded back to the targets on rebalancing dates."""
    T = targets.to_numpy()
    R = simple_ret[targets.columns].reindex(targets.index).to_numpy()
    trade = schedule.reindex(targets.index).to_numpy()
    R_p, turnover = np.full(len(T), np.nan), np.full(len(T), np.nan)
    w = None                                                  # not invested before the first decision
    for t in range(len(T)):
        if w is None:
            if not np.isnan(T[t]).all():                      # first decision: initial purchase, not charged
                w = T[t]
            continue
        if ((w > 0) & np.isnan(R[t])).any():
            raise ValueError(f'a held stock has no return in {targets.index[t]:%Y-%m}')
        r = np.nan_to_num(R[t])
        R_p[t] = w @ r
        drifted = w * (1 + r) / (1 + R_p[t])
        w = T[t] if trade[t] else drifted
        turnover[t] = np.abs(w - drifted).sum()
    return pd.Series(R_p, targets.index), pd.Series(turnover, targets.index)


def backtest(targets, hold_ret, cost, schedule):
    """Monthly log returns gross and net of cost x turnover, from the first holding month."""
    R_p, turnover = simulate(targets, hold_ret, schedule)
    out = pd.DataFrame({'r_gross': np.log1p(R_p), 'turnover': turnover})
    out['r_net'] = out['r_gross'] - cost * out['turnover']
    return out.loc[R_p.first_valid_index():]


def run_strategy(data, shares, frequency, cost):
    """Backtest of the main rule with the given capital share per category ({category: share}, 0 = excluded)."""
    shares = {c: float(v) for c, v in shares.items() if v > 0}
    if not shares or not set(shares) <= set(CATEGORIES) or frequency not in FREQUENCIES:
        raise ValueError('give at least one category a positive share and choose a valid rebalancing frequency')
    category_at = data['category_at'].where(data['category_at'].isin(list(shares)))
    targets = target_weights(eligibility(category_at, data['simple_ret'], data['first_eligible']), shares)
    first = targets.dropna(how='all').index[0]
    if targets.loc[first:].isna().all(axis=1).any():
        raise ValueError('the chosen categories have no eligible stock in some months')
    return backtest(targets, data['hold_ret'], cost, rebalancing_dates(targets.index, frequency))
