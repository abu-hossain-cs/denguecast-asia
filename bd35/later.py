"""Reserved-only annual refresh, adapted from bd34/run. No import-time data access."""

import io
import json
import os
from itertools import combinations
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from forecast import (
    REFS,
    SCENARIOS,
    Q,
    dump,
    ensemble,
    lgbfit,
    nbfit,
    nbpred,
    read,
    repair,
    require,
    score,
    specs,
)
from gate import authorize
from intake import AUD
from metrics import ci, comparisons, cube, freq, load, mean, pair, ratio, save
from panels import need, sha
from probability import Predict, explain, swaps
from reliability import ests
from stability import corr, foldids, groups, signed, summarise

from denguecast import bd31
from denguecast.bd31_audit import DEV_SHA, bounded_prefix, by_week

D = Path(os.environ["D"])
F = pd.date_range("2022-01-07", "2026-11-27", freq="W-FRI")
DIGEST = "7f6e11237b71ea7d2cb66f73fb6acf38dbff51ed12819451048196003da69841"


def read_pinned(root, revision):
    need(authorize(root) == revision, "Reserved access refused")
    source = root / "dengue_district_daily.csv"
    need(
        source.is_file() and not source.is_symlink() and sha(source) == DIGEST,
        "Pinned district v1 required",
    )
    # Only after release. Validate the complete immutable bytes and the old prefix.
    import hashlib

    with source.open("rb") as f:
        original = bounded_prefix(f)
        need(hashlib.sha256(original).hexdigest() == DEV_SHA, "Development prefix changed")
        buf = io.BytesIO()
        buf.write(original)
        while True:
            day = f.read(11)
            if day == b"" or day[:10] > b"2026-11-27":
                break
            need(day[:10] >= b"2026-01-01" and day[10:] == b",", "Bad release date")
            buf.write(day + f.readline(65536))
    buf.seek(0)
    df = pd.read_csv(buf, parse_dates=["date"])
    need(df.date.between("2022-01-01", "2026-11-27").all(), "Source span")
    need(
        not df.duplicated(["date", "region"]).any() and df.region.nunique() == 65, "Source grid"
    )
    valid = df.qc_flag.eq("ok")
    need(
        valid.equals(df.new_total_24h.notna())
        and ((df.new_gov_24h + df.new_pvt_24h)[valid] == df.new_total_24h[valid]).all(),
        "Source identity",
    )

    def wide(key):
        p = df.pivot(index="date", columns="region", values=key)
        p["Dhaka"] = p["Dhaka"] + p.pop("Dhaka City")
        return p.reindex(pd.date_range("2022-01-01", F[-1], freq="D"))

    d = wide("new_total_24h")
    need(not (d.lt(0) | (d % 1).fillna(0).ne(0)).any().any(), "Invalid reported admission")
    y = by_week(d).sum(min_count=7).reindex(F)
    cum = wide("cum_admitted")
    active = wide("currently_admitted")
    end = cum.reindex(F)
    up = by_week(cum.groupby(cum.index.year).diff().gt(0).astype(int)).sum().reindex(F) > 0
    up |= end.diff().gt(0).mul(F.year == (F - pd.Timedelta(days=7)).year, axis=0)
    census = by_week(active.gt(0).astype(int)).sum().reindex(F) > 0
    return y, d, y.eq(0) & up, y.eq(0) & (up | census)


