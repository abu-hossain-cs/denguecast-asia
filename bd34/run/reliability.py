"""Development-only conditional rates, abstention, subgroup diagnostics and warning fits."""

import csv
import os
from pathlib import Path

import numpy as np
import pandas as pd
from forecast import D, bd31, cube, data, require
from intake import AUD
from metrics import ci, freq, load, mean, ratio, save
from stability import summarise

from denguecast import bd32, bd33, bd34_gate


def ests(y, a, mask):
    ok = mask & np.isfinite(a + y)
    event = ok & (y == 1)
    neg = ok & (y == 0)
    alert = ok & (a == 1)
    fp = neg & alert
    hit = event & alert
    return {
        "sensitivity": (hit, event),
        "false_alarm": (fp, alert),
        "false_positive": (fp, neg),
        "error": (ok & (a != y), ok),
    }


def pp(x, n, k=8):
    peer = n.sum(-1, keepdims=True) - n
    m = (x.sum(-1, keepdims=True) - x + 0.5) / (peer + 1)
    return np.where((n > 0) & (peer >= 8), (x + k * m) / (n + k), np.nan), m


def policy(quant, vol):
    ev = quant["sensitivity"][1].sum(0)
    al = quant["false_alarm"][1].sum(0)
    totals = quant["error"][1].sum(0)
    neg = totals - ev
    s, f = [pp(u.sum(0), v.sum(0))[0] for u, v in [quant["sensitivity"], quant["false_alarm"]]]
    # The fixed prior has positive Brier whenever both classes occur.
    ok = vol & (ev >= 8) & (neg >= 8) & (totals >= 25) & (al >= 3) & np.isfinite(s + f)
    return ok, ok & (s >= 0.50) & (f <= 0.50), ok & (s >= 0.70) & (f <= 0.30)


def estimates(y, a, vol, names):
    rates = []
    conditions = []
    mat = np.zeros((64, 4, 3), bool)
    masks = {k: np.zeros_like(y, dtype=bool) for k in ["standard", "strict"]}
    ready = bd32._ready(y.shape)
    for h in range(4):
        q = ests(y[:, :, h], a[:, :, h], ready[:, :, h] < bd32.FREEZE.timestamp())
        mat[:, h, :] = np.array(policy(q, vol)).T
        for i in range(0, 44, 4):
            cutoff = pd.Timestamp(bd32.DATES[i], tz=bd32.DHAKA) + pd.Timedelta(hours=7)
            prior = ests(y[:i, :, h], a[:i, :, h], ready[:i, :, h] < cutoff.timestamp())
            support, full, tight = policy(prior, vol)
            masks["standard"][i : i + 4, :, h] = full
            masks["strict"][i : i + 4, :, h] = tight
        for i, name in enumerate(names):
            conditions.append(
                dict(
                    district=name,
                    lead=h + 1,
                    pairs=q["error"][1][:, i].sum(),
                    events=q["sensitivity"][1][:, i].sum(),
                    alerts=q["false_alarm"][1][:, i].sum(),
                    volume=vol[i],
                    eligible=mat[i, h, 0],
                    standard=mat[i, h, 1],
                    strict=mat[i, h, 2],
                )
            )
        for key, (hit, trial) in q.items():
            x, n = hit.sum(0), trial.sum(0)
            raw = ratio(x, n)
            pooled, m = pp(x, n)
            also4 = pp(x, n, 4)[0]
            also16 = pp(x, n, 16)[0]
            for k in (8, 4):
                b = freq(44, k)
                dx, dn = b @ hit, b @ trial
                draws = pp(dx, dn)[0]
                for j, name in enumerate(names):
                    wil = bd31.wilson(x[j], n[j]) or (np.nan, np.nan)
                    vals = draws[:, j]
                    lo, hi = (
                        ci(vals)
                        if q["error"][1][:, j].sum() >= 25 and n[j] > 0
                        else (np.nan, np.nan)
                    )
                    rates.append(
                        dict(
                            block=k,
                            district=name,
                            lead=h + 1,
                            metric=key,
                            x=x[j],
                            n=n[j],
                            raw=raw[j],
                            wilson_lo=wil[0],
                            wilson_hi=wil[1],
                            peer=m[j],
                            pooled=pooled[j],
                            lo=lo,
                            hi=hi,
                            valid=np.isfinite(vals).sum(),
                            strength4=also4[j],
                            strength16=also16[j],
                            sparse=min(
                                q["sensitivity"][1][:, j].sum(),
                                q["false_positive"][1][:, j].sum(),
                            )
                            < 8,
                        )
                    )
    save("reliability", rates)
    save("frozen_support", conditions)
    return masks, mat


