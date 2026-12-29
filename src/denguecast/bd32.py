"""Incremental warning contrasts. No outcome reader, forecasting job or publishing path.

All issue cubes use the full 44 x districts x 4 schedule, including unavailable weeks.
Only an adjudicated worksheet can enter the development wrapper. Diagnostics call the
same statistic on generated arrays. No later-year outcome argument is accepted.
"""

import warnings
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from denguecast.bd31 import pooled_rate
from denguecast.bd32_gate import require_review

DHAKA = ZoneInfo("Asia/Dhaka")
DATES = tuple(date(2025, 1, 3) + timedelta(weeks=i) for i in range(44))
FREEZE = datetime(2026, 1, 2, 7, tzinfo=DHAKA)  # boundary only
BLOCK = 4
COLUMNS = ("implied_error", "lead2", "lead3", "lead4", "volume", "training_fraction")
ADD = {"RQ2": "pooled_error", "RQ3": "instability"}


def _unit(x, *, binary=False):
    a = np.asarray(x, dtype=float)
    observed = a[~np.isnan(a)]
    if (
        (observed < 0).any()
        or (observed > 1).any()
        or (binary and not np.isin(observed, [0, 1]).all())
    ):
        raise ValueError("Invalid probability or event")
    return a


def _cube(p):
    p = _unit(p)
    if p.ndim != 3 or p.shape[-1] != 4 or p.shape[1] < 2:
        raise ValueError("Require district panel with four ordered leads")
    return p


def wrong_decision(probabilities, events):
    p, y = _cube(probabilities), _unit(events, binary=True)
    if p.shape != y.shape:
        raise ValueError("Unmatched outcome panel")
    return np.where(np.isfinite(p + y), (p >= 0.50) != y, np.nan)


def benchmark_design(probabilities, volume, training_fraction):
    """The two district covariates are frozen before the relevant forecast vintage."""
    p = _cube(probabilities)
    v, f = np.asarray(volume, dtype=float), _unit(training_fraction)
    if v.shape != (p.shape[1],) or f.shape != p.shape[1:]:
        raise ValueError("Require frozen district means and district by lead event fractions")
    if np.isinf(v).any() or (v < 0).any():
        raise ValueError("Invalid volume")
    lead = np.arange(1, 5)
    return np.stack(
        np.broadcast_arrays(
            np.minimum(p, 1 - p), lead == 2, lead == 3, lead == 4, v[:, None], f
        ),
        axis=-1,
    )


def _ready(shape, receipts=None, maturity=28):
    if maturity not in (28, 90):
        raise ValueError("Unsupported maturity")
    # Unix seconds for zoned times. None within a provided receipt grid is unavailable.
    t = np.array(
        [
            [
                datetime.combine(
                    d + timedelta(days=7 * h + maturity + 1), time(), tzinfo=DHAKA
                ).timestamp()
                for h in range(1, 5)
            ]
            for d in DATES
        ]
    )
    ready = np.broadcast_to(t[:, None, :], shape).copy()
    if receipts is not None:
        stamped = np.asarray(receipts, object)
        if stamped.shape != shape:
            raise ValueError("Receipt grid mismatch")
        for idx, val in np.ndenumerate(stamped):
            if val is None:
                ready[idx] = np.inf
            elif not isinstance(val, datetime) or val.utcoffset() is None:
                raise ValueError("Require zoned release times")
            else:
                ready[idx] = max(ready[idx], val.timestamp())
    return ready


@dataclass(frozen=True)
class History:
    crossfit: np.ndarray
    peer: np.ndarray
    final: np.ndarray
    final_peer: np.ndarray
    valid: np.ndarray


def _anchor(errors, ready, cutoff, strength):
    known = (ready < cutoff.timestamp()) & np.isfinite(errors)
    n = known.sum(axis=0)
    x = np.where(known, errors, 0).sum(axis=0)
    r = np.column_stack([pooled_rate(x[:, h], n[:, h], strength) for h in range(4)])
    m = (x.sum(axis=0) - x + 0.5) / (n.sum(axis=0) - n + 1)
    return r, np.where(np.isfinite(r), m, np.nan)


def history(dates, errors, *, receipts=None, maturity=28, strength=8):
    """Expanding, strictly past-only four-Friday folds. No gap compression."""
    if tuple(dates) != DATES:
        raise PermissionError("Only the 2025 development calendar is allowed")
    e = _unit(errors, binary=True)
    if e.ndim != 3 or e.shape[0] != len(DATES) or e.shape[2] != 4 or e.shape[1] < 2:
        raise ValueError("Require full calendar, districts and leads")
    ready = _ready(e.shape, receipts, maturity)
    r, m = np.full_like(e, np.nan), np.full_like(e, np.nan)
    for k in range(0, len(DATES), BLOCK):
        cutoff = datetime.combine(DATES[k], time(7), tzinfo=DHAKA)
        # Slice both district and peer contributions before this entire block.
        r[k : k + BLOCK], m[k : k + BLOCK] = _anchor(e[:k], ready[:k], cutoff, strength)
    final, final_peer = _anchor(e, ready, FREEZE, strength)
    return History(r, m, final, final_peer, (ready < FREEZE.timestamp()) & np.isfinite(e))


def _logistic(x, y):
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        return make_pipeline(
            StandardScaler(),
            LogisticRegression(alpha=1.0, solver="lbfgs", max_iter=1000, tol=1e-8),
        ).fit(x, y)


