"""Independent checks of private development output against the frozen calendar and source."""

import json

import numpy as np
import pandas as pd
from forecast import (
    SCENARIOS,
    D,
    Q,
    bd31,
    build,
    cube,
    data,
    nb_design,
    nbpred,
    read,
    require,
    specs,
)
from intake import ROOT
from metrics import R, load, pair, save

from denguecast import bd32


def compare_support(y):
    prior = pd.read_csv(ROOT / "bd31/evidence/support.csv")
    rows = []
    details = []
    for yr, n in [(2024, 43), (2025, 44)]:
        x = load("base", yr)
        t = x[x.model == "ensemble"].copy()
        require(
            x.target.max() <= pd.Timestamp("2025-12-31")
            and ((x.target - x.issue).dt.days == 7 * x.lead).all(),
            "Issue sequence",
        )
        require(not x.duplicated(["issue", "lead", "district", "model"]).any(), "Duplicate")
        require(np.all(np.diff(x[[f"q{j}" for j in range(23)]], axis=1) >= 0), "Order")
        for key in ["P75", "P90", "Surge"]:
            a = prior[(prior.window == yr) & (prior.definition == key)]
            a = a.set_index(["district", "lead"]).sort_index()
            c = t[t.obs.notna()].groupby(["district", "lead"])["event_" + key.lower()]
            require(
                len(a) == 256 and (a.events == c.sum()).all() and (a.paired == c.count()).all(),
                "Previously tabulated support",
            )
            rows.append(
                dict(
                    year=yr,
                    definition=key,
                    matched_cells=len(a),
                    matched_pairs=a.paired.sum(),
                    events=a.events.sum(),
                )
            )
        for _h, u in t.groupby("lead"):
            # Compute the four untransformed lags independently by actual date.
            pivot = y.stack().rename("admissions")

            def lookup(dt, u=u, pivot=pivot):
                return pivot.reindex(pd.MultiIndex.from_arrays([dt, u.district])).to_numpy()

            lags = np.stack([lookup(u.issue - pd.Timedelta(days=k * 7)) for k in range(1, 5)])
            require(
                np.allclose(u.persistence, lags[0]) and np.allclose(u.mean4, lags.mean(0)),
                "History lag or gap",
            )
            require(np.allclose(u.obs, lookup(u.target), equal_nan=True), "Target mapping")
            require(
                np.allclose(
                    u.seasonal, lookup(u.target - pd.Timedelta(days=364)), equal_nan=True
                ),
                "Seasonal calendar",
            )
            require(u.ready.all(), "Incomplete primary maturity")
        a = cube(t, "log_wis", n)
        b = cube(x[x.model == "persistence"], "log_wis", n)
        check = bd31.paired(a, b, bd31.block_indices(n))
        quick = pair(a, b)[0][0]
        require(
            np.allclose(
                [quick["lower"], quick["upper"], quick["difference"]],
                [*check["interval"], check["difference"]],
                atol=1e-12,
                rtol=0,
            ),
            "Block calculation",
        )
        for dt in pd.date_range(t.issue.min(), t.issue.max(), freq="W-FRI"):
            details.append(
                dict(
                    year=yr,
                    issue_local=dt + pd.Timedelta(hours=7),
                    admissions_end=(dt - pd.Timedelta(days=7)).date(),
                    admissions_assumed_at=dt - pd.Timedelta(days=4),
                    weather_end=(dt - pd.Timedelta(days=14)).date() if yr == 2024 else None,
                    weather_assumed_at=dt - pd.Timedelta(days=6) if yr == 2024 else None,
                    weather_included_in_selected_fit=False,
                    archived_receipts=False,
                    issued=int(t.issue.eq(dt).sum()),
                    scorable=int((t.issue.eq(dt) & t.obs.notna()).sum()),
                )
            )
    save("prior_support_check", rows)
    save("availability", details)


def fitcheck(y, wx):
    rows = []
    for path in sorted(D.glob("*/*/done.json")):
        m = json.loads(path.read_text())
        yr, h, sc, w = [m[k] for k in ("year", "lead", "scenario", "weather")]
        require(yr in [2024, 2025] and h in range(1, 5) and sc in SCENARIOS, "Unexpected model")
        require(
            not m["failures"] and len(list(path.parent.glob("tree*.txt"))) == 23,
            "Member missing",
        )
        require(
            all(
                m[model]["dispersion_converged"] and m[model]["converged"]
                for model in ["gam", "glm"]
            ),
            "Fit failure",
        )
        cut = pd.Timestamp("2024-01-05 07:00" if yr == 2024 else "2025-01-03 07:00")
        train = pd.read_parquet(path.with_name("training.parquet"))
        require(
            (train.target + pd.Timedelta(days=SCENARIOS[sc][1] + 1) < cut).all(), "Immature"
        )
        require(len(train) == m["n_train"], "Training count")
        f = read(sc, yr, h, w)
        q = [f"q{k}" for k in range(len(Q))]

        def arr(name, f=f, q=q):
            return f.loc[f.model == name, q].to_numpy()

        require(
            np.allclose(arr("ensemble"), (arr("gam") + arr("glm") + arr("tree")) / 3),
            "Ensemble",
        )
        if sc != "base":
            continue
        # Reconstruct both NB members from the saved parameters.
        r, x = build(y, wx, yr, h)
        a, b, z, _, _ = specs(r, x, w)
        for key, spline in [("glm", False), ("gam", True)]:
            spec = json.loads(path.with_name("nb.json").read_text())[key]
            mat = np.asarray(nb_design(a, spline))
            mu = np.exp(mat @ np.array(spec["beta"]))
            g = (b - mu) / (1 + spec["alpha"] * mu)
            score = np.max(np.abs(mat.T @ g) / np.maximum(1, np.sum(np.abs(mat), axis=0)))
            diff = np.max(np.abs(nbpred(a, z, spec, spline) - arr(key)))
            require(score < 1e-5 and diff == 0, "NB reconstruction")
            rows.append(
                dict(
                    year=yr,
                    weather=w,
                    lead=h,
                    model=key,
                    scaled_score=score,
                    max_quantile_error=diff,
                )
            )
    require(len(rows) == 24, "Missing primary NB checks")
    save("solver_diagnostics", rows)


