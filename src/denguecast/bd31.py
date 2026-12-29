"""Protocol-v3.1 scoring and design diagnostics. No outcome loader or estimator fitting."""

import numpy as np
from scipy.stats import norm

from denguecast.evaluate.scores import Q, exceed, repair, wis


def count_array(x):
    a = np.asarray(x, dtype=float)
    if not np.isfinite(a).all() or (a < 0).any() or (a != np.floor(a)).any():
        raise ValueError("Require complete nonnegative counts")
    return a


def fixed_cut(complete, percentile=75):
    a = count_array(complete)
    if a.ndim != 1 or a.size < 52 or percentile not in (75, 90):
        raise ValueError("Require a supported reference and P75 or P90")
    return max(4, int(np.quantile(a, percentile / 100, method="higher")))


def surge_cut(past):
    """Largest integer below the inclusive surge boundary for strict exceedance."""
    a = count_array(past)
    if not a.ndim or a.shape[-1] != 4:
        raise ValueError("Four available calendar weeks")
    return np.maximum(10, np.ceil(3 * a.sum(axis=-1) / 8)).astype(int) - 1


def score(y, predicted, cut):
    y = count_array(y)
    q, crossed = repair(predicted)
    primary = wis(np.log1p(y), np.log1p(q))
    raw = wis(y, q)
    return dict(
        log_wis=primary["wis"],
        raw_wis=raw["wis"],
        prob=exceed(q, cut),
        coverage90=raw["coverage90"],
        coverage50=raw["coverage50"],
        crossed=crossed,
    )


def benchmark_centre(name, lags, seasonal=None):
    a = count_array(lags)
    if not a.ndim or a.shape[-1] != 4:
        raise ValueError("Latest first, four lags")
    if name == "persistence":
        return a[..., 0]
    if name == "mean4":
        return a.mean(axis=-1)
    if name == "seasonal":
        s = count_array(seasonal)
        if s.shape != a.shape[:-1]:
            raise ValueError("Unmatched season")
        return s
    raise ValueError("Unknown reference")


def benchmark(centres, observed, previous_centres):
    """Pass only mature previous comparisons from the appropriate residual pool."""
    y = count_array(observed)
    prev = np.asarray(previous_centres, float)
    new = np.atleast_1d(np.asarray(centres, float))
    if (
        y.shape != prev.shape
        or prev.ndim != 1
        or new.ndim != 1
        or len(y) < 30
        or not np.isfinite(prev).all()
        or not np.isfinite(new).all()
        or (prev < 0).any()
        or (new < 0).any()
    ):
        raise ValueError("Invalid error pool")
    residual = np.log1p(y) - np.log1p(prev)
    q = np.log1p(new[:, None]) + np.quantile(residual, Q)
    return repair(np.expm1(np.maximum(0, q)))[0]


