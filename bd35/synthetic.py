"""Fixed synthetic generator extended to three chronological panels."""

import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from scipy.special import expit

from denguecast.bd33_synthetic import GRID, REPEATS, SEED, control, summarize
from denguecast.bd35 import fit


def cycle(year):
    start = date(year, 1, 5 if year == 2024 else 3)
    days = [
        (start + timedelta(weeks=i) - date(year, 8, 15)).days
        for i in range(43 if year == 2024 else 44)
    ]
    return np.cos(np.array(days) * 2 * np.pi / 365.25)[:, None, None]


def replicate(seed, a, s):
    rng = np.random.default_rng(seed)
    v = rng.uniform(1, 51, 64)
    f = rng.uniform(0.04, 0.58, (64, 4))
    hidden = rng.normal(size=(64, 4))
    fixed = (
        -2.1 + 0.12 * np.arange(4) + 0.018 * (v[:, None] - 26) + 3.8 * (f - 0.31) + s * hidden
    )

    def panel(year):
        time = cycle(year)
        shape = (len(time), 64, 4)
        margin = rng.uniform(0.03, 0.49, shape)
        p = np.where(rng.random(shape) < f, 1 - margin, margin)
        w = rng.random(shape) < expit(fixed + 3 * margin + a * time)
        return p, (p >= 0.5) ^ w, w

    prior = panel(2024)[2]
    p, y, _ = panel(2025)
    model = fit(p, y, v, f, prior)
    fresh, _, wrong = panel(2025)
    pred = model.predict(fresh, v, f)
    if not model.included.all() or not np.isfinite(pred).all():
        raise RuntimeError("Incomplete simulation")
    return [np.mean((q - wrong) ** 2) for q in pred]


def verify(rows):
    seen = set()
    for row in rows:
        key = (float(row["amplitude"]), float(row["signal"]))
        if (
            key in seen
            or key not in GRID
            or row["source"] != "SYNTHETIC"
            or int(row["seed"]) != SEED
            or int(row["repeats"]) != REPEATS
        ):
            raise PermissionError("Invalid controls")
        seen.add(key)
        for term in ("mh", "raw"):
            x, y, d, lo, hi = [
                float(row[c]) for c in ("m0", term, term + "_delta", term + "_lo", term + "_hi")
            ]
            if not (
                0 <= x <= 1
                and 0 <= y <= 1
                and -1 <= lo <= d <= hi <= 1
                and abs(y - x - d) < 1e-10
                and abs(lo + hi - 2 * d) < 1e-10
            ):
                raise PermissionError("Inconsistent scores")
        if row["primary"] != "PASS" or not control(
            key[1], float(row["mh_lo"]), float(row["mh_hi"])
        ):
            raise PermissionError("Synthetic check failed")
    if seen != set(GRID):
        raise PermissionError("Incomplete seasonal controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    out = parser.parse_args().output
    rows = []
    with out.open("x", newline="") as f:
        for a, s in GRID:
            seeds = np.random.SeedSequence(SEED).spawn(REPEATS)
            result = summarize(a, s, np.array([replicate(k, a, s) for k in seeds]))
            if not rows:
                writer = csv.DictWriter(f, fieldnames=list(result), lineterminator="\n")
                writer.writeheader()
            rows.append(result)
            writer.writerow(result)
            f.flush()
            print(
                a,
                s,
                result["primary"],
                result["mh_delta"],
                result["mh_lo"],
                result["mh_hi"],
                flush=True,
            )
            if result["primary"] != "PASS":
                raise RuntimeError("STOP")
    verify(rows)
