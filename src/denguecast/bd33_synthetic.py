"""Seasonal operating check with v3.2 common random numbers. No observed inputs."""

from concurrent.futures import ProcessPoolExecutor
from datetime import date
from itertools import product

import numpy as np
from scipy.special import expit

from denguecast.bd32 import DATES
from denguecast.bd33 import _fit_2025

AMPLITUDES = (0.0, 0.25, 0.5, 1.0)
SIGNALS = (0.0, 0.3, 1.0)
SEED = 32042
REPEATS = 500
GRID = tuple(product(AMPLITUDES, SIGNALS))
BASE = {0.0: (0.1761382153, 0.1761529966), 1.0: (0.1903088869, 0.1663803320)}


def calendar_effect(amplitude):
    if amplitude not in AMPLITUDES:
        raise ValueError("Unplanned calendar amplitude")
    offset = np.array([(d - date(2025, 8, 15)).days for d in DATES])
    return amplitude * np.cos(2 * np.pi * offset / 365.25)[:, None, None]


def replicate(seed, amplitude, signal):
    if signal not in SIGNALS:
        raise ValueError("Unplanned district signal")
    cycle = calendar_effect(amplitude)
    rng = np.random.default_rng(seed)
    v = rng.uniform(1, 51, 64)
    f = rng.uniform(0.04, 0.58, (64, 4))
    hidden = rng.normal(size=(64, 4))
    lead = np.arange(4)

    def panel():
        shape = (44, 64, 4)
        margin = rng.uniform(0.03, 0.49, shape)
        p = np.where(rng.random(shape) < f, 1 - margin, margin)
        eta = (
            -2.1
            + 3.0 * margin
            + 0.12 * lead
            + 0.018 * (v[:, None] - 26)
            + 3.8 * (f - 0.31)
            + signal * hidden
            + cycle
        )
        wrong = rng.random(shape) < expit(eta)
        return p, (p >= 0.5) ^ wrong, wrong

    p, y, _ = panel()
    pairs, _, skipped, flow = _fit_2025(DATES, p, y, v, f)
    if skipped or sum(row["rows"] for row in flow) != pairs["RQ2"].included.sum():
        raise RuntimeError("Invalid generated RQ2 fit or support")
    fresh, _, wrong = panel()
    pred = pairs["RQ2"].predict(fresh, v, f)
    if not np.isfinite(pred).all():
        raise RuntimeError("Incomplete synthetic evaluation")
    return np.array([np.mean((q - wrong) ** 2) for q in pred])


def interval(values):
    se = values.std(ddof=1) / np.sqrt(len(values))
    avg = values.mean()
    return float(avg), float(avg - 1.96 * se), float(avg + 1.96 * se)


def control(signal, lo, hi):
    if signal == 0:
        return lo > -0.0005 and 0 <= hi < 0.0005
    return hi < 0


def summarize(amplitude, signal, scores):
    m0, centered, raw = np.asarray(scores).T
    out = dict(
        source="SYNTHETIC",
        amplitude=amplitude,
        signal=signal,
        repeats=len(m0),
        seed=SEED,
        m0=float(m0.mean()),
    )
    for name, values in (("raw", raw), ("mh", centered)):
        out[name] = float(values.mean())
        change = values - m0
        out[name + "_delta"], out[name + "_lo"], out[name + "_hi"] = interval(change)
        out[name + "_wins"] = float(np.mean(change < 0))
    out["mh_minus_raw"], out["paired_lo"], out["paired_hi"] = interval(centered - raw)
    out["primary"] = "PASS" if control(signal, out["mh_lo"], out["mh_hi"]) else "STOP"
    return out


def _one_cell(args):
    a, s, repeats = args
    seeds = np.random.SeedSequence(SEED).spawn(repeats)
    scores = np.stack([replicate(seed, a, s) for seed in seeds])
    return summarize(a, s, scores)


def experiment(repeats=REPEATS, workers=1):
    if repeats < 2 or workers < 1:
        raise ValueError("Require at least two replicates and a positive worker count")
    jobs = [(a, s, repeats) for a, s in GRID]
    if workers == 1:
        return list(map(_one_cell, jobs))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(_one_cell, jobs))


def verify_grid(rows):
    """Fail closed. The raw sensitivity is never allowed to replace MH."""
    try:
        _validate(rows)
    except (TypeError, ValueError, KeyError, OverflowError):
        raise PermissionError("Unreadable seasonal controls") from None


def _validate(rows):
    seen = set()
    for row in rows:
        a, s = float(row["amplitude"]), float(row["signal"])
        if (a, s) not in GRID or (a, s) in seen or row["source"] != "SYNTHETIC":
            raise PermissionError("Unexpected or duplicated scenario")
        seen.add((a, s))
        if int(row["repeats"]) != REPEATS or int(row["seed"]) != SEED:
            raise PermissionError("Unplanned seed or replicate count")
        for key in ("raw", "mh"):
            q, m, lo, hi, d, w = [
                float(row[c])
                for c in (key, "m0", key + "_lo", key + "_hi", key + "_delta", key + "_wins")
            ]
            if not (
                0 <= q <= 1
                and 0 <= m <= 1
                and 0 <= w <= 1
                and -1 <= lo <= d <= hi <= 1
                and abs(q - m - d) < 1e-9
                and abs(lo + hi - 2 * d) < 1e-9
            ):
                raise PermissionError("Invalid seasonal summary")
        if not control(s, float(row["mh_lo"]), float(row["mh_hi"])) or row["primary"] != "PASS":
            raise PermissionError("Seasonal expectation failed")
        if (
            a == 0
            and s in BASE
            and not np.allclose(
                [float(row["m0"]), float(row["raw"])], BASE[s], atol=1e-9, rtol=0
            )
        ):
            raise PermissionError("v3.2 zero-amplitude reference mismatch")
        diff = float(row["mh_minus_raw"])
        if not (
            float(row["paired_lo"]) <= diff <= float(row["paired_hi"])
            and abs(diff - float(row["mh"]) + float(row["raw"])) < 1e-9
        ):
            raise PermissionError("Unmatched raw comparison")
    if seen != set(GRID):
        raise PermissionError("Missing seasonal scenario")