def build(y, wx, year, lead, extra=0, maturity=28):
    require(
        year == 2026 and lead in range(1, 5) and extra in (0, 1, 2) and maturity in (28, 90),
        "Dates",
    )
    require(
        y.index.equals(F) and y.shape == (len(F), 64),
        "Preserve the 64-district Friday calendar",
    )
    n = len(F)
    aa = np.arange(n - lead)
    issue = F[aa]
    target = F[aa + lead]
    held = (issue.year == year) & (issue.month <= 10)
    cutoff = issue[held][0] + pd.Timedelta(hours=7)
    train = target + pd.Timedelta(days=maturity + 1) < cutoff
    iy, ia = np.where(np.broadcast_to((held | train)[:, None], (len(issue), 64)))
    ft = {}
    v = y.values
    lag = np.stack([y.shift(k + extra).values[iy, ia] for k in range(1, 5)], axis=1)
    for k in range(4):
        ft[f"lag{k + 1}"] = np.log1p(lag[:, k])
    for h in [1, 2]:
        phase = (
            2 * np.pi * h * (target[iy] - pd.Timestamp("2022-01-01")).days.to_numpy() / 365.25
        )
        ft[f"sin{h}"] = np.sin(phase)
        ft[f"cos{h}"] = np.cos(phase)
    for j in range(1, 64):
        ft[f"area{j}"] = (ia == j).astype(float)
    for name, a in wx.items():
        for k in [2, 3]:
            ft[name + str(k)] = np.where(iy >= k + extra, a[iy - k - extra, ia], np.nan)
    x = pd.DataFrame(ft)
    good = np.isfinite(lag).all(axis=1)
    season = y.shift(52 - lead).values[iy, ia]
    rows = pd.DataFrame(
        dict(
            issue=issue[iy],
            target=target[iy],
            district=y.columns[ia],
            a=ia,
            lead=lead,
            obs=v[iy + lead, ia],
            persistence=lag[:, 0],
            mean4=lag.mean(axis=1),
            seasonal=season,
            surge=np.maximum(10, np.ceil(3 * lag.sum(axis=1) / 8)) - 1,
            lag_ok=good,
            train=train[iy],
            j=iy - iy[held[iy]][0],
        )
    )
    anchor = F[
        (F.year <= 2023)
        & (F + pd.Timedelta(days=3 + 7 * extra) < pd.Timestamp("2024-01-05 07:00"))
    ]
    for key, days, q in [
        ("p75", anchor, 75),
        ("p90", anchor, 90),
        ("mature", anchor[anchor <= pd.Timestamp("2023-12-01")], 75),
    ]:
        cuts = np.array([bd31.fixed_cut(y.loc[days, c].dropna(), q) for c in y])
        rows[key] = cuts[ia]
    rows["matched"] = good & np.isfinite(x.values).all(axis=1)
    rows["mature"] = rows["mature"].astype(float)
    # Use exact freezes even if January 1 itself is a Friday.
    rows["ready"] = rows.target + pd.Timedelta(days=maturity + 1) < pd.Timestamp(
        "2027-01-01 07:00"
    )
    return rows, x


