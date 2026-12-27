"""Diagnostics for held-out, fictional development rows. No clinical interpretation."""

from collections import defaultdict

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from denguecast.evaluate.scores import blocks, exceed, repair, wis
from denguecast.features.asof import fictional

NAMES = (
    "History",
    "Temperature",
    "Precipitation",
    "Humidity",
    "Season",
    "Area",
    "Availability",
)


def group(col):
    if col.startswith(("temp", "minimum", "maximum")):
        return "Temperature"
    if col.startswith("humidity"):
        return "Humidity"
    if col.startswith("rain"):
        return "Precipitation"
    if col.startswith(("sin", "cos", "phase")):
        return "Season"
    if col.startswith("area"):
        return "Area"
    if col.endswith("_age"):
        return "Availability"
    return "History"


def groups(columns):
    d = defaultdict(list)
    for c in columns:
        d[group(c)].append(c)
    return dict(d)


def tree_shap(tree):
    import shap

    x = tree.training
    bg = x.sample(min(256, len(x)), random_state=42)
    mask = shap.maskers.Independent(bg, max_samples=len(bg))
    exp = shap.TreeExplainer(tree.models[11], data=mask, feature_perturbation="interventional")
    # Preserve every <= split using integer ranks. The interventional backend can
    # otherwise round nearby thresholds differently from native LightGBM.
    model = exp.model
    reference = bg.to_numpy().copy()
    held = tree.held.to_numpy().copy()
    for j in range(held.shape[1]):
        use = model.features == j
        cuts = np.unique(model.thresholds[use])
        if len(cuts):
            model.thresholds[use] = 2 * np.searchsorted(cuts, model.thresholds[use]) + 1
            for arr in (reference, held):
                arr[:, j] = 2 * np.searchsorted(cuts, arr[:, j])
    for coded, original in [(reference, bg), (held, tree.held)]:
        truth = tree.models[11].predict(original, num_threads=1)
        if not np.allclose(truth, model.predict(coded), rtol=0, atol=1e-8):
            raise ValueError("Split encoding mismatch")
    exp.data = reference
    vals = exp.shap_values(held, check_additivity=False)
    base = float(np.ravel(exp.expected_value)[0])
    target = tree.models[11].predict(tree.held, num_threads=1)
    if not np.allclose(np.sum(vals, axis=1) + base, target, rtol=0, atol=1e-4):
        raise ValueError("Median TreeSHAP failed additivity")
    df = pd.DataFrame(vals, columns=x.columns)
    return base, df, pd.DataFrame({k: df[v].sum(axis=1) for k, v in groups(x.columns).items()})


def ale(tree, feature, index=None):
    """Fit common edges only on training support and enforce held-out cell counts."""
    trees = tree if isinstance(tree, list) else [tree]
    x = pd.concat([t.held for t in trees], ignore_index=True)
    length = len(x)
    part = np.repeat(np.arange(len(trees)), [len(t.held) for t in trees])
    edges = np.unique(np.quantile(trees[0].training[feature], np.linspace(0, 1, 11)))
    if len(edges) < 2:
        return None
    keep = x[feature].between(edges[0], edges[-1]).to_numpy()
    x = x.loc[keep].copy()
    if len(x) < 20:
        return None
    while True:
        b = np.searchsorted(edges[1:-1], x[feature], side="right")
        counts = np.bincount(b, minlength=len(edges) - 1)
        if min(counts) >= 10:
            break
        j = np.argmin(counts)
        edges = np.delete(edges, j + 1 if j < len(counts) - 1 else j)
    if len(edges) < 3:
        return None

    def pred(v):
        obj = x.assign(**{feature: v})
        return np.concatenate(
            [
                t.models[11].predict(obj.loc[part[keep] == i], num_threads=1)
                for i, t in enumerate(trees)
            ]
        )

    delta = pred(edges[b + 1]) - pred(edges[b])

    def curve(d, n):
        v = d / n
        out = np.cumsum(v, axis=-1) - 0.5 * v
        return out - (out * n).sum(axis=-1, keepdims=True) / n.sum(axis=-1, keepdims=True)

    result = {
        "centres": ((edges[1:] + edges[:-1]) / 2).tolist(),
        "n": counts.tolist(),
        "effect": curve(np.bincount(b, weights=delta), counts).tolist(),
        "excluded": int((~keep).sum()),
    }
    if index is not None:
        with np.errstate(divide="ignore", invalid="ignore"):
            sums = np.zeros((length, len(counts)))
            ind = np.zeros_like(sums)
            sums[keep, b] = delta
            ind[keep, b] = 1
            a = ind[index].sum(axis=1)
            if (a == 0).any():
                result["bands"] = "unavailable for a resampled empty bin"
            else:
                result["bands"] = np.quantile(
                    curve(sums[index].sum(axis=1), a), [0.025, 0.975], axis=0
                ).tolist()
    return result


