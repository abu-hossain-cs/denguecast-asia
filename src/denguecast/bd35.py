"""Lagged, frozen error rates. No file access, model selection or forecasting."""

import numpy as np

from denguecast import bd32, bd33


def prior_rates(wrong, strength=8):
    e = bd32._unit(wrong, binary=True)
    if e.ndim != 3 or e.shape[1:] != (64, 4) or len(e) not in (43, 44):
        raise ValueError("Require the previous complete issue axis, retaining gaps")
    if strength not in (4, 8, 16):
        raise ValueError("Unknown shrinkage")
    n = np.isfinite(e).sum(axis=0)
    x = np.nansum(e, axis=0)
    peers = n.sum(0) - n
    ok = (n > 0) & (peers >= 8)
    m = np.where(ok, (x.sum(0) - x + 0.5) / (peers + 1), np.nan)
    r = (x + strength * m) / (n + strength)
    return r, m, bd33.history_term(r, m)


def fit(p, y, volume, fraction, previous, *, strength=8):
    """Fit only the decision-error regressions using a prior calendar."""
    if len(p) != 44 or len(previous) != 43:
        raise ValueError("Fit requires 43 preceding and 44 development origins")
    wrong = bd32.wrong_decision(p, y)
    r, _, term = prior_rates(previous, strength)
    design = bd32.benchmark_design(p, volume, fraction)
    h = np.broadcast_to(term, p.shape)
    raw = np.broadcast_to(r, p.shape)
    ok = np.isfinite(h + wrong) & np.isfinite(design).all(-1)
    x = design[ok]
    w = wrong[ok]
    if min((w == 0).sum(), (w == 1).sum()) < 30:
        raise ValueError("Insufficient wrong or correct decisions")
    final, peer, _ = prior_rates(wrong, strength)
    final.setflags(write=False)
    peer.setflags(write=False)
    return bd33.RQ2(
        bd32._logistic(x, w),
        bd32._logistic(np.column_stack([x, h[ok]]), w),
        bd32._logistic(np.column_stack([x, raw[ok]]), w),
        ok,
        final,
        peer,
    )