def forecast(y, wx, year, lead, scenario, weather):
    need(year == 2026 and not weather, "Reserved history only")
    loc = D / scenario / f"{year}_{lead}_{int(weather)}"
    loc.mkdir(exist_ok=True, parents=True)
    if (loc / "done.json").exists():
        return
    r, x = build(y, wx, year, lead, *SCENARIOS[scenario])
    a, b, z, train, hold = specs(r, x, weather)
    require(
        r.loc[train, "target"].max() + pd.Timedelta(days=SCENARIOS[scenario][1] + 1)
        < r.loc[hold, "issue"].min() + pd.Timedelta(hours=7),
        "Label cutoff",
    )
    meta = dict(
        year=year,
        lead=lead,
        scenario=scenario,
        weather=weather,
        n_train=int(train.sum()),
        last_train_target=str(r.loc[train, "target"].max().date()),
        forecast=int(hold.sum()),
        observable=int(r.loc[hold, "obs"].notna().sum()),
        failures={},
    )
    models = {}
    closures = {}
    for key, spl in [("glm", False), ("gam", True)]:
        try:
            model = nbfit(a, b, spl)
            closures[key] = model
            meta[key] = {k: v for k, v in model.items() if k != "beta"}
            if not model["dispersion_converged"]:
                raise ValueError("Dispersion tolerance not reached after 15 updates")
            models[key] = (hold, nbpred(a, z, model, spl))
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as err:
            meta["failures"][key] = str(err)
    dump(loc / "nb.json", closures)
    try:
        trees = lgbfit(a, b)
        tq = np.column_stack([t.predict(z, num_threads=1) for t in trees])
        models["tree"] = (hold, tq)
        for j, t in enumerate(trees):
            t.save_model(str(loc / f"tree{j}.txt"))
    except (ValueError, lgb.basic.LightGBMError) as e:
        meta["failures"]["tree"] = str(e)
    if len(models) == 3:
        models["ensemble"] = hold, ensemble(*(repair(v[1])[0] for v in models.values()))
    else:
        meta["failures"]["ensemble"] = "Member unavailable"
    fracs = {
        k: ((r.obs[train] > r[k][train]).groupby(r.a[train]).mean().reindex(range(64)).values)
        for k in ["p75", "p90", "surge", "mature"]
    }
    pool = {}
    for k in REFS:
        tr = train & r[k].notna()
        use = hold & r[k].notna()
        qs = np.full((len(r), len(Q)), np.nan)
        pool[k] = []
        for i in range(64):
            local = tr & (r.a == i)
            if local.sum() < 30:
                pool[k].append(i)
                local = tr
            if local.sum() < 30:
                continue
            new = use & (r.a == i)
            qs[new] = bd31.benchmark(r[k][new], r.obs[local], r[k][local])
        use = use & np.isfinite(qs).all(axis=1)
        if use.any():
            models[k] = (use, qs[use])
        meta[f"{k}_pooled"] = len(pool[k])
    out = score(r, models, train, b, fracs)
    out.to_parquet(loc / "forecasts.parquet", index=False)
    r.loc[~r.train].to_parquet(loc / "calendar.parquet", index=False)
    r.loc[train, ["issue", "target", "district", "a", "lead"]].to_parquet(
        loc / "training.parquet", index=False
    )
    dump(loc / "done.json", meta)
    print(
        scenario,
        year,
        lead,
        weather,
        len(a),
        len(z),
        meta.get("glm", {}).get("updates"),
        meta.get("gam", {}).get("updates"),
        meta["failures"],
        flush=True,
    )


def setup(y, wx, year, lead, sc="base"):
    w = 0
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