def stability(a, b):
    common = sorted(set(a.index) & set(b.index))
    a, b = a.loc[common], b.loc[common]
    if len(common) < 5 or min(a.nunique(), b.nunique()) < 2:
        return {"suppressed": "low support or constant"}
    top1, top2 = set(a.nlargest(5).index), set(b.nlargest(5).index)
    return {
        "rho": float(spearmanr(a, b).statistic),
        "overlap": len(top1 & top2) / len(top1 | top2),
        "ties": bool(a.duplicated().any() or b.duplicated().any()),
    }


def stability_bands(a, b, dates, unit):
    """Common dates across countries, equally resampled for all features."""
    common = sorted(set(a.columns) & set(b.columns))
    a = a[common].to_numpy()
    b = b[common].to_numpy()
    if len(common) < 5:
        return {"suppressed": "fewer than five shared variables"}
    draws = blocks(dates, unit)
    from scipy.stats import rankdata

    x, y = [m[draws].mean(1) for m in (a, b)]
    ranks = [rankdata(m, axis=1) for m in (x, y)]
    u, v = [m - m.mean(1)[:, None] for m in ranks]
    denom = np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1)
    if (denom == 0).any():
        return {"suppressed": "constant ranks"}
    rho = (u * v).sum(1) / denom
    top = [np.argsort(-m, axis=1, kind="stable")[:, :5] for m in (x, y)]
    k = (top[0][:, :, None] == top[1][:, None, :]).sum((1, 2))
    return {
        "rho": np.quantile(rho, [0.025, 0.975]).tolist(),
        "overlap": np.quantile(k / (10 - k), [0.025, 0.975]).tolist(),
    }


def row_draws(df):
    dates = sorted(df.end.unique())
    pos = [np.flatnonzero(df.end == day) for day in dates]
    if len(set(map(len, pos))) != 1:
        raise ValueError("Require a paired area panel")
    idx = blocks(dates, df.unit.iloc[0])
    return np.array(pos)[idx].reshape(len(idx), -1)


def permute(tree, df, repeats=30):
    from denguecast.evaluate.scores import adjacent

    fictional(df)
    rng = np.random.default_rng(42)
    length = 8 if df.unit.iloc[0] == "week" else 2
    x = tree.held.reset_index(drop=True)
    base = wis(df.y, repair(tree.predict())[0])["wis"].mean()
    runs = []
    for _, g in df.reset_index(drop=True).groupby(
        ["area", df.end.map(lambda d: d.year).to_numpy()]
    ):
        ids = g.sort_values("end").index.to_numpy()
        dates = g.loc[ids, "end"].tolist()
        cuts = [
            i
            for i in range(1, len(ids))
            if not adjacent(dates[i - 1], dates[i], df.unit.iloc[0])
        ]
        runs.extend(np.split(ids, cuts))
    answer = {}
    for name, cols in groups(x.columns).items():
        vals = []
        for _ in range(repeats):
            z = x.copy()
            for ids in runs:
                chunks = [ids[i : i + length] for i in range(0, len(ids), length)]
                rng.shuffle(chunks)
                z.loc[ids, cols] = x.loc[np.concatenate(chunks), cols].to_numpy()
            p = repair(tree.predict(z))[0]
            vals.append(wis(df.y, p)["wis"].mean() - base)
        answer[name] = float(np.mean(vals))
    return answer


def examples(df):
    event = df.y > df.threshold
    for name, mask in [
        ("true", event & (df.p >= 0.5)),
        ("false", ~event & (df.p >= 0.5)),
        ("miss", event & (df.p < 0.5)),
    ]:
        yield (
            name,
            df[mask]
            .sort_values(
                ["p", "end", "area", "issue"], ascending=[name == "miss", True, True, True]
            )
            .head(3),
        )


def probability_shap(background, target, forward, threshold, draws=100, repeats=128):
    """Cache exact coalition predictions. All permutations share one fixed threshold."""
    rng = np.random.default_rng(42)
    sets = groups(background.columns)
    bg = background.iloc[rng.integers(len(background), size=draws)].reset_index(drop=True)
    n = len(sets)
    batches = []
    for mask in range(1 << n):
        batch = bg.copy()
        for j, cols in enumerate(sets.values()):
            if mask & (1 << j):
                for col in cols:
                    batch[col] = target[col]
        batches.append(batch)
    p = exceed(forward(pd.concat(batches, ignore_index=True)), threshold).reshape(-1, draws)
    phi = np.zeros((repeats, draws, n))
    for r in range(repeats):
        mask = np.zeros(draws, dtype=int)
        d = np.arange(draws)
        for k in np.argsort(rng.random((draws, n)), axis=1).T:
            nxt = mask | (1 << k)
            phi[r, d, k] = p[nxt, d] - p[mask, d]
            mask = nxt
    vals = phi.mean(axis=(0, 1))
    if not np.isclose(vals.sum() + p[0].mean(), p[-1].mean(), atol=1e-8):
        raise ValueError("Probability explanation failed additivity")
    return dict(
        base=float(p[0].mean()),
        probability=float(p[-1].mean()),
        contributions=dict(zip(sets, vals.tolist(), strict=True)),
    )
