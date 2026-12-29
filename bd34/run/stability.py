"""Exact interventional TreeSHAP by leaf, with frozen-background refits."""

import math
import sys
from collections import defaultdict

import lightgbm as lgb
import numpy as np
import pandas as pd
from forecast import SCENARIOS, D, F, build, data, dump, json, lgbfit, require, specs
from scipy.stats import rankdata

from denguecast.explain.analysis import group, tree_shap
from denguecast.models.bank import Trees

ORDER = ["History", "Season", "Area", "Temperature", "Humidity", "Precipitation"]


def groups(x):
    return {n: [k for k in x if group(k) == n] for n in ORDER if any(group(k) == n for k in x)}


def leaves(obj, path=()):
    if "leaf_value" in obj:
        yield path, obj["leaf_value"]
    else:
        require(obj["decision_type"] == "<=", "Expected numeric tree")
        pair = (obj["split_feature"], obj["threshold"])
        for child, side in [("left_child", True), ("right_child", False)]:
            yield from leaves(obj[child], path + ((*pair, side),))


CACHE = {}


def weights(n):
    # Each leaf is a conjunction of path conditions. A coalition contributes
    # iff it includes every foreground-only pass and no background-only pass.
    if n in CACHE:
        return CACHE[n]
    m = 2**n
    mat = np.zeros((m, m, n))
    for i in range(m):
        for j in range(m):
            if (i | j) != m - 1 or i == j:
                continue
            fg = (i & ~j).bit_count()
            bg = (j & ~i).bit_count()
            ways = math.comb(fg + bg, fg)
            for k in range(n):
                if (i ^ j) & (1 << k):
                    mat[i, j, k] = 1 / (ways * fg) if i & (1 << k) else -1 / (ways * bg)
    CACHE[n] = mat
    return mat


def signed(model, x, z, check=False):
    bg = x.sample(min(256, len(x)), random_state=42)
    panel = np.vstack([bg.values, z.values]).T.copy()
    vals = np.zeros((len(z), x.shape[1]))
    nb = len(bg)
    base = 0.0
    cache = {}
    for tree in model.dump_model()["tree_info"]:
        for path, leaf in leaves(tree["tree_structure"]):
            bits = {}
            for j, t, lower in path:
                if (j, t) not in cache:
                    cache[(j, t)] = panel[j] <= t
                ok = cache[j, t] if lower else ~cache[j, t]
                bits[j] = bits[j] & ok if j in bits else ok
            n = len(bits)
            codes = np.zeros(panel.shape[1], np.uint8)
            for k, b in enumerate(bits.values()):
                codes += b.astype(np.uint8) << k
            freq = np.bincount(codes[:nb], minlength=1 << n) / nb
            base += leaf * freq[-1]
            phi = np.einsum("ijk,j->ik", weights(n), freq) * leaf
            for k, j in enumerate(bits):
                vals[:, j] += phi[codes[nb:], k]
    target = model.predict(z, num_threads=1)
    err = float(np.max(np.abs(target - vals.sum(1) - base)))
    require(err <= 1e-4, "Median additivity")
    other = None
    if check:
        ids = z.sample(12, random_state=42)
        alt, ref, _ = tree_shap(Trees([model] * 23, x, ids, False))
        other = max(abs(base - alt), np.max(abs(vals[ids.index] - ref.values)))
        require(other < 1e-4, "Disagreement with independent TreeExplainer")
    return (
        np.stack(
            [
                vals[:, [x.columns.get_loc(c) for c in cols]].sum(1)
                for cols in groups(x).values()
            ],
            axis=1,
        ),
        base,
        err,
        other,
    )


def foldids(tr, first, last, seed):
    # Resample consecutive scheduled origins, including slots without rows.
    dates = pd.date_range(first, last, freq="W-FRI")
    n = len(dates)
    ids = (np.random.default_rng(seed).integers(0, n, ((n + 7) // 8, 1)) + np.arange(8)) % n
    slots = defaultdict(list)
    for i, t in enumerate(tr):
        slots[t].append(i)
    return np.array([k for j in ids.ravel()[:n] for k in slots[dates[j]]], int)


def setup(y, wx, year, lead, sc="base"):
    w = int(json.loads((D / "base/choice.json").read_text())["weather"])
    loc = D / sc / f"{year}_{lead}_{w}"
    r, x = build(y, wx, year, lead, *SCENARIOS[sc])
    a, b, z, train, hold = specs(r, x, w)
    traininfo = r[train].reset_index(drop=True)
    out = r[hold].reset_index(drop=True)
    require(traininfo.issue.max() < out.issue.min(), "Training separation")
    return loc, a, b, z, traininfo, out


def refit(yr, h, y, wx, sc="base"):
    loc, a, b, z, t, out = setup(y, wx, yr, h, sc)
    folder = (D if sc == "base" else D / sc) / "stability"
    folder.mkdir(exist_ok=True)
    file = folder / f"{yr}_{h}.npz"
    if file.exists():
        return
    model = lgb.Booster(model_file=str(loc / "tree11.txt"))
    val, base, err, other = signed(model, a, z, True)
    replicates = []
    log = []
    for seed in range(43, 63):
        ids = foldids(t.issue, F[4 + SCENARIOS[sc][0]], t.issue.max(), seed)
        try:
            new = lgbfit(a.iloc[ids].reset_index(drop=True), b[ids], [0.5])[0]
            v, m, e, _ = signed(new, a, z)
            replicates.append(v)
            log.append(dict(seed=seed, base=m, additivity=e, rows=len(ids)))
        except (ValueError, lgb.basic.LightGBMError) as exc:
            log.append(dict(seed=seed, failed=str(exc)))
            replicates.append(np.full_like(val, np.nan))
    meta = dict(
        year=yr,
        lead=h,
        groups=list(groups(a)),
        base=base,
        additivity=err,
        shap_crosscheck=other,
        refits=log,
    )
    dump(file.with_suffix(".json"), meta)
    temp = file.with_suffix(".tmp.npz")
    np.savez_compressed(temp, base=val, rep=replicates)
    temp.replace(file)
    print(yr, h, err, other, len(log), flush=True)


def summarise(val, rep):
    dom = np.abs(val).argmax(1)
    ids = np.arange(len(val))
    sign = np.sign(val[ids, dom])
    valid = np.isfinite(rep).all(axis=2)
    same = (abs(rep).argmax(2) == dom) & (np.sign(rep[:, ids, dom]) == sign)
    n = valid.sum(0)
    good = (n >= 16) & (sign != 0)
    inst = np.where(good, 1 - (valid & same).sum(0) / np.maximum(n, 1), np.nan)
    top2 = np.argsort(-abs(val), axis=1, kind="stable")[:, :2]
    rep2 = np.argsort(-abs(rep), axis=2, kind="stable")[:, :, :2]
    inter = (rep2[:, :, :, None] == top2[None, :, None, :]).any(3).sum(2)
    jac = np.where(valid, inter / (4 - inter), np.nan)
    agree = np.where(valid & (sign != 0), np.sign(rep[:, ids, dom]) == sign, np.nan)
    return dict(
        instability=inst,
        valid_refits=n,
        dominant=dom,
        sign=sign,
        jaccard=np.nanmean(jac, 0),
        sign_agreement=np.nanmean(agree, 0),
        concentration=np.max(abs(val), axis=1) / np.maximum(np.sum(abs(val), axis=1), 1e-30),
    )


def corr(a, b):
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
        return np.nan
    return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])


if __name__ == "__main__":
    y, wx, *_ = data()
    for yr in [2025, 2024]:
        for h in map(int, sys.argv[1:]):
            refit(yr, h, y, wx)