def summaries(y):
    wx = {}
    rows = []
    pairs = []
    detail = []
    illustrate = []
    conditions = []
    depend = []
    stability = []
    perms = []
    for yr in [2026]:
        for h in range(1, 5):
            loc, x, b, z, t, o = setup(y, wx, yr, h)
            d = read("base", yr, h, 0).query("model=='ensemble'").reset_index(drop=True)
            require(o[["a", "j"]].equals(d[["a", "j"]]), "Attribution keys")
            group = groups(x)
            keys = np.array(list(group))
            matrix = x.corr(method="spearman").values
            for i, j in zip(*np.where(abs(np.tril(matrix, -1)) >= 0.8), strict=True):
                aa, bb = x.columns[i], x.columns[j]
                ga, gb = [next(k for k, v in group.items() if col in v) for col in [aa, bb]]
                depend.append(
                    dict(
                        year=yr,
                        lead=h,
                        feature1=aa,
                        feature2=bb,
                        rho=matrix[i, j],
                        group1=ga,
                        group2=gb,
                        merged_same_as_primary=ga == gb,
                    )
                )
                require(ga == gb, "Regroup connected features")
            path = np.load(D / f"coalitions/{yr}_{h}.npz")
            ref = np.load(D / f"stability/{yr}_{h}.npz")
            meta = json.loads((D / f"stability/{yr}_{h}.json").read_text())
            base, rep = ref["base"], ref["rep"]
            pp = path["contributions"]
            ok = d.obs.notna().values
            ev = d.event_p75.values == 1
            al = d.pr_p75.values >= 0.5
            typ = np.where(
                ~ok,
                "unscored",
                np.where(
                    ev,
                    np.where(al, "hit", "miss"),
                    np.where(al, "false alarm", "correct negative"),
                ),
            )
            r = d[
                ["district", "lead", "issue", "target", "a", "j", "pr_p75", "raw_width90"]
            ].copy()
            r["year"] = yr
            r["decision_class"] = typ
            r["raw_median_base"] = meta["base"]
            r["probability_base"] = path["base"]
            median = base.sum(1) + meta["base"]
            r["raw_tree_median"] = median
            for k, v in summarise(base, rep).items():
                r[k] = v
            r["dominant"] = np.where(r.sign != 0, keys[r.dominant.values], "unavailable")
            for i, k in enumerate(keys):
                r["median_" + k] = base[:, i]
                r["probability_" + k] = pp[:, i]
            r["prob_dominant"] = np.where(
                abs(pp).max(1) > 0, keys[abs(pp).argmax(1)], "unavailable"
            )
            r["prob_concentration"] = ratio(abs(pp).max(1), abs(pp).sum(1))
            du = np.max(abs(pp.sum(1) + path["base"] - d.pr_p75.values))
            require(du < 1e-4, "Ensemble attribution error")
            # Pair ranks require three common groups and at least 20 rows.
            for label, mask in [
                ("all", ok),
                *[(k, typ == k) for k in ["hit", "miss", "false alarm", "correct negative"]],
            ]:
                u = r[mask]
                row = dict(
                    year=yr,
                    lead=h,
                    category=label,
                    rows=len(u),
                    support=len(u) >= 20,
                    mean_instability=u.instability.mean(),
                    median_instability=u.instability.median(),
                    jaccard=u.jaccard.mean(),
                    sign_agreement=u.sign_agreement.mean(),
                    median_concentration=u.concentration.mean(),
                    probability_concentration=u.prob_concentration.mean(),
                    width90=u.raw_width90.mean(),
                    dominant_history=(u.dominant == "History").mean(),
                    usable=u.instability.notna().sum(),
                )
                if len(u) >= 20:
                    counts = np.bincount(u.j, minlength=43 if yr == 2024 else 44)
                    total = np.bincount(
                        u.j, weights=u.instability.fillna(0), minlength=len(counts)
                    )
                    den = np.bincount(u.j, weights=u.instability.notna(), minlength=len(counts))
                    v = freq(len(counts))
                    boot = ratio(v @ total, v @ den)
                    if len(u) >= 25:
                        row["instability_low"], row["instability_high"] = ci(boot)
                conditions.append(row)
                if label != "all" and len(u):
                    first = u.sort_values(["issue", "district"]).iloc[0].to_dict()
                    illustrate.append(first)
            detail.append(r)
            for name, values, donors, importance in [
                ("LightGBM raw median", base, path["conditional_median"], path["mae_increase"]),
                (
                    "ensemble probability",
                    pp,
                    path["conditional_probability"],
                    path["brier_increase"],
                ),
            ]:
                orig = abs(values)
                mask = (np.isfinite(importance).all((1, 2))) & ok
                ma = orig[mask].mean(0)
                mi = importance[mask].mean((0, 2))
                mc = abs(donors[ok]).mean(0)
                domain = (orig.max(1) > 0) & (abs(donors).max(1) > 0) & ok
                dom = orig.argmax(1)
                chosen = abs(donors).argmax(1)
                same = dom == chosen
                sign = np.sign(values[np.arange(len(d)), dom]) == np.sign(
                    donors[np.arange(len(d)), dom]
                )
                for j, g in enumerate(keys):
                    rows.append(
                        dict(
                            year=yr,
                            lead=h,
                            output=name,
                            group=g,
                            rows=ok.sum(),
                            mean_absolute=orig[ok, j].mean(),
                            matched_permutation=mask.sum(),
                            matched_abs=ma[j],
                            permutation_loss_increase=mi[j],
                            rho_permutation=corr(ma, mi),
                            conditional_abs=mc[j],
                            conditional_rho=corr(orig[ok].mean(0), mc),
                            supported_swaps=domain.sum(),
                            dominant_agree=same[domain].mean(),
                            sign_agree=sign[domain].mean(),
                            additivity_max=du
                            if name.startswith("ensemble")
                            else meta["additivity"],
                        )
                    )
                    for itr, v in enumerate(importance[mask, j].mean(0)):
                        perms.append(
                            dict(
                                year=yr,
                                lead=h,
                                output=name,
                                group=g,
                                iteration=itr + 1,
                                matched=mask.sum(),
                                increase=v,
                            )
                        )
                for scope in ["district", "season"]:
                    labels = (
                        r.district.values
                        if scope == "district"
                        else np.where(
                            r.issue.dt.month.between(6, 10), "June–October", "November–May"
                        )
                    )
                    vectors = {}
                    for k in np.unique(labels):
                        take = ok & (labels == k)
                        vectors[k] = (take.sum(), orig[take].mean(0))
                    for a, b in combinations(vectors, 2):
                        na, va = vectors[a]
                        nb, vb = vectors[b]
                        rho = corr(va, vb) if min(na, nb) >= 20 else np.nan
                        pairs.append(
                            dict(
                                year=yr,
                                lead=h,
                                output=name,
                                scope=scope,
                                left=a,
                                right=b,
                                n1=na,
                                n2=nb,
                                rho=rho,
                            )
                        )
            for j, item in enumerate(meta["refits"]):
                stability.append(
                    dict(
                        year=yr,
                        lead=h,
                        **item,
                        reference=meta["base"],
                        independent_shap_error=meta["shap_crosscheck"],
                        rho=corr(abs(base[ok]).mean(0), abs(rep[j, ok]).mean(0)),
                    )
                )
    df = pd.DataFrame(pairs)
    agg = (
        df.groupby(["year", "lead", "scope", "output"])
        .rho.agg(["size", "count", "mean", "median", "min", "max"])
        .reset_index()
    )
    agg["unsupported"] = agg["size"] - agg["count"]
    save("group_importance", rows)
    save("rank_correlations", pairs)
    save("rank_summary", agg)
    save("attribution_by_decision", conditions)
    save("explanation_examples", illustrate)
    save("correlated_inputs", depend)
    save("refits", stability)
    save("permutation_draws", perms)
    all_rows = pd.concat(detail, ignore_index=True)
    all_rows.insert(0, "stage", "reserved retrospective")
    all_rows.to_parquet(D / "explanations.parquet", index=False)
    print(
        all_rows.groupby(["year", "decision_class"]).instability.agg(["count", "mean"]).round(4)
    )


