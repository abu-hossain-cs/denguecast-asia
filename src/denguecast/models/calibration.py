"""Use only mature 2025 pairs from the day before the issue, capped in March 2026."""

from datetime import date

import numpy as np

from denguecast.evaluate.scores import A
from denguecast.features.asof import fictional
from denguecast.origins import DAY


def allowed(frame, issue):
    fictional(frame)
    cutoff = min(issue - DAY, date(2026, 3, 31))
    return np.asarray(
        [
            (end.year == 2025 and mat == end + 90 * DAY and mat <= cutoff)
            for end, mat in zip(frame.end, frame.mature, strict=True)
        ]
    )


def conformal(data, previous, forecast, issue, coverage90):
    use = allowed(data, issue)
    y = data.y.to_numpy()[use]
    prev = previous[use]
    out = forecast.astype(float).copy()
    if not 0 <= coverage90 <= 1:
        raise ValueError("Unknown validation coverage")
    if coverage90 >= 0.8:
        return out, ()
    missing = []
    for j in reversed(range(11)):
        k = 22 - j
        rank = int(np.ceil((len(y) + 1) * (1 - A[j])))
        if rank > len(y):
            missing.append(round(1 - A[j], 3))
        else:
            excess = np.maximum(0, np.maximum(prev[:, j] - y, y - prev[:, k]))
            add = np.partition(excess, rank - 1)[rank - 1]
            out[:, j] -= add
            out[:, k] += add
        out[:, j] = np.clip(out[:, j], 0, out[:, j + 1])
        out[:, k] = np.maximum(out[:, k], out[:, k - 1])
    return out, tuple(missing)


def affine(data, logpred, issue):
    use = allowed(data, issue)
    x = logpred[use, 11]
    if len(x) < 20 or np.ptp(x) < 1e-10:
        return None
    y = np.log1p(1e5 * data.y.to_numpy()[use] / data.population.to_numpy()[use])
    slope = max(0.0, np.dot(x - x.mean(), y - y.mean()) / np.dot(x - x.mean(), x - x.mean()))
    return float(y.mean() - slope * x.mean()), float(slope)