def block_indices(n, draws=5000, seed=42, length=8):
    if length not in (4, 8, 12) or n < length * 5 or draws <= 0:
        raise ValueError("Require at least five time blocks")
    starts = np.random.default_rng(seed).integers(0, n, (draws, (n + length - 1) // length, 1))
    return ((starts + np.arange(length)) % n).reshape(draws, -1)[:, :n]


def paired(candidate, reference, indices):
    """Loss cube axes are scheduled Friday, district, lead. Preserve paired masks."""
    a, b = np.asarray(candidate, float), np.asarray(reference, float)
    if (
        a.ndim != 3
        or a.shape != b.shape
        or a.shape[-1] != 4
        or any(np.isinf(x).any() or (x < 0).any() for x in (a, b))
    ):
        raise ValueError("Expected nonnegative paired loss cubes")
    ix = np.asarray(indices)
    if (
        ix.ndim != 2
        or ix.shape[1] != len(a)
        or not np.issubdtype(ix.dtype, np.integer)
        or ix.size == 0
        or (ix < 0).any()
        or (ix >= len(a)).any()
    ):
        raise ValueError("Invalid origin draws")
    use = np.isfinite(a) & np.isfinite(b)
    support = use.sum(axis=0)
    keep = support >= 25
    if not keep.any(axis=0).all():
        raise ValueError("Lead without supported districts")

    def avg(x, use):
        v = np.where(use, x, 0).sum(axis=-3)
        n = use.sum(axis=-3)
        m = np.divide(v, n, out=np.full_like(v, np.nan), where=n > 0)
        return (np.where(keep, m, 0).sum(axis=-2) / keep.sum(axis=0)).mean(axis=-1)

    ca, cb = avg(a, use), avg(b, use)
    samples = []
    for start in range(0, len(ix), 32):
        r = ix[start : start + 32]
        samples.append(np.column_stack([avg(x[r], use[r]) for x in (a, b)]))
    c, d = np.concatenate(samples).T

    def ci(x):
        v = x[np.isfinite(x)]
        if len(v) < 0.95 * len(x) or np.ptp(v) < 1e-12:
            return None
        return tuple(np.quantile(v, [0.025, 0.975]))

    ratio = ca / cb if cb > 0 else None
    rdraw = np.divide(c, d, out=np.full_like(c, np.nan), where=d > 0)
    return dict(
        difference=ca - cb,
        ratio=ratio,
        interval=ci(c - d),
        ratio_ci=ci(rdraw) if ratio is not None else None,
        paired=support,
        eligible=keep,
    )


def choose_weather(log_with, log_without, brier_with, brier_without, indices):
    a, b, c, d = [
        np.asarray(x, float) for x in (log_with, log_without, brier_with, brier_without)
    ]
    if len({x.shape for x in (a, b, c, d)}) != 1 or a.ndim != 3 or a.shape[-1] != 4:
        raise ValueError("Unmatched cubes")
    if any(np.isinf(x).any() or (x < 0).any() for x in [a, b, c, d]) or any(
        (x > 1).any() for x in [c, d]
    ):
        raise ValueError("Invalid scores")
    base = np.isfinite(b) & np.isfinite(d)
    use = base & np.isfinite(a) & np.isfinite(c)
    den = base.sum(axis=(0, 1))
    if (den == 0).any() or (use.sum(axis=(0, 1)) < 0.90 * den).any():
        return False
    if not (use.sum(axis=0) >= 25).any(axis=0).all():
        return False
    log = paired(np.where(use, a, np.nan), np.where(use, b, np.nan), indices)
    br = paired(np.where(use, c, np.nan), np.where(use, d, np.nan), indices)
    return bool(
        log["ratio"] is not None
        and log["ratio"] <= 0.98
        and log["ratio_ci"] is not None
        and log["ratio_ci"][1] < 1
        and br["difference"] <= 0
    )


def wilson(numer, denom):
    if denom == 0:
        return None
    if not 0 <= numer <= denom:
        raise ValueError("Invalid proportion")
    z = norm.ppf(0.975)
    p = numer / denom
    half = z * np.sqrt(p * (1 - p) / denom + z * z / (4 * denom * denom))
    centre = p + z * z / (2 * denom)
    return tuple(
        np.clip(
            [(centre - half) / (1 + z * z / denom), (centre + half) / (1 + z * z / denom)], 0, 1
        )
    )


def alert_intervals(y, alert, indices):
    """Sensitivity and false discovery share. NaNs keep missing slots on the calendar."""
    y, a = np.asarray(y, float), np.asarray(alert, float)
    ix = np.asarray(indices)
    if (
        y.ndim != 1
        or a.shape != y.shape
        or ix.ndim != 2
        or ix.shape[1] != len(y)
        or ix.size == 0
        or not np.issubdtype(ix.dtype, np.integer)
        or (ix < 0).any()
        or (ix >= len(y)).any()
        or any(not np.isin(x[~np.isnan(x)], [0, 1]).all() for x in [a, y])
    ):
        raise ValueError("Binary paired series and calendar draws required")
    ok = np.isfinite(y) & np.isfinite(a)

    def rate(num, den):
        x, m = int(num.sum()), int(den.sum())
        n = den[ix].sum(axis=1)
        draws = num[ix].sum(axis=1)
        vals = draws[n > 0] / n[n > 0]
        ci = None
        if ok.sum() >= 25 and len(vals) >= 0.95 * len(ix) and np.ptp(vals) > 0:
            ci = tuple(np.quantile(vals, [0.025, 0.975]))
        return dict(
            num=x,
            den=m,
            value=x / m if m else None,
            wilson=wilson(x, m),
            block=ci,
            valid_draws=len(vals),
        )

    return dict(
        sensitivity=rate(ok & (y == 1) & (a == 1), ok & (y == 1)),
        false_share=rate(ok & (y == 0) & (a == 1), ok & (a == 1)),
        false_positive_rate=rate(ok & (y == 0) & (a == 1), ok & (y == 0)),
    )


def grade_diagnostic(event, prob, covered, prior=0.25, volume=True):
    """Candidate rule for synthetic diagnostics. Never issue an actual grade."""
    y, p, c = [np.asarray(x, float) for x in (event, prob, covered)]
    if (
        y.shape != p.shape
        or y.shape != c.shape
        or y.ndim not in (1, 2)
        or not np.isin(y, [0, 1]).all()
        or not np.isin(c, [0, 1]).all()
        or not ((p >= 0) & (p <= 1)).all()
        or not 0 <= prior <= 1
    ):
        raise ValueError("Require aligned complete binary indicators and probabilities")
    yes = p >= 0.5
    ev = y.sum(axis=-1)
    alarms = yes.sum(axis=-1)
    hit = (y * yes).sum(axis=-1)
    sensitivity = hit / np.maximum(ev, 1)
    false = (alarms - hit) / np.maximum(alarms, 1)
    ref = ((y - prior) ** 2).mean(axis=-1)
    brier = ((y - p) ** 2).mean(axis=-1)
    coverage = c.mean(axis=-1)
    valid = (
        volume
        & (y.shape[-1] >= 25)
        & (ev >= 8)
        & (y.shape[-1] - ev >= 8)
        & (alarms >= 3)
        & (ref > 0)
    )
    a = valid & (brier < ref) & (coverage >= 0.80) & (sensitivity >= 0.70) & (false <= 0.30)
    b = valid & (brier <= ref) & (coverage >= 0.75) & (sensitivity >= 0.50) & (false <= 0.50)
    return np.where(a, "A", np.where(b, "B", "withhold"))


def pooled_rate(success, trials, strength=8):
    """Proposed fixed shrinkage, one conditional metric and one lead at a time."""
    x, n = count_array(success), count_array(trials)
    if n.ndim != 1 or x.shape != n.shape or (x > n).any() or strength not in (4, 8, 16):
        raise ValueError("Require one valid pair per district")
    peers = n.sum() - n
    anchor = (x.sum() - x + 0.5) / (peers + 1)
    return np.where((n > 0) & (peers >= 8), (x + strength * anchor) / (n + strength), np.nan)


def reliability(event, alert, dates, lead, *, volume, released=None, strength=8):
    """One 2025 origin calendar per lead. Missing/late pairs retain their slots."""
    from datetime import date, datetime, time, timedelta
    from zoneinfo import ZoneInfo

    zone = ZoneInfo("Asia/Dhaka")
    freeze = datetime(2026, 1, 2, 7, tzinfo=zone)
    calendar = [date(2025, 1, 3) + timedelta(weeks=i) for i in range(44)]
    if list(dates) != calendar or lead not in (1, 2, 3, 4):
        raise ValueError("Unmatched or protected calendar")
    y, a = np.asarray(event, float), np.asarray(alert, float)
    support = np.asarray(volume)
    if (
        y.ndim != 2
        or y.shape != a.shape
        or len(y) != len(dates)
        or support.shape != (y.shape[1],)
        or support.dtype != bool
        or any(not np.isin(x[~np.isnan(x)], [0, 1]).all() for x in [y, a])
    ):
        raise ValueError("One binary pair per origin and district")
    ok = np.isfinite(y) & np.isfinite(a)
    if released is not None and np.shape(released) != y.shape:
        raise ValueError("Release grid")
    for i, d in enumerate(calendar):
        mature = datetime.combine(d + timedelta(days=7 * lead + 29), time(), tzinfo=zone)
        if mature >= freeze:
            ok[i] = False
        if released is not None:
            for j, stamp in enumerate(released[i]):
                if stamp is None or stamp.tzinfo is None or not stamp < freeze:
                    ok[i, j] = False
    n = ok.sum(axis=0)
    ev = ((y == 1) & ok).sum(axis=0)
    alarms = ((a == 1) & ok).sum(axis=0)
    hits = ((a == 1) & (y == 1) & ok).sum(axis=0)
    errors = ((a != y) & ok).sum(axis=0)
    sens = pooled_rate(hits, ev, strength)
    share = pooled_rate(alarms - hits, alarms, strength)
    rate = pooled_rate(errors, n, strength)
    peer = (errors.sum() - errors + 0.5) / (n.sum() - n + 1)
    eligible = (
        support
        & (ev >= 8)
        & (n - ev >= 8)
        & (alarms >= 3)
        & (n >= 25)
        & np.isfinite(rate)
        & np.isfinite(share)
        & np.isfinite(sens)
    )
    # With both outcome classes present any constant prior has positive Brier.
    return dict(
        n=n,
        events=ev,
        alerts=alarms,
        sensitivity=sens,
        false_share=share,
        false_positive_rate=pooled_rate(alarms - hits, n - ev, strength),
        error=rate,
        peer_error=np.where(np.isfinite(rate), peer, np.nan),
        retain=eligible & (sens >= 0.50) & (share <= 0.50),
        strict=eligible & (sens >= 0.70) & (share <= 0.30),
    )