def episodes(y):
    rec = []
    for yr in [2026]:
        x = load("base", yr)
        for model, u in x.groupby("model"):
            thresholds = u.groupby("district").p75.first()
            alerts = u.set_index(["district", "target", "lead"]).pr_p75
            for district in y:
                v = y[district]
                prev = v.shift(1)
                for dt in v.loc[u.target.min() : u.target.max()].index:
                    if (
                        not v.loc[dt] > thresholds[district]
                        or prev.loc[dt] > thresholds[district]
                    ):
                        continue
                    ps = [alerts.get((district, dt, h), np.nan) for h in range(1, 5)]
                    hit = [h for h, p in enumerate(ps, 1) if p >= 0.5]
                    status = (
                        "censored_start"
                        if not np.isfinite(prev[dt])
                        else (
                            "incomplete_leads"
                            if not np.isfinite(ps).all()
                            else ("hit" if hit else "miss")
                        )
                    )
                    h = max(hit) if status == "hit" else None
                    rec.append(
                        dict(
                            year=yr,
                            model=model,
                            district=district,
                            onset=dt.date(),
                            status=status,
                            lead=h,
                            hours_to_start=(h - 1) * 168 + 1 if h else None,
                            days_to_report=7 * h + 1 / 24 if h else None,
                        )
                    )
    save("episode_onsets", rec)


