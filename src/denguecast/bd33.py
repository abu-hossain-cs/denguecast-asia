"""Protocol v3.3. Change only the RQ2 history term. No outcome file loader."""

from dataclasses import dataclass

import numpy as np
from scipy.special import logit
from sklearn.exceptions import ConvergenceWarning

from denguecast import bd32 as prior
from denguecast.bd32_gate import require_review

CLIP = 0.001


def history_term(r, m):
    """Local minus peer log odds at one common cutoff. Missing stays missing."""
    r, m = prior._unit(r), prior._unit(m)
    if r.shape != m.shape:
        raise ValueError("Unpaired district and peer rates")
    return logit(np.clip(r, CLIP, 1 - CLIP)) - logit(np.clip(m, CLIP, 1 - CLIP))


def block_flow(err, h, design):
    """Audit each scheduled block even when local history is absent."""
    z = history_term(h.crossfit, h.peer)
    if err.shape != z.shape or design.shape != (*z.shape, len(prior.COLUMNS)):
        raise ValueError("Misaligned RQ2 panels")
    rows = []
    for first in range(0, len(prior.DATES), prior.BLOCK):
        for j in range(4):
            sl = np.s_[first : first + prior.BLOCK, :, j]
            valid = h.valid[sl]
            history = np.isfinite(z[sl])
            common = np.isfinite(design[sl]).all(axis=-1)
            eligible = valid & history & common
            rows.append(
                dict(
                    block=1 + first // prior.BLOCK,
                    start=prior.DATES[first].isoformat(),
                    last=prior.DATES[first + prior.BLOCK - 1].isoformat(),
                    lead=j + 1,
                    scheduled=valid.size,
                    unavailable=int((~valid).sum()),
                    without_history=int((valid & ~history).sum()),
                    missing_m0=int((valid & history & ~common).sum()),
                    rows=int(eligible.sum()),
                    wrong=int(err[sl][eligible].sum()),
                    correct=int((err[sl][eligible] == 0).sum()),
                )
            )
    return rows


@dataclass(frozen=True)
class RQ2:
    benchmark: object
    mh: object
    raw_sensitivity: object
    included: np.ndarray
    final_r: np.ndarray
    final_m: np.ndarray

    def predict(self, p, volume, fraction):
        """Fixed 2025 r and m for a new unlabeled panel, with no updating."""
        x = prior.benchmark_design(p, volume, fraction)
        if x.shape[1:3] != self.final_r.shape:
            raise ValueError("District or lead mismatch")
        z = history_term(self.final_r, self.final_m)
        delta = np.broadcast_to(z, x.shape[:-1])
        raw = np.broadcast_to(self.final_r, x.shape[:-1])
        ok = np.isfinite(x).all(axis=-1) & np.isfinite(delta)
        preds = [np.full(delta.shape, np.nan) for _ in range(3)]
        if ok.any():
            data = x[ok]
            preds[0][ok] = self.benchmark.predict_proba(data)[:, 1]
            preds[1][ok] = self.mh.predict_proba(np.column_stack((data, delta[ok])))[:, 1]
            if self.raw_sensitivity is not None:
                preds[2][ok] = self.raw_sensitivity.predict_proba(
                    np.column_stack((data, raw[ok]))
                )[:, 1]
        return tuple(preds)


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
    """Delegate the v3.2 benchmark, history, sensitivity and RQ3 to frozen code."""
    if tuple(dates) != prior.DATES:
        raise PermissionError("Require the original 2025 issue calendar")
    pairs, h, skipped = prior._fit_2025(
        prior.DATES,
        p,
        events,
        volume,
        fraction,
        instability=instability,
        usable_refits=usable_refits,
        receipts=receipts,
        maturity=maturity,
        strength=strength,
    )
    e = prior.wrong_decision(p, events)
    x = prior.benchmark_design(p, volume, fraction)
    z = history_term(h.crossfit, h.peer)
    keep = h.valid & np.isfinite(x).all(axis=-1) & np.isfinite(z)
    old = pairs.pop("RQ2", None)
    raw_problem = skipped.pop("RQ2", None)
    if old is not None and not np.array_equal(keep, old.included):
        raise ValueError("Raw and centred RQ2 require identical rows")
    if raw_problem is not None:
        skipped["raw_sensitivity"] = raw_problem
    y = e[keep]
    if min((y == 0).sum(), (y == 1).sum()) < 30:
        skipped["RQ2"] = "Require at least 30 errors and 30 correct decisions"
    else:
        try:
            m0 = old.benchmark if old is not None else prior._logistic(x[keep], y)
            mh = prior._logistic(np.column_stack((x[keep], z[keep])), y)
            frozen_r, frozen_m = h.final.copy(), h.final_peer.copy()
            frozen_r.setflags(write=False)
            frozen_m.setflags(write=False)
            pairs["RQ2"] = RQ2(
                m0, mh, None if old is None else old.augmented, keep, frozen_r, frozen_m
            )
        except (ValueError, ConvergenceWarning) as exc:
            skipped["RQ2"] = str(exc)
    return pairs, h, skipped, block_flow(e, h, x)


def development_warnings(review, selection, dates, panel_factory, *, controls):
    """Two independent checks precede the panel factory. Never import a future panel."""
    from denguecast.bd33_synthetic import verify_grid

    verify_grid(controls)
    require_review(review, selection)
    if tuple(dates) != prior.DATES:
        raise PermissionError("No other fit calendar")
    return _fit_2025(prior.DATES, **panel_factory())
