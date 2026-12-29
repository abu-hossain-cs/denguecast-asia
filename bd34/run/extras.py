"""Support, coverage, episode and uncertainty reports for the development package."""

import json

import numpy as np
import pandas as pd
from forecast import NAMES, SCENARIOS, D, bd31, cube, data
from metrics import R, ci, freq, load, mean, ratio, save
from reliability import ests


def intervals():
    rows = []
    alerts = []
    scores = []
    monthly = []
    for year, n in [(2024, 43), (2025, 44)]:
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


def episodes():
    panel = []
    sensitivity = []
    for yr in (2024, 2025):
        x = load("base", yr)
        for model, d in x.groupby("model"):
            for lead, g in d.groupby("lead"):
                for e in ["surge", "p90", "mature", "p75"]:
                    sorted_g = g.sort_values(["district", "target"])
                    ev = sorted_g["event_" + e]
                    prev = ev.groupby(sorted_g.district).shift()
                    adj = sorted_g.target.groupby(sorted_g.district).diff() == pd.Timedelta(
                        days=7
                    )
                    ok = prev.notna() & adj
                    onset = ok & ev.eq(1) & prev.eq(0)
                    hit = onset & (sorted_g["pr_" + e] >= 0.5)
                    sensitivity.append(
                        dict(
                            year=yr,
                            model=model,
                            lead=lead,
                            event=e,
                            known_onsets=onset.sum(),
                            hit=hit.sum(),
                            miss=(onset & ~hit).sum(),
                            censored=(~ok & ev.eq(1)).sum(),
                            hours_to_window_start=168 * (lead - 1) + 1,
                        )
                    )
    v = pd.read_csv(R / "episode_onsets.csv")
    for (yr, m), g in v.groupby(["year", "model"]):
        h = g[g.status == "hit"]
        a = g.status.value_counts()
        panel.append(
            dict(
                year=yr,
                model=m,
                hits=len(h),
                miss=a.get("miss", 0),
                censored=a.get("censored_start", 0),
                incomplete=a.get("incomplete_leads", 0),
                median_hours=h.hours_to_start.median(),
                median_days=h.days_to_report.median(),
                **{f"first_at_lead_{j}": h.lead.eq(j).sum() for j in range(1, 5)},
            )
        )
    save("episode_summary", panel)
    save("episode_by_lead", sensitivity)


def reportflow():
    rows = []
    for f in sorted(D.glob("*/*/done.json")):
        x = json.loads(f.read_text())
        for m in ["glm", "gam"]:
            for k, v in x.pop(m, {}).items():
                x[m + "_" + k] = v
        rows.append(x)
    save("annual_fits", rows)
    flow = pd.read_csv(R / "rq2_flow.csv")
    blocks = (
        flow.groupby(["block", "start", "last"])[
            [
                "scheduled",
                "unavailable",
                "without_history",
                "missing_m0",
                "rows",
                "wrong",
                "correct",
            ]
        ]
        .sum()
        .reset_index()
    )
    save("block_totals", blocks)
    for yr in (2024, 2025):
        t = pd.read_csv(R / f"district_BY_{yr}.csv")
        p = []
        for (m, h), v in t.groupby(["model", "lead"]):
            g = v.groupby("district")
            p.append(
                dict(
                    year=yr,
                    model=m,
                    lead=h,
                    all_lower=(g.difference.max() < 0).sum(),
                    all_BY=g.favourable.all().sum(),
                    higher_than_all=(g.difference.min() > 0).sum(),
                    all_with_support=(g.n.min() >= 25).sum(),
                )
            )
        save(f"local_summary_{yr}", p)
    # One record for every scheduled forecast, including omitted pairs.
    frames = []
    for yr in (2024, 2025):
        for h in range(1, 5):
            a = pd.read_parquet(D / "base" / f"{yr}_{h}_0" / "calendar.parquet")
            a["year"] = yr
            a["status"] = np.select(
                [~a.lag_ok, ~a.matched, a.obs.isna(), a.seasonal.isna()],
                [
                    "missing history",
                    "missing input",
                    "forecast without complete target",
                    "scored without seasonal comparator",
                ],
                default="all scored",
            )
            frames.append(
                a[
                    [
                        "year",
                        "district",
                        "lead",
                        "issue",
                        "target",
                        "lag_ok",
                        "matched",
                        "ready",
                        "status",
                    ]
                ]
            )
    save("scheduled_rows", pd.concat(frames, ignore_index=True))
    for yr in (2024, 2025):
        t = load("base", yr)
        t.insert(0, "stage", "development")
        t.insert(1, "weather", False)
        t.to_parquet(D / f"development_{yr}.parquet", index=False)
        t = load("base", yr, 1) if yr == 2024 else None
        if t is not None:
            t = t[t.model.isin(NAMES)].copy()
            t.insert(0, "stage", "development")
            t.insert(1, "weather", True)
            t.to_parquet(D / "development_2024_weather.parquet", index=False)


def supplemental():
    # Retain all ablations with their original calendar supports, weights and cutoffs.
    ext = []
    for sc in SCENARIOS:
        d = load(sc, 2025)
        for name, v in d.groupby("model"):
            for e in ["p75", "p90", "surge", "mature"]:
                for h, u in v[v.obs.notna()].groupby("lead"):
                    ev = u["event_" + e].eq(1)
                    a = u["pr_" + e].ge(0.5)
                    ext.append(
                        dict(
                            scenario=sc,
                            model=name,
                            lead=h,
                            event=e,
                            scored=len(u),
                            eligible_by_freeze=u.ready.sum(),
                            events=ev.sum(),
                            alerts=a.sum(),
                            wrong=(a != ev).sum(),
                            mean_brier=u["brier_" + e].mean(),
                            prior_brier=((u["prior_" + e] - ev.astype(float)) ** 2).mean(),
                            log_wis=u.log_wis.mean(),
                            raw_wis=u.raw_wis.mean(),
                            cover90=u.raw_coverage90.mean(),
                        )
                    )
    save("sensitivity_descriptive", ext)


if __name__ == "__main__":
    data()
    intervals()
    episodes()
    reportflow()
    supplemental()