def intervals():
    rows = []
    alerts = []
    scores = []
    monthly = []
    for year, n in [(2026, 44)]:
        y = load("base", year)
        for name, t in y.groupby("model"):
            for met in [
                "log_wis",
                "raw_wis",
                "brier_p75",
                "raw_coverage90",
                "raw_coverage50",
                "raw_mae",
            ]:
                z = cube(t, met, n)
                use = np.isfinite(z)
                b = freq(n)
                m = mean(z)
                bs = ratio(b @ np.nan_to_num(z).reshape(n, -1), b @ use.reshape(n, -1)).reshape(
                    len(b), 64, 4
                )
                for h in range(5):
                    take = use.sum(0) >= 25
                    if h:
                        take[:, np.arange(4) != h - 1] = False
                    weight = take / np.maximum(take.sum(0), 1)
                    weight /= weight.sum()
                    draw = bs[:, take] @ weight[take]
                    lo, hi = ci(draw)
                    rows.append(
                        dict(
                            year=year,
                            model=name,
                            metric=met,
                            lead=h,
                            mean=m[take] @ weight[take],
                            lo=lo,
                            hi=hi,
                            valid=np.isfinite(draw).sum(),
                        )
                    )
            for rule in ["p75", "p90", "surge", "mature"]:
                e = cube(t, "event_" + rule, n)
                p = cube(t, "pr_" + rule, n)
                a = np.where(np.isfinite(p), p >= 0.5, np.nan)
                f = ests(e, a, np.isfinite(e + a))
                for k, (hits, trial) in f.items():
                    for h in range(5):
                        num = (hits if h == 0 else hits[:, :, h - 1]).reshape(n, -1).sum(1)
                        den = (trial if h == 0 else trial[:, :, h - 1]).reshape(n, -1).sum(1)
                        b = freq(n)
                        dr = ratio(b @ num, b @ den)
                        lo, hi = ci(dr) if (den > 0).sum() >= 1 else (None, None)
                        wl, wh = bd31.wilson(num.sum(), den.sum()) or (None, None)
                        alerts.append(
                            dict(
                                year=year,
                                model=name,
                                definition=rule,
                                lead=h,
                                metric=k,
                                numerator=num.sum(),
                                denominator=den.sum(),
                                estimate=ratio(num.sum(), den.sum()),
                                wilson_lo=wl,
                                wilson_hi=wh,
                                lower=lo,
                                upper=hi,
                                valid=np.isfinite(dr).sum(),
                            )
                        )
            v = t[t.obs.notna()].copy()
            for (h, month), g in v.groupby(["lead", v.issue.dt.month]):
                monthly.append(
                    dict(
                        year=year,
                        model=name,
                        lead=h,
                        issue_month=month,
                        n=len(g),
                        log_wis=g.log_wis.mean(),
                        brier=g.brier_p75.mean(),
                        wrong=((g.pr_p75 >= 0.5) != g.event_p75).sum(),
                        alerts=(g.pr_p75 >= 0.5).sum(),
                        events=g.event_p75.sum(),
                    )
                )
            for (h, area), g in v.groupby(["lead", "district"]):
                scores.append(
                    dict(
                        year=year,
                        lead=h,
                        district=area,
                        model=name,
                        n=len(g),
                        log_wis=g.log_wis.mean(),
                        raw_wis=g.raw_wis.mean(),
                        p75_brier=g.brier_p75.mean(),
                        p75_probability_prior_brier=((g.event_p75 - g.prior_p75) ** 2).mean(),
                        cover50=g.raw_coverage50.mean(),
                        cover90=g.raw_coverage90.mean(),
                        mae=g.raw_mae.mean(),
                    )
                )
    save("model_intervals", rows)
    save("conditional_intervals", alerts)
    save("district_scores", scores)
    save("seasonal_diagnostics", monthly)


