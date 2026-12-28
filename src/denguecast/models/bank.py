"""Synthetic-only training kernels. No case loader, forecast release or real-fit switch."""

import os
import subprocess
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import nbinom

from denguecast.evaluate.scores import Q, repair
from denguecast.features.asof import VARIABLES, fictional

GLM = list(product((1, 2), (2, 4)))
DLNM = list(product((3, 4), (2, 3)))
TREE = list(product((7, 15), (0.03, 0.07), (150, 300), (20, 50)))
WEATHER = [f"{v}_g{i}" for v in VARIABLES for i in range(1, 4)]


def safe(train, test, *, transfer=False):
    fictional(train)
    fictional(test)
    if (
        train.mature.max() >= test.issue.min()
        or train.end.max().isoformat() > "2024-07-31"
        or train.unit.nunique() != 1
        or test.unit.nunique() != 1
        or train.lead.nunique() != 1
        or test.lead.nunique() != 1
        or train.lead.iloc[0] != test.lead.iloc[0]
        or train.unit.iloc[0] != test.unit.iloc[0]
        or (not transfer and not set(test.area) <= set(train.area))
    ):
        raise PermissionError("Unsafe training split or unknown area")


def nb_quantiles(mu, size):
    mean = np.asarray(mu).reshape(-1, 1)
    if not np.isfinite(mean).all() or (mean <= 0).any() or not 0 < size < np.inf:
        raise ValueError("Invalid dispersion or mean")
    return repair(nbinom.ppf(Q[None, :], size, size / (size + mean)))[0]


def design(train, test, *, weather=True, transfer=False, lags=4, harmonics=2, tree=False):
    safe(train, test, transfer=transfer)
    cols = [f"{'rate' if transfer else 'case'}{i}" for i in range(1, lags + 1)]
    cols += [f"{s}{h}" for h in range(1, harmonics + 1) for s in ("sin", "cos")]
    if tree:
        cols += ["case_age"] + ([] if transfer else ["mean2", "mean4"])
    if weather:
        cols += WEATHER + ["weather_age"] if tree else WEATHER

    def convert(frame):
        out = frame[cols].astype(float).copy()
        if not transfer:
            for n, key in enumerate(sorted(set(train.area))[1:]):
                out[f"area{n}"] = (frame.area == key).astype(float)
        if not np.isfinite(out.to_numpy()).all():
            raise ValueError("Nonfinite feature")
        return out

    return convert(train), convert(test)


def glm(train, test, spec=GLM[0], weather=True):
    x, z = design(train, test, weather=weather, harmonics=spec[0], lags=spec[1])
    x, z = sm.add_constant(x, has_constant="add"), sm.add_constant(z, has_constant="add")
    y = train.y.to_numpy()
    alpha = 0.1
    for _ in range(15):
        fit = sm.GLM(y, x, family=sm.families.NegativeBinomial(alpha=alpha)).fit(maxiter=150)
        if not fit.converged:
            raise ValueError("GLM convergence")
        mu = fit.fittedvalues.to_numpy()
        new = max(1e-6, (((y - mu) ** 2 - mu).sum() / np.dot(mu, mu)))
        if abs(new - alpha) < 1e-6:
            break
        alpha = new
    return nb_quantiles(fit.predict(z), 1 / alpha)


def dlnm(train, test, out, spec=DLNM[0], *, weather=True):
    safe(train, test)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    panel = pd.concat(
        [train.assign(training=1), test.assign(training=0, y=np.nan)], ignore_index=True
    )
    if not weather:
        # Never send weather, weather age or a weather-derived basis to the ablation.
        panel = panel[
            ["dataset", "training", "area", "case1", "case2", "case3", "case4", "phase", "y"]
        ]
    panel.to_csv(out / "panel.csv", index=False)
    last = 12 if train.unit.iloc[0] == "week" else 3
    subprocess.run(
        [
            "Rscript",
            "--vanilla",
            str(Path(__file__).with_name("dlnm.R")),
            str(out),
            str(spec[0]),
            str(spec[1]),
            str(last),
            "weather" if weather else "matched",
        ],
        check=True,
        env={**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"},
    )
    p = pd.read_csv(out / "prediction.csv")
    if len(p) != len(test):
        raise ValueError("Missing DLNM rows")
    return nb_quantiles(p.mu, p["size"].iloc[0])


@dataclass
class Trees:
    models: list
    training: pd.DataFrame
    held: pd.DataFrame
    transfer: bool

    def predict(self, x=None):
        x = self.held if x is None else x
        return np.column_stack([m.predict(x, num_threads=1) for m in self.models])


def lightgbm(train, test, spec=TREE[0], *, weather=True, transfer=False, rounds=None):
    x, z = design(train, test, weather=weather, tree=True, transfer=transfer)
    leaves, rate, trees, minimum = spec
    y = np.log1p(1e5 * train.y / train.population) if transfer else train.y
    params = dict(
        objective="quantile",
        num_leaves=leaves,
        learning_rate=rate,
        min_data_in_leaf=minimum,
        lambda_l2=1,
        feature_fraction=1,
        bagging_fraction=1,
        seed=42,
        num_threads=1,
        deterministic=True,
        force_col_wise=True,
        verbosity=-1,
    )
    data = lgb.Dataset(x, label=y, free_raw_data=False)
    models = [
        lgb.train(dict(params, alpha=float(q)), data, num_boost_round=rounds or trees)
        for q in Q
    ]
    return Trees(models, x, z, transfer)


def ensemble(*members):
    if len(members) != 3 or len({x.shape for x in members}) != 1:
        raise ValueError("All three members on identical rows required")
    return repair(np.mean(members, axis=0))[0]