@dataclass(frozen=True)
class Pair:
    question: str
    benchmark: object
    augmented: object
    included: np.ndarray
    n_errors: int

    def predict(self, design, addition):
        """Return probabilities on identical rows. This interface takes no outcomes."""
        x, z = np.asarray(design, float), _unit(addition)
        if x.shape != (*z.shape, len(COLUMNS)) or np.isinf(x).any():
            raise ValueError("Unmatched warning features")
        ok = np.isfinite(x).all(axis=-1) & np.isfinite(z)
        a, b = np.full_like(z, np.nan), np.full_like(z, np.nan)
        if ok.any():
            a[ok] = self.benchmark.predict_proba(x[ok])[:, 1]
            b[ok] = self.augmented.predict_proba(np.column_stack((x[ok], z[ok])))[:, 1]
        return a, b


def _fit_pair(question, design, addition, errors, valid):
    if question not in ADD:
        raise ValueError("Unknown contrast")
    z = _unit(addition)
    if z.shape != errors.shape or design.shape != (*z.shape, len(COLUMNS)):
        raise ValueError("Unmatched training panels")
    keep = valid & np.isfinite(design).all(axis=-1) & np.isfinite(z)
    x, y = design[keep], errors[keep]
    if min((y == 0).sum(), (y == 1).sum()) < 30:
        raise ValueError("Require at least 30 errors and 30 correct decisions")
    return Pair(
        question,
        _logistic(x, y),
        _logistic(np.column_stack((x, z[keep])), y),
        keep,
        int(y.sum()),
    )


def _fit_2025(
    dates,
    p,
    events,
    volume,
    fraction,
    *,
    instability=None,
    usable_refits=None,
    receipts=None,
    maturity=28,
    strength=8,
):
    if tuple(dates) != DATES:
        raise PermissionError("No other fit calendar")
    e = wrong_decision(p, events)
    h = history(DATES, e, receipts=receipts, maturity=maturity, strength=strength)
    x = benchmark_design(p, volume, fraction)
    pairs = {}
    skipped = {}
    additions = {"RQ2": h.crossfit}
    if (instability is None) != (usable_refits is None):
        raise ValueError("Provide instability together with refit counts")
    if instability is not None:
        z = _unit(instability)
        n = np.asarray(usable_refits, float)
        if (
            z.shape != e.shape
            or n.shape != e.shape
            or not np.isfinite(n).all()
            or (n < 0).any()
            or (n > 20).any()
            or (np.floor(n) != n).any()
        ):
            raise ValueError("Invalid refit count or instability grid")
        additions["RQ3"] = np.where(n >= 16, z, np.nan)
    for key, add in additions.items():
        try:
            pairs[key] = _fit_pair(key, x, add, e, h.valid)
        except (ValueError, ConvergenceWarning) as exc:
            skipped[key] = str(exc)
    return pairs, h, skipped


def development_warnings(review, selection, dates, panel_factory):
    """Check author sign-off before invoking a 2025 panel provider. No automatic execution."""
    require_review(review, selection)
    if tuple(dates) != DATES:
        raise PermissionError("No other fit calendar")
    return _fit_2025(DATES, **panel_factory())


def training_summaries(fridays, weekly, training_events, *, receipts=None, maturity=28):
    """Mature pre-2025 summaries for M0.

    The first dimension is *target* Friday. Excluded base training rows must be
    NaN per district and lead. The weekly mean uses all mature complete weeks.
    """
    fridays = tuple(fridays)
    if (
        not fridays
        or any(not 2022 <= d.year <= 2024 or d.weekday() != 4 for d in fridays)
        or tuple(sorted(set(fridays))) != fridays
    ):
        raise PermissionError("Require ordered, unique pre-2025 target Fridays")
    if maturity not in (28, 90):
        raise ValueError("Unsupported maturity")
    w = np.asarray(weekly, dtype=float)
    events = _unit(training_events, binary=True)
    if w.ndim != 2 or len(w) != len(fridays) or events.shape != (*w.shape, 4):
        raise ValueError("Require district weeks and four training masks")
    if np.isinf(w).any() or (w < 0).any() or (w[np.isfinite(w)] % 1 != 0).any():
        raise ValueError("Invalid weekly value")
    before = datetime.combine(DATES[0], time(7), tzinfo=DHAKA)
    use = np.isfinite(w)
    if receipts is not None and np.shape(receipts) != w.shape:
        raise ValueError("Bad timing grid")
    for i, d in enumerate(fridays):
        if datetime.combine(d + timedelta(days=maturity + 1), time(), tzinfo=DHAKA) >= before:
            use[i] = False
        if receipts is not None:
            for j, t in enumerate(receipts[i]):
                if t is None:
                    use[i, j] = False
                elif not isinstance(t, datetime) or t.utcoffset() is None:
                    raise ValueError("Require localised release information")
                elif t >= before:
                    use[i, j] = False

    def average(values, mask):
        n = mask.sum(axis=0)
        return np.divide(
            np.where(mask, values, 0).sum(axis=0), n, out=np.full(n.shape, np.nan), where=n > 0
        )

    return average(w, use), average(events, use[..., None] & np.isfinite(events))


def error_contrast(candidate, benchmark, wrong, draws):
    """Paired wrong-decision Brier difference under the unchanged section 8 rule."""
    from denguecast.bd31 import paired

    a, b, y = _cube(candidate), _cube(benchmark), _unit(wrong, binary=True)
    if a.shape != b.shape or a.shape != y.shape:
        raise ValueError("Unmatched decisions")
    return paired((a - y) ** 2, (b - y) ** 2, draws)
