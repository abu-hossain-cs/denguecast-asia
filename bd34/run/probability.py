"""Grouped Shapley explanations of development ensemble event probabilities."""

import json
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd
from forecast import D, Q, data, exceed, nb_design, nb_quantiles, read, repair, require
from patsy import build_design_matrices
from scipy.special import betaincinv
from stability import groups, setup


class Predict:
    """Deduplicate whole-group coalitions. Cache NB design terms, not model outputs."""

    def __init__(self, loc, x, z):
        self.x = pd.concat([x, z], ignore_index=True)
        self.groups = groups(x)
        require(
            list(self.groups) == ["History", "Season", "Area"], "Unexpected selected columns"
        )
        self.bg = len(x)
        self.ids = np.empty((len(self.x), 3), np.int32)
        self.first = []
        self.cols = []
        for j, cols in enumerate(self.groups.values()):
            self.cols.append(np.array([x.columns.get_loc(c) for c in cols]))
            _, ix, inv = np.unique(
                self.x[cols].values, axis=0, return_inverse=True, return_index=True
            )
            self.ids[:, j] = inv
            self.first.append(ix)
        self.X = self.x.values
        self.models = [lgb.Booster(model_file=str(loc / f"tree{i}.txt")) for i in range(23)]
        self.nb = []
        for name, spec in json.loads((loc / "nb.json").read_text()).items():
            m = nb_design(x, name == "gam")
            mat = np.asarray(build_design_matrices([m.design_info], self.x)[0])
            coeff = np.array(spec["beta"])
            base = coeff[0]
            effects = []
            for sel, ix in zip(self.cols, self.first, strict=True):
                ids = [
                    i
                    for i, key in enumerate(m.columns)
                    if any(
                        key == x.columns[u] or key.startswith("cr(" + x.columns[u] + ",")
                        for u in sel
                    )
                ]
                effects.append(mat[ix][:, ids] @ coeff[ids])
            eta = base + sum(v[self.ids[:, k]] for k, v in enumerate(effects))
            require(np.allclose(eta, mat @ coeff, atol=1e-8, rtol=0), "NB term cache")
            size = 1 / spec["alpha"]
            # Invert the same discrete CDF over integer k to cache the mean at each jump.
            grid = betaincinv(size, 1 + np.arange(10001)[:, None], Q)
            edges = size * (1 - grid) / grid
            self.nb.append((base, effects, size, edges.T.copy()))
        self.stride = np.array(
            [len(self.first[1]) * len(self.first[2]), len(self.first[2]), 1], dtype=np.int64
        )

    def quantiles(self, ids):
        raw = np.zeros((len(ids), self.X.shape[1]))
        for k, (cols, ix) in enumerate(zip(self.cols, self.first, strict=True)):
            raw[:, cols] = self.X[ix[ids[:, k]]][:, cols]
        pred = np.stack([model.predict(raw, num_threads=1) for model in self.models], axis=1)
        median = pred[:, 11].copy()
        total = repair(pred)[0]
        for base, effects, size, edges in self.nb:
            mu = np.exp(base + sum(e[ids[:, k]] for k, e in enumerate(effects)))
            q = np.column_stack([np.searchsorted(c, mu) for c in edges]).astype(float)
            high = q[:, -1] > 10000
            if high.any():
                q[high] = nb_quantiles(mu[high], size)
            ix = np.linspace(0, len(q) - 1, min(16, len(q)), dtype=int)
            require(
                np.array_equal(q[ix], nb_quantiles(mu[ix], size)), "NB quantile cross-check"
            )
            total += q
        return total / 3, median

    def apply(self, pairs, threshold):
        shape = pairs.shape[:-1]
        c = self.ids
        keys = sum(c[pairs[..., j], j] * self.stride[j] for j in range(3))
        unique, inv = np.unique(keys, return_inverse=True)
        inv = inv.ravel()
        decoded = np.column_stack(
            [(unique // v) % len(ind) for v, ind in zip(self.stride, self.first, strict=True)]
        )
        batch = [self.quantiles(decoded[i : i + 25000]) for i in range(0, len(unique), 25000)]
        q = np.concatenate([a for a, b in batch])
        med = np.concatenate([b for a, b in batch])
        t = np.broadcast_to(threshold, shape).ravel()
        vals = np.concatenate(
            [exceed(q[inv[i : i + 50000]], t[i : i + 50000]) for i in range(0, len(t), 50000)]
        )
        return vals.reshape(shape), med[inv].reshape(shape)


def explain(pred, o):
    rng = np.random.default_rng(42)
    n = len(o)
    back = rng.integers(pred.bg, size=100)
    fg = np.arange(pred.bg, pred.bg + n)
    values = np.zeros((n, 8))
    for code in range(8):
        arr = np.stack(
            np.broadcast_arrays(
                *[fg[:, None] if (1 << g) & code else back[None, :] for g in range(3)],
                np.zeros((n, 100)),
            )[:3],
            axis=-1,
        ).astype(np.int32)
        p, _ = pred.apply(arr, o.p75.values[:, None])
        values[:, code] = p.mean(1)
    # Each of 128 random group orders integrates over the same 100 sampled backgrounds.
    order = np.argsort(rng.random((n, 128, 3)), axis=-1)
    perm = np.zeros((n, 3))
    mask = np.zeros((n, 128), int)
    row = np.arange(n)[:, None]
    for j in range(3):
        group = order[:, :, j]
        after = mask | (1 << group)
        incr = values[row, after] - values[row, mask]
        for g in range(3):
            perm[:, g] += np.where(group == g, incr, 0).mean(1)
        mask = after
    err = np.max(abs(values[:, 0] + perm.sum(1) - values[:, 7]))
    require(err < 1e-4, "Ensemble reconstruction")
    return values, perm, err


def swaps(pred, o, t, z):
    rng = np.random.default_rng(42)
    season = o.issue.dt.month.between(6, 10).values
    training = t.issue.dt.month.between(6, 10).values
    n = len(z)
    arr = np.broadcast_to(np.arange(n)[:, None, None, None] + pred.bg, (n, 3, 10, 3)).copy()
    for j, cols in enumerate(pred.cols):
        remain = np.delete(pred.X, cols, axis=1)
        sd = remain[: pred.bg].std(0)
        std = remain / np.where(sd > 0, sd, 1)
        for s in [False, True]:
            ii = np.where(season == s)[0]
            train = np.where(training == s)[0]
            a = std[ii + pred.bg]
            b = std[train]
            require(len(train) >= 10, "Seasonal donor shortage")
            for k in range(0, len(ii), 150):
                part = a[k : k + 150]
                d = (part * part).sum(1)[:, None] + (b * b).sum(1) - 2 * part @ b.T
                nearest = np.argsort(np.round(d, 10), axis=1, kind="stable")[:, :10]
                arr[ii[k : k + 150], j, :, j] = train[nearest]
    cp, cm = pred.apply(arr, o.p75.values[:, None, None])
    base, med = pred.apply(
        np.repeat((np.arange(n) + pred.bg)[:, None], 3, axis=1), o.p75.values
    )
    # All compatible four-Friday blocks. Calendar gaps are never compressed.
    origin = {d: g.index.values for d, g in o.groupby("issue")}
    blocks = []
    for s in [0, 1]:
        j = np.unique(o.j[season == s])
        for group in np.split(j, np.flatnonzero(np.diff(j) > 1) + 1):
            for k in range(0, len(group) - 3, 4):
                blocks.append((s, group[k : k + 4]))
    comb = np.broadcast_to((np.arange(n) + pred.bg)[:, None, None, None], (n, 3, 30, 3)).copy()
    supported = np.zeros((n, 3), bool)
    pts = {(j, a): i for i, (j, a) in enumerate(zip(o.j, o.a, strict=True))}
    for rep in range(30):
        for idx in origin.values():
            if len(idx) > 1:
                comb[idx, 2, rep, 2] = rng.permutation(idx) + pred.bg
                supported[idx, 2] = True
        for g in (0, 1):
            for a in range(64):
                for s in (0, 1):
                    have = [
                        np.array([pts[v, a] for v in js])
                        for sea, js in blocks
                        if s == sea and all((v, a) in pts for v in js)
                    ]
                    if len(have) < 2:
                        continue
                    shift = rng.integers(1, len(have))
                    ix = np.concatenate(have)
                    comb[ix, g, rep, g] = np.concatenate(have[shift:] + have[:shift]) + pred.bg
                    supported[ix, g] = True
    pp, mm = pred.apply(comb, o.p75.values[:, None, None])
    truth = o.obs.values[:, None, None]
    bv = (pp - (truth > o.p75.values[:, None, None])) ** 2 - (
        base[:, None, None] - (truth > o.p75.values[:, None, None])
    ) ** 2
    mv = np.abs(mm - truth) - np.abs(med[:, None, None] - truth)
    bad = ~supported | ~np.isfinite(truth[:, 0, 0])[:, None]
    bv[bad] = np.nan
    mv[bad] = np.nan
    return dict(
        conditional_probability=base[:, None] - cp.mean(2),
        conditional_median=med[:, None] - cm.mean(2),
        brier_increase=bv,
        mae_increase=mv,
    )


def task(y, wx, yr, h):
    loc, x, b, z, t, o = setup(y, wx, yr, h)
    folder = D / "coalitions"
    folder.mkdir(exist_ok=True)
    p = folder / f"{yr}_{h}.npz"
    if p.exists():
        return
    pred = Predict(loc, x, z)
    values, contrib, err = explain(pred, o)
    v = read("base", yr, h, False).query("model=='ensemble'")
    require(
        np.max(abs(v.pr_p75.to_numpy() - values[:, -1])) < 1e-7, "Original probability match"
    )
    print("path reconstruction", yr, h, len(o), err, flush=True)
    extra = swaps(pred, o, t, z)
    tmp = p.with_suffix(".tmp.npz")
    np.savez_compressed(
        tmp, base=values[:, 0], pred=values[:, 7], contributions=contrib, **extra
    )
    tmp.replace(p)
    print("finished", yr, h, flush=True)


if __name__ == "__main__":
    y, wx, *_ = data()
    for yr in [2025, 2024]:
        for h in map(int, sys.argv[1:]):
            task(y, wx, yr, h)
