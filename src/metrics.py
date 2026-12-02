"""Performance measures for monthly log returns, copied from notebook Section 5."""
import numpy as np
import pandas as pd


def wealth(r):
    """Value of 1 invested: 1 at the end of the month before the first return."""
    start = r.index[0] - pd.DateOffset(months=1)
    return pd.concat([pd.DataFrame(1.0, index=[start], columns=r.columns), np.exp(r.cumsum())])


def drawdown(r):
    """Fall of the value of 1 from its previous peak, as a positive fraction (notebook Section 5.3)."""
    value = wealth(r)
    return 1 - value / value.cummax()


def calendar_year_returns(r):
    """Simple return per calendar year from monthly log returns (notebook Section 8.3)."""
    return np.expm1(r.groupby(r.index.year).sum())


def capm(r, rf, rb):
    """OLS of monthly excess returns on benchmark excess returns: alpha (monthly), beta, t-stat of alpha."""
    y, x = r - rf, rb - rf
    n = len(y)
    beta = y.cov(x) / x.var()
    alpha = y.mean() - beta * x.mean()
    s = np.sqrt(((y - alpha - beta * x) ** 2).sum() / (n - 2))
    se_alpha = s * np.sqrt(1 / n + x.mean() ** 2 / ((x - x.mean()) ** 2).sum())
    return alpha, beta, (alpha / se_alpha if s > 1e-10 else np.nan)


def performance_table(returns, rf, rb, periods=12):
    """One column per portfolio: annualized measures as defined in the prospectus; beta is not annualized."""
    rows = {}
    for name, r in returns.items():
        alpha, beta, t_alpha = capm(r, rf, rb)
        ex, active = r - rf, r - rb
        te = active.std()
        value = np.exp(r.cumsum())
        rows[name] = {
            'Ann. average return':   periods * r.mean(),
            'CAGR':                  np.exp(periods * r.mean()) - 1,
            'Ann. volatility':       np.sqrt(periods) * r.std(),
            'Sharpe ratio':          np.sqrt(periods) * ex.mean() / ex.std(),
            'Alpha (ann.)':          periods * alpha,
            'Alpha t-stat':          t_alpha,
            'Beta':                  beta,
            'Tracking error (ann.)': np.sqrt(periods) * te,
            'Information ratio':     np.sqrt(periods) * active.mean() / te if te > 1e-10 else np.nan,
            'Max drawdown':          (1 - value / np.maximum(value.cummax(), 1)).max(),
            'Value of 1 at end':     value.iloc[-1],
        }
    return pd.DataFrame(rows)
