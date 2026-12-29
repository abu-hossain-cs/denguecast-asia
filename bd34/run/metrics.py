"""Paired calendar resampling and descriptive development summaries. No reserved labels."""

import json
from functools import lru_cache

import numpy as np
import pandas as pd
from forecast import NAMES, REFS, SCENARIOS, D, Q, bd31, by_week, cube, data, read, require
from intake import AUD
from statsmodels.stats.multitest import multipletests

R = D / "tables"
R.mkdir(exist_ok=True)


def save(name, rows):
    x = pd.DataFrame(rows)
    if "stage" not in x:
        x.insert(0, "stage", "development")
    x.to_csv(R / (name + ".csv"), index=False, float_format="%.12g")


def load(sc, yr, wx=0):
    return pd.concat([read(sc, yr, h, wx) for h in range(1, 5)], ignore_index=True)


def ratio(a, b):
    return np.divide(
        a,
        b,
        where=np.asarray(b) != 0,
        out=np.full(np.broadcast_shapes(np.shape(a), np.shape(b)), np.nan),
    )


def axis(a):
    return np.where(np.isfinite(a), a, 0).sum(0)


def mean(a):
    return ratio(axis(a), np.isfinite(a).sum(0))


def weighted(a):
    return float(mean(mean(a)).mean())


@lru_cache
def freq(n, k=8):
    idx = bd31.block_indices(n, length=k)
    return np.eye(n)[idx].sum(1)


def ci(values):
    v = np.asarray(values)
    v = v[np.isfinite(v)]
    if len(v) < 4750 or np.ptp(v) < 1e-12:
        return np.nan, np.nan
    return tuple(np.quantile(v, [0.025, 0.975]))


def pzero(values, est):
    v = values[np.isfinite(values)]
    if len(v) < 4750 or np.ptp(v) < 1e-12:
        return None
    return (1 + (abs(v - est) >= abs(est)).sum()) / (1 + len(v))


def mapped(a, b, k=8):
    n, d, h = a.shape
    valid = np.isfinite(a + b)
    nr = valid.sum(0)
    keep = nr >= 25
    N = freq(n, k)
    den = N @ valid.reshape(n, -1)

    def one(v):
        v = np.where(valid, v, 0)
        m = ratio(v.sum(0), nr)
        dr = ratio(N @ v.reshape(n, -1), den).reshape(len(N), d, h)
        return m, dr

    return *one(a), *one(b), keep, nr


def pair(a, b, k=8, local=False):
    if k == 12:
        valid = np.isfinite(a + b)
        nr = valid.sum(0)
        keep = nr >= 25
        x, y = [ratio(np.where(valid, v, 0).sum(0), nr) for v in (a, b)]
        xx = yy = np.empty((0, *nr.shape))
    else:
        x, xx, y, yy, keep, nr = mapped(a, b, k)
    results = []
    for lead in [0, 1, 2, 3, 4]:
        m = keep.copy()
        if lead:
            m[:, np.arange(4) != lead - 1] = False
        row = {
            "lead": lead,
            "block": k,
            "matched": int(nr.sum() if not lead else nr[:, lead - 1].sum()),
            "used": int(nr[m].sum()),
            "cells": int(m.sum()),
        }
        if (lead and not m.any()) or (not lead and not m.any(0).all()):
            results.append(dict(row, status="unsupported"))
            continue
        weights = m / np.maximum(m.sum(0), 1)
        weights /= weights.sum()

        def avg(v, m=m, weights=weights):
            return v[..., m] @ weights[m]

        c, r, s, t = map(avg, (x, y, xx, yy))
        diff = c - r
        delta = s - t
        rel = ratio(s, t)
        lo, hi = ci(delta)
        rl, rh = ci(rel)
        results.append(
            dict(
                row,
                candidate=c,
                reference=r,
                difference=diff,
                lower=lo,
                upper=hi,
                ratio=float(ratio(c, r)),
                ratio_lower=rl,
                ratio_upper=rh,
                valid_draws=np.isfinite(delta).sum(),
                p=pzero(delta, diff),
                status="descriptive only"
                if k == 12
                else ("ok" if np.isfinite(lo) else "no interval"),
            )
        )
    cells = []
    if local:
        for i, j in np.ndindex(nr.shape):
            delta = xx[:, i, j] - yy[:, i, j]
            diff = x[i, j] - y[i, j]
            lo, hi = ci(delta) if keep[i, j] else (np.nan, np.nan)
            pp = pzero(delta, diff) if keep[i, j] else None
            cells.append(
                dict(
                    a=i,
                    lead=j + 1,
                    n=nr[i, j],
                    candidate=x[i, j],
                    reference=y[i, j],
                    difference=diff,
                    lower=lo,
                    upper=hi,
                    p=pp,
                    valid_draws=np.isfinite(delta).sum(),
                )
            )
    return results, cells


