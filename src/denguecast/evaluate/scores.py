"""Count quantiles, strictly thresholded warnings and matched-date uncertainty."""

from datetime import timedelta

import numpy as np

from denguecast.origins import DAY, month_end

Q = np.array([0.01, 0.025, *[j / 100 for j in range(5, 100, 5)], 0.975, 0.99])
A = 2 * Q[:11]


def repair(q):
    x = np.array(q, dtype=float)
    if x.ndim != 2 or x.shape[1] != len(Q) or not np.isfinite(x).all():
        raise ValueError("Expected finite 23-quantile rows")
    return np.maximum(0, np.sort(x, axis=1)), np.any(np.diff(x, axis=1) < 0, axis=1)


def wis(y, q):
    y = np.asarray(y, dtype=float)
    q = np.asarray(q, dtype=float)
    if (
        y.ndim != 1
        or q.shape != (len(y), 23)
        or np.any(np.diff(q) < 0)
        or (q < 0).any()
        or ((y < 0).any() or not np.isfinite(y).all() or not np.isfinite(q).all())
    ):
        raise ValueError("Invalid count or interval")
    lo, hi = q[:, :11], q[:, 22:11:-1]
    width = hi - lo
    m = q[:, 11]
    dispersion = (width * Q[:11]).sum(1) / 11.5
    under = (np.maximum(y[:, None] - hi, 0).sum(1) + 0.5 * np.maximum(y - m, 0)) / 11.5
    over = (np.maximum(lo - y[:, None], 0).sum(1) + 0.5 * np.maximum(m - y, 0)) / 11.5
    out = {
        "wis": dispersion + under + over,
        "dispersion": dispersion,
        "under": under,
        "over": over,
        "mae": abs(m - y),
    }
    for level, i in ((50, 6), (90, 2)):
        out[f"coverage{level}"] = (lo[:, i] <= y) & (y <= hi[:, i])
        out[f"width{level}"] = width[:, i]
    return out


def exceed(q, threshold):
    """Length of the part of the piecewise-linear quantile function strictly above t."""
    x = np.asarray(q, float)
    t = np.broadcast_to(np.asarray(threshold, float), (len(x),))
    if (
        x.shape != (len(x), 23)
        or (np.diff(x) < 0).any()
        or not (np.isfinite(x).all() and np.isfinite(t).all())
    ):
        raise ValueError("Invalid quantiles")
    idx = (x <= t[:, None]).sum(1)
    i = idx.clip(1, 22)
    r = np.arange(len(x))
    delta = x[r, i] - x[r, i - 1]
    frac = np.divide(t - x[r, i - 1], delta, out=np.zeros_like(t), where=delta > 0)
    return np.where(
        idx == 0, 1.0, np.where(idx == 23, 0.0, 1 - Q[i - 1] - frac * (Q[i] - Q[i - 1]))
    )


def ratio(a, b):
    return float(a / b) if b else None


def alert_metrics(y, t, p):
    p = np.asarray(p, float)
    if not len(p) or not np.all((p >= 0) & (p <= 1)):
        raise ValueError("Invalid probabilities")
    y, t = np.asarray(y, float), np.asarray(t, float)
    if (
        p.ndim != 1
        or y.shape != p.shape
        or t.shape not in ((), p.shape)
        or not np.isfinite(y).all()
        or not np.isfinite(t).all()
        or (y < 0).any()
    ):
        raise ValueError("Expected one valid observation and threshold per forecast")
    event = y > t
    alert = p >= 0.5
    false = (alert & ~event).sum()
    bins = []
    for j in range(5):
        use = np.minimum(4, (p * 5).astype(int)) == j
        bins.append(
            (
                int(use.sum()),
                float(p[use].mean()) if use.any() else None,
                float(event[use].mean()) if use.any() else None,
            )
        )
    return dict(
        brier=float(((event - p) ** 2).mean()),
        n=len(p),
        events=int(event.sum()),
        sensitivity=ratio((alert & event).sum(), event.sum()),
        fpr=ratio(false, (~event).sum()),
        false_alert_share=ratio(false, alert.sum()),
        reliability=bins,
    )


def adjacent(a, b, unit):
    return a + timedelta(days=7) == b if unit == "week" else month_end(a.year, a.month + 1) == b


def episodes(df):
    if df.duplicated(["area", "end", "lead"]).any() or df.unit.nunique() != 1:
        raise ValueError("Expected one model and frequency")
    n = 0
    advances = []
    for _, g in df.groupby("area"):
        prev = None
        for r in g[g.lead == 1].sort_values("end").itertuples():
            if not r.y > r.threshold:
                prev = None
                continue
            if prev is None or not adjacent(prev, r.end, r.unit):
                n += 1
                start = r.end - 6 * DAY if r.unit == "week" else r.end.replace(day=1)
                hits = g[(g.end == r.end) & (g.p >= 0.5) & (g.issue < start)]
                if len(hits):
                    advances.append((start - min(hits.issue)).days)
            prev = r.end
    return dict(
        episodes=n,
        missed=n - len(advances),
        descriptive=n < 10,
        median_advance_days=float(np.median(advances)) if advances else None,
    )


