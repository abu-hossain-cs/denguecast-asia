"""Generated operating checks for the two warning contrasts. No file inputs."""

import numpy as np
from scipy.special import expit

from denguecast.bd32 import DATES, _fit_2025, benchmark_design


def replicate(seed, signal, districts=64):
    """Fit on 44 simulated issues. Evaluate on 44 fresh, undated synthetic issues."""
    if signal not in (0, 1):
        raise ValueError("Use null or positive scenario")
    rng = np.random.default_rng(seed)
    v = rng.uniform(1, 51, districts)
    f = rng.uniform(0.04, 0.58, (districts, 4))
    hidden = rng.normal(size=(districts, 4))
    lead = np.arange(4)

    def panel():
        shape = (44, districts, 4)
        margin = rng.uniform(0.03, 0.49, shape)
        p = np.where(rng.random(shape) < f, 1 - margin, margin)
        eta = (
            -2.1
            + 3.0 * margin
            + 0.12 * lead
            + 0.018 * (v[:, None] - 26)
            + 3.8 * (f - 0.31)
            + signal * hidden
        )
        wrong = rng.random(shape) < expit(eta)
        return p, (p >= 0.5) ^ wrong, wrong

    p, y, _ = panel()
    pairs, history, skipped = _fit_2025(DATES, p, y, v, f)
    if skipped:
        raise RuntimeError("Synthetic warning fit failed")
    new_p, _, error = panel()
    x = benchmark_design(new_p, v, f)
    b, a = pairs["RQ2"].predict(x, np.broadcast_to(history.final, error.shape))

    def loss(prob):
        # Balanced panel, equal weighting by issue, district and lead.
        assert np.isfinite(prob).all()
        return float(np.mean((prob - error) ** 2))

    return np.asarray([loss(b), loss(a), loss(history.final_peer), loss(history.final)])


def experiment(repeats=500, seed=32042):
    if repeats < 2:
        raise ValueError("Require repeated simulations")
    children = np.random.SeedSequence(seed).spawn(repeats)
    rows = []
    for signal in (0, 1):
        scores = np.stack([replicate(r, signal) for r in children])
        for offset, comparison in ((0, "incremental"), (2, "peer_only")):
            a, b = scores[:, offset + 1], scores[:, offset]
            delta = a - b
            se = float(delta.std(ddof=1) / np.sqrt(repeats))
            lo, hi = np.quantile(delta, [0.025, 0.975])
            rows.append(
                dict(
                    source="SYNTHETIC",
                    scenario="persistent_signal" if signal else "conditional_null",
                    contrast=comparison,
                    replicates=repeats,
                    seed=seed,
                    comparator=float(b.mean()),
                    candidate=float(a.mean()),
                    delta=float(delta.mean()),
                    mc_se=se,
                    mc_low=float(delta.mean() - 1.96 * se),
                    mc_high=float(delta.mean() + 1.96 * se),
                    rep_low=float(lo),
                    rep_high=float(hi),
                    negative_share=float((delta < 0).mean()),
                )
            )
    return rows