def metrics(r):
    a = r.loc[r.obs.notna()].copy()
    a["error"] = ((a.pr_p75 >= 0.5) != a.event_p75).astype(float)
    a["prior_brier"] = (a.prior_p75 - a.event_p75) ** 2
    a["alert"] = a.pr_p75 >= 0.5
    fields = [
        "raw_wis",
        "log_wis",
        "raw_mae",
        "raw_width50",
        "raw_width90",
        "raw_coverage50",
        "raw_coverage90",
        "brier_p75",
        "prior_brier",
        "error",
        "log_dispersion",
        "log_over",
        "log_under",
        "raw_dispersion",
        "raw_over",
        "raw_under",
        "centre_mae",
    ]
    out = []
    for h in range(5):
        u = a if h == 0 else a[a.lead == h]
        cell = u.groupby(["lead", "district"])
        d = cell[fields].mean()
        avg = d.groupby(level="lead").mean().mean()
        out.append(
            dict(
                lead=h,
                scored=len(u),
                forecast=len(r if not h else r[r.lead == h]),
                unscored=(r if not h else r[r.lead == h]).obs.isna().sum(),
                crossing_rows=(r if not h else r[r.lead == h]).crossed.sum(),
                negative_rows=(r if not h else r[r.lead == h]).negative.sum(),
                **avg.to_dict(),
            )
        )
    return out


def comparisons(yr, n, areas):
    base = load("base", yr)
    by = base.groupby("model")
    scores = []
    local = []
    comps = []
    weather = []
    quant = []
    cal = []
    alerts = []
    cubes = {}
    for model, t in by:
        scores.extend(dict(year=yr, model=model, **v) for v in metrics(t))
        cubes[model] = {
            key: cube(t, key, n)
            for key in (
                "log_wis",
                "raw_wis",
                "brier_p75",
                "raw_coverage90",
                "raw_coverage50",
                "raw_mae",
            )
        }
        for h, u in t.loc[t.obs.notna()].groupby("lead"):
            for q, j in zip(Q, range(len(Q)), strict=True):
                quant.append(
                    dict(
                        year=yr,
                        model=model,
                        lead=h,
                        level=q,
                        n=len(u),
                        observed_le=(u.obs <= u[f"q{j}"]).mean(),
                    )
                )
            for event in ["p75", "p90", "surge", "mature"]:
                p = u["pr_" + event].values
                y = u["event_" + event].values.astype(bool)
                ref = u["prior_" + event].values
                for i in range(5):
                    use = np.minimum((p * 5).astype(int), 4) == i
                    cal.append(
                        dict(
                            year=yr,
                            model=model,
                            lead=h,
                            event=event,
                            bin=i + 1,
                            n=use.sum(),
                            predicted=p[use].mean() if use.any() else np.nan,
                            observed=y[use].mean() if use.any() else np.nan,
                            interpret=use.sum() >= 10,
                        )
                    )
                for level in [0.3, 0.5, 0.7]:
                    a = p >= level
                    hit = (a & y).sum()
                    fp = (a & ~y).sum()
                    fn = (~a & y).sum()
                    tn = (~a & ~y).sum()
                    alerts.append(
                        dict(
                            year=yr,
                            model=model,
                            lead=h,
                            event=event,
                            level=level,
                            n=len(p),
                            brier=np.mean((p - y) ** 2),
                            prior_brier=np.mean((ref - y) ** 2),
                            tp=hit,
                            fp=fp,
                            fn=fn,
                            tn=tn,
                            sensitivity=ratio(hit, y.sum()),
                            missed=ratio(fn, y.sum()),
                            false_alarm=ratio(fp, a.sum()),
                            fpr=ratio(fp, (~y).sum()),
                        )
                    )
    for m in NAMES:
        for ref in REFS:
            for key in cubes[m]:
                a, b = cubes[m][key], cubes[ref][key]
                for k in [8, 4, 12] if key in ["log_wis", "raw_wis"] else [8]:
                    rows, loc = pair(a, b, k, key == "log_wis" and k == 8)
                    comps.extend(
                        dict(year=yr, model=m, baseline=ref, metric=key, **v) for v in rows
                    )
                    local.extend(
                        dict(year=yr, model=m, baseline=ref, district=areas[v["a"]], **v)
                        for v in loc
                    )
    loc = pd.DataFrame(local)
    require(len(loc) == 3072, "BY family")
    loc["BY"] = multipletests(loc.p.fillna(1).values, method="fdr_by")[1]
    loc["favourable"] = (loc.BY <= 0.05) & (loc.difference < 0)
    if yr == 2024:
        w = load("base", yr, 1)
        for m in NAMES:
            for key in cubes[m]:
                a, b = cube(w[w.model == m], key, n), cubes[m][key]
                for k in [8, 4, 12] if key in ["log_wis", "raw_wis", "brier_p75"] else [8]:
                    r, _ = pair(a, b, k)
                    weather.extend(dict(model=m, metric=key, **v) for v in r)
        save("weather", weather)
    for label, rows in [
        ("scores", scores),
        ("paired", comps),
        ("district_BY", loc),
        ("calibration", cal),
        ("quantile_calibration", quant),
        ("alerts", alerts),
    ]:
        save(f"{label}_{yr}", rows)
    print(yr, "done", flush=True)


