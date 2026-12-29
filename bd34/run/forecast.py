"""Bounded v3.4 development. All time indices refer to Fridays in Asia/Dhaka."""

import json
import os
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from intake import digest, frame, require, validate
from patsy import build_design_matrices, dmatrix

from denguecast import bd31
from denguecast.bd31_audit import by_week, panels, weekly, zero_checks
from denguecast.evaluate.scores import Q, exceed, repair, wis
from denguecast.models.bank import ensemble, nb_quantiles

D = Path(os.environ["D"])
F = pd.date_range("2022-01-07", "2025-12-26", freq="W-FRI")
SCENARIOS = {
    "base": (0, 28),
    "delay1": (1, 28),
    "delay2": (2, 28),
    "maturity90": (0, 90),
    "dropzero": (0, 28),
    "rise": (0, 28),
}
NAMES = ("glm", "gam", "tree", "ensemble")
REFS = ("persistence", "seasonal", "mean4")
WC = ["temperature_2m_mean", "relative_humidity_2m_mean", "precipitation_sum"]


def dump(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2, default=lambda x: x.tolist(), allow_nan=False))
    tmp.replace(path)


def data():
    w = Path(os.environ["W"])
    z = Path(os.environ["Z"])
    audit = validate(z, os.environ["A"], w / "District-review-Author-20.csv")
    require(
        digest(z) == "31e3914437f3fbe56c5049b02863be25a37b7d3f91cf809ec18ac28ff423a2d3",
        "Unknown input",
    )
    pd.DataFrame(audit).to_csv(D / "intake.csv", index=False)
    raw = frame(z, "dengue_district_daily")
    weather = frame(z, "weather_district_daily")
    require(
        not raw.duplicated(["date", "region"]).any()
        and not weather.duplicated(["date", "region"]).any(),
        "Duplicate",
    )
    require(
        raw[["date", "region"]].equals(weather[["date", "region"]])
        or set(map(tuple, raw[["date", "region"]].values))
        == set(map(tuple, weather[["date", "region"]].values)),
        "Unmatched inputs",
    )
    valid = raw.qc_flag == "ok"
    require(
        raw.new_total_24h.notna().equals(valid)
        and (raw.new_total_24h[valid] == (raw.new_gov_24h + raw.new_pvt_24h)[valid]).all(),
        "Source arithmetic",
    )
    d, c, a = panels(raw)
    y = weekly(d)
    require(
        y.shape == (208, 64) and y.index.equals(F) and y.notna().sum().eq(196).all(), "Calendar"
    )
    zc = zero_checks(d, c, a)
    wx = {}
    for k, n in zip(WC, ["temp", "humidity", "rain"], strict=True):
        t = weather.pivot(index="date", columns="region", values=k)
        t["Dhaka"] = (t.Dhaka + t.pop("Dhaka City")) / 2
        u = by_week(t)
        m = u.sum(min_count=7) if n == "rain" else u.mean().where(u.count() == 7)
        wx[n] = m.loc[y.index, y.columns].values
        require(np.isfinite(wx[n]).all(), "Unexpected weather gaps")
    return y, wx, zc, d


def build(y, wx, year, lead, extra=0, maturity=28):
    require(
        year in (2024, 2025)
        and lead in range(1, 5)
        and extra in (0, 1, 2)
        and maturity in (28, 90),
        "Dates",
    )
    require(
        y.index.equals(F) and y.shape == (208, 64), "Preserve the 64-district Friday calendar"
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
        {2024: "2025-01-03 07:00", 2025: "2026-01-02 07:00"}[year]
    )
    return rows, x


def nb_design(x, spline):
    terms = []
    for c in x:
        if spline and c.startswith(("lag", "temp", "humidity", "rain")) and x[c].nunique() >= 4:
            a = x[c]
            knots = sorted(
                {float(v) for v in a.quantile([0.25, 0.5, 0.75]) if a.min() < v < a.max()}
            )
            terms.append(f"cr({c},knots={knots},constraints='center')" if knots else c)
        else:
            terms.append(c)
    return dmatrix("1+" + "+".join(terms), x, return_type="dataframe")


def likelihood(x, t, alpha, beta):
    # Observed-information Newton, with monotone step halving. NB2 with log link.
    # The exact log likelihood is concave. Drop only constants independent of eta.
    def objective(eta):
        return t @ eta - (t + 1 / alpha) @ np.logaddexp(0, eta + np.log(alpha))

    for _ in range(150):
        eta = x @ beta
        mu = np.exp(eta)
        div = 1 + alpha * mu
        grad = x.T @ ((t - mu) / div)
        wt = mu * (1 + alpha * t) / div**2
        info = x.T @ (wt[:, None] * x)
        step = np.linalg.solve(info, grad)
        gain = grad @ step
        if 0 <= gain < 1e-12:
            return beta
        cur = objective(eta)
        for _ in range(45):
            b = beta + step
            if objective(x @ b) >= cur - 1e-9:
                beta = b
                break
            step *= 0.5
        else:
            break
    raise ValueError("NB log-link MLE did not converge")


