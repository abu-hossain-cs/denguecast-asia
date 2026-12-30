"""Calendar bootstrap and signed standardised history coefficients, no forecast fits."""

import numpy as np
from scipy.stats import rankdata

from denguecast import bd32, bd33, bd35


def indices(k=8):
    """Independent years. Reuse the scheduled length-44 primary draws on the later axis."""
    rng = np.random.default_rng(42)

    def one(n):
        starts = rng.integers(0, n, (5000, (n + k - 1) // k, 1))
        return ((starts + np.arange(k)) % n).reshape(5000, -1)[:, :n]

    current = one(44)
    return one(43), current, one(44)


def counts(z, n):
    return np.eye(n)[z].sum(1)


def bounds(x):
    v = x[np.isfinite(x)]
    if len(v) < 4750 or np.ptp(v) < 1e-12:
        return np.nan, np.nan, len(v)
    return *np.quantile(v, [0.025, 0.975]), len(v)


def resample_rates(e, order):
    n, d, h = e.shape
    if d != 64 or h != 4:
        raise ValueError("Calendar shape")
    weights = counts(order, n)
    trials = (weights @ np.isfinite(e).reshape(n, -1)).reshape(-1, d, h)
    wrong = (weights @ np.nan_to_num(e).reshape(n, -1)).reshape(-1, d, h)
    peer = trials.sum(1, keepdims=True) - trials
    m = (wrong.sum(1, keepdims=True) - wrong + 0.5) / (peer + 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        raw = wrong / trials
    ok = (trials > 0) & (peer >= 8)
    r = np.where(ok, (wrong + 8 * m) / (trials + 8), np.nan)
    return raw, r, bd33.history_term(r, np.where(ok, m, np.nan))


def rho(a, b):
    """Rows are draws. A draw cannot silently lose a required district."""
    if a.shape != b.shape:
        raise ValueError("Unmatched ranks")
    x = rankdata(a, axis=-1, method="average")
    y = rankdata(b, axis=-1, method="average")
    x -= x.mean(-1, keepdims=True)
    y -= y.mean(-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.sum(x * y, axis=-1) / np.sqrt(np.sum(x * x, axis=-1) * np.sum(y * y, axis=-1))


def rank_summary(before, after, k=8):
    i, j, alt = indices(k)
    first = i if len(before) == 43 else alt
    a = resample_rates(before, first)
    b = resample_rates(after, j)
    rows = []
    for j, label in enumerate(["observed", "pooled"]):
        for h in range(4):
            keep = (np.isfinite(before[:, :, h]).sum(0) >= 25) & (
                np.isfinite(after[:, :, h]).sum(0) >= 25
            )
            if keep.sum() < 3:
                point, lo, hi, num = np.nan, np.nan, np.nan, 0
            else:

                def rates(e, j=j, h=h, keep=keep):
                    if j:
                        return bd35.prior_rates(e)[0][keep, h]
                    return np.nanmean(e[:, keep, h], 0)

                point = rho(rates(before), rates(after))
                lo, hi, num = bounds(rho(a[j][:, keep, h], b[j][:, keep, h]))
            rows.append(
                dict(
                    rate=label,
                    lead=h + 1,
                    block=k,
                    districts=keep.sum(),
                    rho=point,
                    lower=lo,
                    upper=hi,
                    valid=num,
                )
            )
    return rows


def weighted_coef(x, y, weights):
    """Exact multiplicities, refitting the scaler, C=1 and unpenalised intercept."""
    if min(weights @ y, weights @ (1 - y)) < 30 or not np.isfinite(x[weights > 0]).all():
        return np.nan
    rows = np.repeat(np.arange(len(y)), weights.astype(int))
    return bd32._logistic(x[rows], y[rows]).steps[-1][1].coef_[0, -1]


def coefficient_bootstrap(first, p, ev, v, f):
    seq, now, _ = indices()
    draws = counts(now, 44)
    rb = resample_rates(first, seq)[2]
    term = bd35.prior_rates(first)[2]
    common = bd32.benchmark_design(p, v, f)
    wrong = bd32.wrong_decision(p, ev)
    t, d, h = np.where(np.isfinite(wrong) & np.isfinite(common).all(-1) & np.isfinite(term))
    ix = (t, d, h)
    y = wrong[ix]
    x = np.column_stack((common[ix], term[d, h]))
    initial = weighted_coef(x, y, np.ones(len(x), dtype=int))
    check = bd32._logistic(x, y).steps[-1][1].coef_[0, -1]
    if abs(initial - check) > 1e-5:
        raise ArithmeticError("Coefficient check")
    samples = np.empty((5000, 2))
    for b, wt in enumerate(draws):
        x[:, -1] = term[d, h]
        samples[b, 0] = weighted_coef(x, y, wt[t])
        if (b + 1) % 500 == 0:
            print(b + 1, "paired coefficient draws", flush=True)
        x[:, -1] = rb[b, d, h]
        samples[b, 1] = weighted_coef(x, y, wt[t])
    result = []
    for j, mode in enumerate(["fixed_prior", "both_years"]):
        low, high, num = bounds(samples[:, j])
        result.append(
            dict(method=mode, beta=check, lower=low, upper=high, valid=num, draws=len(samples))
        )
    return result, samples