def policies(x, probs, events, actions, masks):
    known = np.isfinite(probs + events)
    policy_masks = {
        "all": known,
        "standard": known & masks["standard"],
        "strict": known & masks["strict"],
    }
    for level in (0.1, 0.2):
        policy_masks[f"strict_margin_{level}"] = (
            known & masks["strict"] & (abs(probs - 0.5) >= level)
        )
    losses = {k: cube(x, k, 44) for k in ["log_wis", "raw_wis", "brier_p75"]}
    wrong = np.where(known, events != actions, np.nan)
    records = []

    def use_values(v, keep):
        m = mean(np.where(keep, v, np.nan))
        by_lead = mean(m)
        return float(np.nanmean(by_lead)) if np.isfinite(by_lead).any() else np.nan

    for k, include in policy_masks.items():
        for h in range(5):
            mask = np.ones_like(known)
            if h:
                mask[:] = False
                mask[:, :, h - 1] = True
            paired = known & mask
            sel = include & mask
            withheld = paired & ~sel
            active = sel.any((0, 2))
            n = paired.sum()
            filtered = {key: use_values(v, sel) for key, v in losses.items()}
            numerator = (sel & (actions == 1) & (events == 1)).sum()
            event = (paired & (events == 1)).sum()
            # Fixed, forward-only decision masks. No recalculation from future outcomes.
            den = sel.sum((1, 2))
            err = (sel & (wrong == 1)).sum((1, 2))
            b = freq(44)
            dist = ratio(b @ err, b @ den)
            lo, hi = ci(dist) if (sel.sum(0) >= 25).any() else (np.nan, np.nan)
            records.append(
                dict(
                    policy=k,
                    lead=h,
                    scheduled=mask.sum(),
                    forecast=(np.isfinite(probs) & mask).sum(),
                    paired=n,
                    retained=sel.sum(),
                    retained_fraction=sel.sum() / n,
                    withheld=withheld.sum(),
                    districts_losing_any=withheld.any((0, 2)).sum(),
                    districts_losing_all=(paired.any((0, 2)) & ~active).sum(),
                    districts_retained=active.sum(),
                    withheld_events=(withheld & (events == 1)).sum(),
                    events=event,
                    errors=err.sum(),
                    error_per_retained=ratio(err.sum(), sel.sum()),
                    error_equal_district=use_values(wrong, sel),
                    lo=lo,
                    hi=hi,
                    sensitivity_including_withheld=ratio(numerator, event),
                    **filtered,
                )
            )
    decisions = x.loc[:, ["issue", "target", "district", "lead", "pr_p75", "event_p75"]].copy()
    ix = (x.j.to_numpy(), x.a.to_numpy(), x.lead.to_numpy() - 1)
    decisions["paired"] = known[ix]
    decisions["wrong"] = wrong[ix]
    for policy, include in policy_masks.items():
        decisions[policy] = np.where(known[ix], include[ix].astype(float), np.nan)
    save("withholding_rows", decisions)
    save("abstention", records)
    return policy_masks


def fairness(y, a, x, weekly, pm, mat):
    ok = np.isfinite(y + a)
    flags = ests(y, a, ok)
    for k in ["log_wis", "raw_wis", "brier_p75", "raw_coverage50", "raw_coverage90"]:
        v = cube(x, k, 44)
        flags[k] = (np.nan_to_num(v), ok)
    flags["withheld_standard"] = (ok & ~pm["standard"], ok)
    flags["withheld_strict"] = (ok & ~pm["strict"], ok)
    flags["missing_pair"] = (~ok, np.ones_like(ok))
    flags["missing_forecast"] = (~np.isfinite(a), np.ones_like(ok))
    groups = {
        "Dhaka_minus_others": np.asarray(weekly.columns == "Dhaka"),
        "high_minus_low": (weekly.mean() > weekly.mean().median()).to_numpy(),
    }
    result = []
    for key, (num, den) in flags.items():
        for label, g in groups.items():
            for h in range(5):
                panel = []
                for j in [h - 1] if h else range(4):
                    u, t = num[:, :, j], den[:, :, j]
                    frame = ok[:, :, j] if not key.startswith("missing") else den[:, :, j]
                    incl = (frame.sum(0) >= 25) & (t.sum(0) > 0)
                    b = freq(44)
                    est = ratio(u.sum(0), t.sum(0))
                    boot = ratio(b @ u, b @ t)

                    def avg(arr, condition, incl=incl):
                        mask = condition & incl
                        return (
                            arr[..., mask].mean(-1)
                            if mask.any()
                            else np.full(arr.shape[:-1], np.nan)
                        )

                    panel.append(
                        (
                            avg(est, g),
                            avg(est, ~g),
                            avg(boot, g),
                            avg(boot, ~g),
                            int((incl & g).sum()),
                            int((incl & ~g).sum()),
                        )
                    )
                aa, bb, dd, ee, nga, ngb = [
                    np.mean(arg, axis=0) for arg in zip(*panel, strict=True)
                ]
                ds = dd - ee
                lo, hi = ci(ds)
                result.append(
                    dict(
                        contrast=label,
                        lead=h,
                        metric=key,
                        group1=aa,
                        group2=bb,
                        group1_districts_mean=nga,
                        group2_districts_mean=ngb,
                        difference=aa - bb,
                        absolute_gap=abs(aa - bb),
                        lo=lo,
                        hi=hi,
                        valid=np.isfinite(ds).sum(),
                    )
                )
    save("fairness", result)