def nbfit(x, t, spline):
    from scipy.linalg import qr

    mat = np.array(nb_design(x, spline))
    q, r, p = qr(mat, pivoting=True, mode="economic")
    rank = np.count_nonzero(
        abs(np.diag(r)) > abs(r[0, 0]) * max(mat.shape) * np.finfo(float).eps
    )
    q = q[:, :rank]
    beta = q.T @ np.log1p(t)
    alpha = 0.1
    for j in range(15):
        beta = likelihood(q, t, alpha, beta)
        mu = np.exp(q @ beta)
        new = max(1e-6, float(((t - mu) ** 2 - mu).sum() / np.dot(mu, mu)))
        delta = abs(new - alpha)
        if delta < 1e-6:
            break
        if j < 14:
            alpha = new
    theta = np.zeros(mat.shape[1])
    theta[p[:rank]] = np.linalg.solve(r[:rank, :rank], beta)
    require(np.max(abs(mat @ theta - q @ beta)) < 1e-6, "Linear predictor mismatch")
    return dict(
        beta=theta.tolist(),
        alpha=alpha,
        updates=j + 1,
        delta=delta,
        rank=int(rank),
        converged=True,
        dispersion_converged=bool(delta < 1e-6),
    )


def nbpred(x, z, model, spline):
    info = nb_design(x, spline).design_info
    mat = build_design_matrices([info], z)[0]
    return nb_quantiles(np.exp(np.asarray(mat) @ np.array(model["beta"])), 1 / model["alpha"])


def lgbfit(x, t, quantiles=Q):
    ds = lgb.Dataset(x, label=t, free_raw_data=False)
    return [
        lgb.train(
            dict(
                objective="quantile",
                alpha=float(q),
                learning_rate=0.05,
                num_leaves=7,
                min_data_in_leaf=20,
                lambda_l2=1,
                deterministic=True,
                force_col_wise=True,
                verbosity=-1,
                seed=42,
                num_threads=1,
            ),
            ds,
            num_boost_round=150,
        )
        for q in quantiles
    ]


def score(grid, allq, train, history, fracs):
    output = []
    for key, (idx, q) in allq.items():
        out = grid.loc[idx].copy()
        qq, cross = repair(q)
        out["model"] = key
        out["crossed"] = cross
        out["negative"] = np.any(q < 0, axis=1)
        for e in ["p75", "p90", "surge", "mature"]:
            out["pr_" + e] = exceed(qq, out[e].values)
            out["prior_" + e] = fracs[e][out.a.values]
            out["event_" + e] = np.where(
                out.obs.notna(), (out.obs > out[e]).astype(float), np.nan
            )
            out["brier_" + e] = (out["pr_" + e] - out["event_" + e]) ** 2
        ok = out.obs.notna().values
        for pre, f in [("raw_", lambda t: t), ("log_", np.log1p)]:
            ss = wis(f(out.obs.values[ok]), f(qq[ok]))
            for k, v in ss.items():
                if pre == "log_" and k.startswith(("coverage", "width", "mae")):
                    continue
                out.loc[ok, pre + k] = v.astype(float)
        if key in REFS:
            out["centre_mae"] = (out.obs - out[key]).abs()
        for k in range(len(Q)):
            out[f"q{k}"] = qq[:, k]
        output.append(out)
    return pd.concat(output, ignore_index=True)


def specs(r, x, wx):
    train = r.train & r.matched & r.obs.notna()
    hold = ~r.train & r.matched
    if not wx:
        x = x.loc[:, ~x.columns.str.startswith(("temp", "rain", "humidity"))]
    return (
        x[train].reset_index(drop=True),
        r.obs[train].to_numpy(),
        x[hold].reset_index(drop=True),
        train,
        hold,
    )


def forecast(y, wx, year, lead, scenario, weather):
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


def read(sc, yr, lead, w):
    p = D / sc / f"{yr}_{lead}_{int(w)}"
    require((p / "done.json").exists(), "Unfinished checkpoint")
    return pd.read_parquet(p / "forecasts.parquet")


def cube(r, col, n):
    y = np.full((n, 64, 4), np.nan)
    require(not r.duplicated(["j", "a", "lead"]).any(), "Duplicate pair")
    y[r.j, r.a, r.lead - 1] = r[col]
    return y


def decide(sc):
    r = [
        pd.concat([read(sc, 2024, h, w) for h in range(1, 5)], ignore_index=True)
        for w in [1, 0]
    ]
    r = [d[(d.model == "ensemble") & d.ready] for d in r]
    c = [cube(s, k, 43) for k in ["log_wis", "brier_p75"] for s in r]
    ind = bd31.block_indices(43)
    choice = bd31.choose_weather(*c, ind)
    if sc != "base":
        choice = json.loads((D / "base/choice.json").read_text())["weather"]
    dump(
        D / sc / "choice.json",
        dict(
            weather=choice,
            matched_by_lead=np.isfinite(c[0] + c[1]).sum(axis=(0, 1)),
            eligible_by_lead=np.isfinite(c[1]).sum(axis=(0, 1)),
        ),
    )
    return choice


def run(scenarios):
    original, wx, flags, _ = data()
    for sc in scenarios:
        y = original
        if sc == "dropzero":
            y = original.mask(flags["broad_flag"])
        if sc == "rise":
            y = original.mask(flags["any_daily_rise"] | flags["net_rise"])
        for h in range(1, 5):
            for w in [0, 1]:
                forecast(y, wx, 2024, h, sc, w)
        chosen = decide(sc)
        print(sc, "2024 weather", chosen, flush=True)
        for h in range(1, 5):
            forecast(y, wx, 2025, h, sc, chosen)


if __name__ == "__main__":
    import sys

    run(sys.argv[1:] or ["base"])