def robustness(y, d):
    v = []
    flow = []
    flags = []
    for scen in SCENARIOS:
        for yr, n in [(2026, 44)]:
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
    for yr, n in [(2026, 44)]:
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


def produce(root, out, revision, names):
    need(out.resolve() == D.resolve(), "Private output folder")
    y, d, rising, broad = read_pinned(root, revision)
    need(list(y.columns) == names, "Source district order")
    (D / "holidays.json").write_bytes(Path(__file__).with_name("holidays.json").read_bytes())
    for sc in SCENARIOS:
        target = y.mask(broad) if sc == "dropzero" else (y.mask(rising) if sc == "rise" else y)
        for lead in range(1, 5):
            forecast(target, {}, 2026, lead, sc, 0)
            result = json.loads((D / sc / f"2026_{lead}_0" / "done.json").read_text())
            need(
                not result["failures"],
                "Member failed. Preserve abstention and investigate before inference.",
            )
    for lead in range(1, 5):
        refit(2026, lead, y, {})
        task(y, {}, 2026, lead)
    summaries(y)
    comparisons(2026, 44, names)
    robustness(y, d)
    intervals()
    episodes(y)
    for path in (D / "tables").glob("*.csv"):
        frame = pd.read_csv(path)
        frame["stage"] = "reserved retrospective"
        frame.to_csv(path, index=False)
    forecast_rows = load("base", 2026)
    forecast_rows.to_parquet(out / "forecasts.parquet", index=False)
    return forecast_rows, pd.read_parquet(out / "explanations.parquet"), y.loc[:"2024-12-31"]


def follow_up(t, prior, volume, out):
    """Compare conditional rates and coverage to prior estimates without updating the policy."""
    from panels import arrays, rates
    from panels import save as save_table
    from reliability import fairness

    p, e, _ = arrays(t, 2026)
    paired = np.isfinite(p + e)
    include = {k: paired & prior[k] for k in ("standard", "strict")}
    frame = volume
    need(list(frame.columns) == t.groupby("a").district.first().to_list(), "Fairness order")
    f = t[t.model == "ensemble"]
    actions = np.where(np.isfinite(p), p >= 0.5, np.nan)
    fairness(e, actions, f, frame, include, None)
    fair = pd.read_csv(D / "tables/fairness.csv")
    save_table(out, "fairness", fair, "reserved retrospective")
    observed = rates(t, 2026, np.ones(64, dtype=bool))
    rec = []
    for i, h in np.ndindex(64, 4):
        for metric, num, den in (
            ("sensitivity", e == 1, e == 1),
            ("false_alarms", e == 0, actions == 1),
            ("false_positive", actions == 1, e == 0),
        ):
            denom = den[:, i, h] & paired[:, i, h]
            hits = num[:, i, h] & denom
            if metric == "sensitivity":
                hits &= actions[:, i, h] == 1
            tag = {"sensitivity": "se", "false_alarms": "far", "false_positive": "fpr"}[metric]
            rec.append(
                dict(
                    district=frame.columns[i],
                    lead=h + 1,
                    metric=metric,
                    prior_pooled=prior[tag][i, h],
                    later_num=hits.sum(),
                    later_den=denom.sum(),
                    later_rate=hits.sum() / denom.sum() if denom.any() else np.nan,
                    later_pairs=observed["n"][i, h],
                )
            )
    save_table(out, "conditional_transfer", rec, "reserved retrospective")
    for h in range(1, 5):
        count = len(t.loc[(t.lead == h) & t.model.eq("ensemble")])
        if count == 0:
            raise ValueError("Unsupported horizon")