def warnings(x, yweekly):
    inst = []
    nref = []
    for h in range(1, 5):
        vals = np.load(D / f"stability/2025_{h}.npz")
        stats = summarise(vals["base"], vals["rep"])
        inst.extend(stats["instability"])
        nref.extend(stats["valid_refits"])
    x = x.copy()
    x["instability"] = inst
    x["usable"] = nref
    p = cube(x, "pr_p75", 44)
    y = cube(x, "event_p75", 44)
    vol = yweekly.loc[:"2024-11-29"].mean().values
    frac = x.groupby(["a", "lead"]).prior_p75.first().unstack().values
    require(frac.shape == (64, 4), "Fraction grid")
    checks = list(
        csv.DictReader((AUD.parents[1] / "bd33/evidence/seasonal.csv").read_text().splitlines())
    )

    def panel():
        return dict(
            p=p,
            events=y,
            volume=vol,
            fraction=frac,
            instability=cube(x, "instability", 44),
            usable_refits=np.nan_to_num(cube(x, "usable", 44)),
        )

    pairs, hist, skips, flow = bd34_gate.development_warnings(
        os.environ["A"],
        Path(os.environ["W"]) / "District-review-Author-20.csv",
        AUD / "selection.csv",
        bd32.DATES,
        panel,
        controls=checks,
    )
    require(set(pairs) == {"RQ2", "RQ3"} and not skips, "Incomplete error model fits")
    save("rq2_flow", flow)
    fitrows = []
    coeff = []
    wrong = bd32.wrong_decision(p, y)
    for key, q in pairs.items():
        include = q.included
        for j in range(5):
            mask = include.copy()
            if j:
                mask[:, :, np.arange(4) != j - 1] = False
            fitrows.append(
                dict(
                    question=key,
                    lead=j,
                    paired=np.isfinite(wrong if not j else wrong[:, :, j - 1]).sum(),
                    fit_rows=mask.sum(),
                    wrong=int(np.nansum(wrong[mask])),
                    correct=int(mask.sum() - np.nansum(wrong[mask])),
                )
            )
        variants = {"M0": q.benchmark}
        if key == "RQ2":
            variants.update(MH=q.mh, raw_sensitivity=q.raw_sensitivity)
        else:
            variants["MI"] = q.augmented
        for label, model in variants.items():
            scale, reg = model.steps[0][1], model.steps[1][1]
            columns = list(bd32.COLUMNS)
            if label != "M0":
                columns += [
                    "history_logit_difference"
                    if label == "MH"
                    else ("raw_r" if label == "raw_sensitivity" else "instability")
                ]
            for i, col in enumerate(columns):
                coeff.append(
                    dict(
                        question=key,
                        model=label,
                        term=col,
                        mean=scale.mean_[i],
                        scale=scale.scale_[i],
                        beta=reg.coef_[0, i],
                        intercept=reg.intercept_[0],
                        iterations=reg.n_iter_[0],
                    )
                )
    save("warning_fits", fitrows)
    save("warning_parameters", coeff)
    snap = []
    for i, j in np.ndindex(frac.shape):
        snap.append(
            dict(
                district=yweekly.columns[i],
                lead=j + 1,
                volume=vol[i],
                event_fraction=frac[i, j],
                r=hist.final[i, j],
                m=hist.final_peer[i, j],
                history=bd33.history_term(hist.final, hist.final_peer)[i, j],
            )
        )
    save("frozen_history", snap)
    np.savez_compressed(
        D / "history_development.npz",
        crossfit=hist.crossfit,
        peer=hist.peer,
        included=pairs["RQ2"].included,
        explanation_mask=pairs["RQ3"].included,
    )
    print(fitrows[0], fitrows[5], flush=True)


def episodes(y):
    rec = []
    for yr in (2024, 2025):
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


if __name__ == "__main__":
    weekly, wx, zc, d = data()
    x = load("base", 2025).query("model=='ensemble'").reset_index(drop=True)
    warnings(x, weekly)
    v = weekly.loc[:"2024-12-31"]
    vol = ((v.count() >= 0.90 * len(v)) & ((v > 0).sum() >= 30) & ((v >= 5).sum() >= 10)).values
    probs = cube(x, "pr_p75", 44)
    events = cube(x, "event_p75", 44)
    actions = np.where(np.isfinite(probs), probs >= 0.50, np.nan)
    masks, mat = estimates(events, actions, vol, v.columns)
    pm = policies(x, probs, events, actions, masks)
    fairness(events, actions, x, v, pm, mat)
    episodes(weekly)