def secondary():
    # Re-evaluate 2024 release cutoffs separately for each prescribed diagnostic.
    weather = []
    for sc in SCENARIOS:
        with_wx, without = [
            load(sc, 2024, i).query("model=='ensemble' and ready") for i in [1, 0]
        ]
        args = [cube(v, m, 43) for m in ["log_wis", "brier_p75"] for v in [with_wx, without]]
        choice = bd31.choose_weather(*args, bd31.block_indices(43))
        require(
            not choice and not json.loads((D / sc / "choice.json").read_text())["weather"],
            "Weather disagreement",
        )
        for metric, ab in zip(["log_wis", "brier_p75"], [args[:2], args[2:]], strict=True):
            weather.extend(
                dict(scenario=sc, metric=metric, keep_weather=choice, **r) for r in pair(*ab)[0]
            )
    save("mature_weather_checks", weather)
    # Compare to issued, mature training risk on exactly paired outcomes.
    rows = []
    common = []
    for yr, n in [(2024, 43), (2025, 44)]:
        x = load("base", yr)
        for name, t in x.groupby("model"):
            t = t.copy()
            for e in ["p75", "p90", "mature", "surge"]:
                t["prior"] = (t["prior_" + e] - t["event_" + e]) ** 2
                a, b = [cube(t, k, n) for k in ["brier_" + e, "prior"]]
                rows.extend(dict(year=yr, model=name, event=e, **v) for v in pair(a, b)[0])
            u = t[t.seasonal.notna()]
            for field in ["log_wis", "raw_wis", "brier_p75"]:
                a = cube(u, field, n)
                b = cube(x[(x.model == "persistence") & x.seasonal.notna()], field, n)
                common.extend(
                    dict(year=yr, model=name, metric=field, **v) for v in pair(a, b)[0]
                )
    save("vs_training_fraction", rows)
    save("common_support", common)


def warnings_check():
    x = load("base", 2025).query("model=='ensemble'")
    y = cube(x, "event_p75", 44)
    a = cube(x, "pr_p75", 44)
    wrong = bd32.wrong_decision(a, y)
    d = np.load(D / "history_development.npz")
    flow = pd.read_csv(R / "rq2_flow.csv")
    require(len(flow) == 44, "Block count")
    ix = []
    for row in flow.itertuples():
        h = row.lead - 1
        i = (row.block - 1) * 4
        start = pd.Timestamp(row.start) + pd.Timedelta(hours=7)
        end = pd.to_datetime(bd32.DATES) + pd.Timedelta(days=(h + 1) * 7 + 29)
        past = (end < start) & (np.arange(44) < i)
        prior = wrong[past, :, h]
        n = np.isfinite(prior).sum(0)
        num = np.nansum(prior, axis=0)
        m = (num.sum() - num + 0.5) / (n.sum() - n + 1)
        r = (num + 8 * m) / (n + 8)
        valid = (n >= 1) & (n.sum() - n >= 8)
        batch = wrong[i : i + 4, :, h]
        use = valid[None, :] & np.isfinite(batch)
        require(np.array_equal(use, d["included"][i : i + 4, :, h]), "Forward mask")
        require(use.sum() == row.rows and batch[use].sum() == row.wrong, "Block counts")
        for key, v in [("crossfit", r), ("peer", m)]:
            require(
                np.allclose(d[key][i : i + 4, :, h][use], np.broadcast_to(v, batch.shape)[use]),
                "Local/peer history",
            )
        ix.append(
            dict(
                block=row.block,
                lead=h + 1,
                start=start,
                latest_mature_target=(end[past].max() - pd.Timedelta(days=29))
                if past.any()
                else None,
                available_past_decisions=n.sum(),
                entering=row.rows,
                wrong=row.wrong,
            )
        )
    save("forward_check", ix)
    fit = pd.read_csv(R / "warning_fits.csv")
    for k, key in [("RQ2", "included"), ("RQ3", "explanation_mask")]:
        mask = d[key]
        a = fit[(fit.question == k) & (fit.lead == 0)].iloc[0]
        require(a.fit_rows == mask.sum() and wrong[mask].sum() == a.wrong, "Fit totals")
    z = pd.read_parquet(D / "explanations.parquet")
    for key, ref, base in [
        ("median", "raw_tree_median", "raw_median_base"),
        ("probability", "pr_p75", "probability_base"),
    ]:
        groups = z[[key + "_" + k for k in ["History", "Season", "Area"]]]
        require(
            groups.notna().all().all()
            and (z[ref] - z[base] - groups.sum(1)).abs().max() <= 1e-4,
            "Reconstruction",
        )
    require(
        len(z) == len(x) + len(load("base", 2024).query("model=='ensemble'")),
        "Explanation coverage",
    )
    require(z.valid_refits.min() >= 16, "Refit coverage")
    require(len(list(D.glob("*/*/done.json"))) == 72, "Incomplete checkpoint")


if __name__ == "__main__":
    y, wx, *_ = data()
    compare_support(y)
    fitcheck(y, wx)
    warnings_check()
    secondary()
    print("Verified development history, eligibility, intervals, forecasts and explanations.")