def robustness(y, d):
    v = []
    flow = []
    flags = []
    for scen in SCENARIOS:
        for yr, n in [(2024, 43), (2025, 44)]:
            x = load(scen, yr)
            for h in range(1, 5):
                loc = D / scen / f"{yr}_{h}_0"
                a = pd.read_parquet(loc / "calendar.parquet")
                b = json.loads((loc / "done.json").read_text())
                b1 = x[(x.lead == h) & (x.model == "ensemble")]
                flow.append(
                    dict(
                        scenario=scen,
                        year=yr,
                        lead=h,
                        scheduled=len(a),
                        target_missing=a.obs.isna().sum(),
                        history_gap=a.lag_ok.eq(False).sum(),
                        history_gap_after_target=(a.obs.notna() & ~a.lag_ok).sum(),
                        inputs_available=a.matched.sum(),
                        target_and_inputs=(a.matched & a.obs.notna()).sum(),
                        with_seasonal=(a.matched & a.obs.notna() & a.seasonal.notna()).sum(),
                        forecasts=len(b1),
                        unscored=b1.obs.isna().sum(),
                        mature_pairs=(b1.obs.notna() & b1.ready).sum(),
                        n_train=b["n_train"],
                        last_train_target=b["last_train_target"],
                        failures=str(b["failures"]),
                    )
                )
            for label in ["all", "no_Dhaka", "complete_common"] if scen == "base" else ["all"]:
                u = x
                if label == "complete_common":
                    u = u[u.seasonal.notna()]
                if label == "no_Dhaka":
                    u = u[u.district != "Dhaka"]
                for ref in REFS:
                    for key in ["log_wis", "raw_wis", "brier_p75"]:
                        p, _ = pair(*[cube(u[u.model == m], key, n) for m in ["ensemble", ref]])
                        v.extend(
                            dict(
                                year=yr,
                                scenario=scen,
                                subset=label,
                                baseline=ref,
                                metric=key,
                                **r,
                            )
                            for r in p
                        )
    save("flow", flow)
    save("robustness", v)
    med = d.shift().rolling(7, min_periods=7).median().clip(lower=1)
    jump = (d.diff() >= 10) & (d >= 4 * med)
    batch = (d >= 5) & (d.shift().eq(0).rolling(3).sum() == 3)
    rep = (d > 0) & (d.diff().eq(0).rolling(3).sum() == 3)

    def week(a):
        return by_week(a.astype(int)).sum().reindex_like(y) > 0

    masks = {}
    for name, t in [("jump", jump), ("batch", batch), ("jump_or_batch", jump | batch)]:
        m = week(t)
        masks[name + "_and_next_week"] = m | m.shift(1, fill_value=False)
    masks["positive_repeat"] = week(
        rep
        | rep.shift(-1, fill_value=False)
        | rep.shift(-2, fill_value=False)
        | rep.shift(-3, fill_value=False)
    )
    masks["arithmetic"] = pd.DataFrame(False, index=y.index, columns=y.columns)
    # Source-wide arithmetic exceptions, separate from invalid admission labels.
    arith = json.loads((AUD / "summary.json").read_text())["qc_target_dates"]
    for t in arith:
        masks["arithmetic"].loc[
            pd.Timestamp(t) + pd.Timedelta(days=(4 - pd.Timestamp(t).weekday()) % 7)
        ] = True
    m = pd.DataFrame(False, index=y.index, columns=y.columns)
    div = pd.read_csv(AUD / "support.csv", index_col=0).division
    for row in pd.read_csv(AUD / "division_exceptions.csv").itertuples():
        dt = pd.Timestamp(row.date)
        m.loc[
            dt + pd.Timedelta(days=(4 - dt.weekday()) % 7), div[div == row.division].index
        ] = True
    masks["division"] = m
    hols = json.loads((D / "holidays.json").read_text())
    m = pd.DataFrame(False, index=y.index, columns=y.columns)
    m.loc[
        m.index.intersection(
            [
                pd.Timestamp(t) + pd.Timedelta(days=(4 - pd.Timestamp(t).weekday()) % 7)
                for t in hols
            ]
        )
    ] = True
    masks["holiday"] = m
    for yr, n in [(2024, 43), (2025, 44)]:
        g = load("base", yr)
        for name, mask in masks.items():
            ix = mask.index.get_indexer(g.target)
            u = g[~mask.values[ix, g.a]]
            for key in ["log_wis", "raw_wis", "brier_p75"]:
                a, b = [cube(u[u.model == m], key, n) for m in ["ensemble", "persistence"]]
                rows, _ = pair(a, b)
                for r in rows:
                    flags.append(
                        dict(
                            year=yr,
                            exclusion=name,
                            metric=key,
                            remaining=int(np.isfinite(a + b).sum())
                            if r["lead"] == 0
                            else int(np.isfinite((a + b)[:, :, r["lead"] - 1]).sum()),
                            **r,
                        )
                    )
    save("reporting_flags", flags)


if __name__ == "__main__":
    y, wx, zc, d = data()
    for yr, n in [(2024, 43), (2025, 44)]:
        comparisons(yr, n, y.columns)
    robustness(y, d)