def blocks(dates, unit, *, draws=2000, seed=42, years=(2023, 2024)):
    """Return positions of resampled dates. Use one shared draw for every paired series."""
    if years not in ((2023, 2024), (2026,), (2027,)) or unit not in ("week", "month"):
        raise ValueError("Unsupported split")
    if list(dates) != sorted(set(dates)) or set(d.year for d in dates) != set(years):
        raise ValueError("Incomplete folds or nonunique date axis")
    length = {"week": 8, "month": 2}[unit]
    rng = np.random.default_rng(seed)
    chunks = []
    for year in years:
        ids = np.array([i for i, d in enumerate(dates) if d.year == year])
        gaps = [
            i
            for i in range(1, len(ids))
            if not adjacent(dates[ids[i - 1]], dates[ids[i]], unit)
        ]
        runs = np.split(ids, gaps)
        if sum(len(x) // length for x in runs) < 5:
            raise ValueError("Fewer than five blocks")
        for run in runs:
            n = len(run)
            start = rng.integers(n, size=(draws, (n + length - 1) // length, 1))
            chunks.append(run[((start + np.arange(length)) % n).reshape(draws, -1)[:, :n]])
    return np.concatenate(chunks, axis=1)


def paired(scores, unit, **kw):
    """Paired ratio of means and difference. Suppress unsupported or unstable intervals."""
    if scores[["candidate", "reference"]].isna().any().any():
        raise ValueError("Missing pair")
    dates = scores.groupby("end")[["candidate", "reference"]].sum().sort_index()
    if len(dates.drop_duplicates()) < 2:
        return {"suppressed": "constant pairs"}
    try:
        idx = blocks(dates.index, unit, **kw)
    except ValueError as e:
        return {"suppressed": str(e)}
    vals = dates.to_numpy()[idx]
    counts = scores.groupby("end").size().to_numpy()[idx]
    if not np.isfinite(vals).all() or np.any(vals < 0):
        return {"suppressed": "invalid scores"}
    ratios, diffs = [], []
    for year in sorted({d.year for d in dates.index}):
        take = np.array([d.year == year for d in dates.index])
        total = vals[:, take].sum(1)
        if (total[:, 1] <= 0).any():
            return {"suppressed": "zero reference"}
        ratios.append(total[:, 0] / total[:, 1])
        diffs.append((total[:, 0] - total[:, 1]) / counts[:, take].sum(1))

    def interval(a):
        return np.quantile(np.mean(a, axis=0), [0.025, 0.975]).tolist()

    return {"relative": interval(ratios), "difference": interval(diffs)}


def weekly_summary(frame, **kw):
    """Give the four Malaysian leads and validation years equal weight in paired draws."""
    cols = ["candidate", "reference"]
    if (
        set(frame.lead) != {1, 2, 4, 8}
        or set(frame.country) != {"MY"}
        or set(frame.unit) != {"week"}
        or frame.duplicated(["area", "end", "lead"]).any()
    ):
        raise ValueError("Expected paired Malaysian state-weeks and all four horizons")
    if not np.isfinite(frame[cols]).all().all() or (frame[cols] < 0).any().any():
        raise ValueError("Invalid scores")
    series = frame.groupby(["end", "lead"])[cols].sum().unstack()
    if series.isna().any().any():
        return {"suppressed": "incomplete lead calendar"}
    if any(len(g[cols].drop_duplicates()) < 2 for _, g in frame.groupby("lead")):
        return {"suppressed": "constant pairs"}
    try:
        draws = blocks(series.index, "week", **kw)
    except ValueError as e:
        return {"suppressed": str(e)}
    estimates = []
    simulations = []
    years = np.asarray([t.year for t in series.index])
    for year in sorted(set(years)):
        idx = years == year
        point = series.to_numpy()[idx].sum(0)
        sampled = series.to_numpy()[draws[:, idx]].sum(1)
        if (point[4:] <= 0).any() or (sampled[:, 4:] <= 0).any():
            return {"suppressed": "zero reference"}
        estimates.append(point[:4] / point[4:])
        simulations.append(sampled[:, :4] / sampled[:, 4:])
    values = np.mean(simulations, axis=(0, 2))
    return {
        "relative": float(np.mean(estimates)),
        "interval": np.quantile(values, [0.025, 0.975]).tolist(),
    }
