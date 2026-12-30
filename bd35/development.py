"""v3.5 development. Reuse every forecast and fit decision-error models only."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from inference import coefficient_bootstrap, rank_summary
from panels import (
    CHECKPOINT,
    arrays,
    freeze_rows,
    load,
    maturity,
    need,
    rates,
    regression,
    save,
    sha,
    withholding,
    write,
)

from denguecast import bd32, bd33, bd35


def fit_warnings(first, p, y, vol, fraction):
    model = bd35.fit(p, y, vol, fraction, first)
    x = bd32.benchmark_design(p, vol, fraction)
    w = bd32.wrong_decision(p, y)
    hist = bd32.history(bd32.DATES, w)
    old = bd33.history_term(hist.crossfit, hist.peer)
    ok = hist.valid & np.isfinite(old) & np.isfinite(x).all(-1)

    def fit(z, mask):
        return bd32._logistic(np.column_stack((x[mask], z[mask])), w[mask])

    centered = old.copy()
    for k in range(0, len(p), 4):
        for j in range(4):
            sl = np.s_[k : k + 4, :, j]
            if ok[sl].any():
                centered[sl] -= old[sl][ok[sl]].mean()
    rows = []
    parameters = {}

    def record(name, mask, m):
        obj = regression(m)
        parameters[name] = obj
        rows.append(
            dict(
                model=name,
                fit_rows=mask.sum(),
                wrong=int(w[mask].sum()),
                correct=int((w[mask] == 0).sum()),
                coefficient=obj["beta"][-1] if not name.startswith("M0") else np.nan,
            )
        )

    for label, m in [
        ("M0", model.benchmark),
        ("MH", model.mh),
        ("raw_previous", model.raw_sensitivity),
    ]:
        record(label, model.included, m)
    record("M0_same_year", ok, bd32._logistic(x[ok], w[ok]))
    record("MH_same_year", ok, fit(old, ok))
    record("H_block_lead_demeaned", ok, fit(centered, ok))
    for strength in (4, 16):
        z = bd35.fit(p, y, vol, fraction, first, strength=strength)
        record("MH_strength_" + str(strength), z.included, z.mh)
    for i in range(0, 44, 4):
        for j in range(4):
            k = np.s_[i : i + 4, :, j]
            g = model.included[k]
            yield dict(
                block=i // 4 + 1,
                lead=j + 1,
                first=bd32.DATES[i],
                last=bd32.DATES[i + 3],
                scheduled=g.size,
                unavailable=(~np.isfinite(w[k])).sum(),
                without_history=(np.isfinite(w[k]) & ~g).sum(),
                rows=g.sum(),
                wrong=int(w[k][g].sum()),
                correct=int((w[k][g] == 0).sum()),
            )
    yield rows, parameters, model


def metrics(g):
    y = g.event_p75.eq(1)
    a = g.pr_p75.ge(0.5)
    tp = (y & a).sum()
    fp = (~y & a).sum()
    fn = (y & ~a).sum()
    tn = (~y & ~a).sum()

    def div(x, z):
        return x / z if z else np.nan

    return dict(
        rows=len(g),
        events=y.sum(),
        alerts=a.sum(),
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
        sensitivity=div(tp, tp + fn),
        false_alarm_fraction=div(fp, tp + fp),
        brier_row=g.brier_p75.mean(),
        brier_equal=g.groupby(["lead", "district"])
        .brier_p75.mean()
        .groupby(level=0)
        .mean()
        .mean(),
        probability=g.pr_p75.mean(),
        frequency=y.mean(),
        probability_gap=(g.pr_p75 - g.event_p75).mean(),
        observed_mean=g.obs.mean(),
        prediction_median_mean=g.q11.mean(),
        mean_signed_median_error=(g.q11 - g.obs).mean(),
        median_above=(g.q11 > g.obs).mean(),
        excess_alerts=fp - fn,
    )


def comparisons(t):
    base = []
    monthly = []
    # Both methods use the same input eligibility and observed decisions.
    cols = ["district", "issue", "lead"]
    z = t.loc[t.model.isin(["ensemble", "persistence"]) & t.obs.notna()]
    both = z.groupby(cols)["model"].agg(["size", "nunique"])
    need(
        len(both) > 0 and (both == 2).all().all() and z.pr_p75.notna().all(), "Unpaired alerts"
    )
    for name, g in t[t.model.isin(["ensemble", "persistence"]) & t.obs.notna()].groupby(
        "model"
    ):
        for h in range(5):
            q = g if not h else g[g.lead == h]
            base.append(dict(model=name, lead=h, **metrics(q)))
            for axis in ["issue", "target"]:
                for m, u in q.groupby(q[axis].dt.month):
                    monthly.append(dict(model=name, lead=h, axis=axis, month=m, **metrics(u)))
    return base, monthly


def run(d, out):
    x, y, names, v, f, volume, safe = load(d)
    out.mkdir(parents=True, exist_ok=False)
    a, b, first = arrays(x, 2024)
    p, event, w = arrays(y, 2025)
    save(out, "label_maturity", maturity(x, 2024) + maturity(y, 2025))
    r24, r25 = rates(x, 2024, volume), rates(y, 2025, volume)
    for yr, k in [(2024, r24), (2025, r25)]:
        save(out, f"history_{yr}", freeze_rows(k, names))
    rows = list(fit_warnings(first, p, event, v, f))
    summary, params, model = rows.pop()
    need(
        np.allclose(model.final_r, r25["r"]) and np.allclose(model.final_m, r25["m"]),
        "Final rates",
    )
    old = pd.read_csv(safe("tables/warning_parameters.csv"))
    last = old[(old.question == "RQ2") & (old.model == "MH")].beta.iloc[-1]
    need(abs(params["MH_same_year"]["beta"][-1] - last) < 1e-6, "Same-year check")
    for label, key in [("M0_RQ3", "M0"), ("MI", "MI")]:
        g = old[(old.question == "RQ3") & (old.model == key)]
        params[label] = dict(
            beta=g.beta.to_numpy(),
            mean=g["mean"].to_numpy(),
            scale=g.scale.to_numpy(),
            intercept=g.intercept.iloc[0],
        )
    save(out, "warning_coefficients", summary)
    save(out, "rq2_flow", rows)
    write(
        out / "frozen_warnings.json",
        dict(
            checkpoint=CHECKPOINT,
            names=names,
            volume=v,
            support=volume,
            models=params,
            rates={k: r25[k] for k in ("r", "m", "H", "eligible", "standard", "strict")},
        ),
    )
    save(out, "rank_transfer", [z for k in [8, 4] for z in rank_summary(first, w, k)])
    ab, detail = withholding(y, 2025, r24)
    save(out, "withholding_deployment", ab)
    save(out, "deployment_rows", detail)
    prev = pd.read_csv(safe("tables/abstention.csv"))
    save(out, "withholding_within_year", prev)
    base, monthly = comparisons(y)
    save(out, "alert_comparison", base)
    save(out, "by_month", monthly)
    for key in [
        "paired_2025",
        "scores_2025",
        "weather",
        "conditional_intervals",
        "flow",
        "attribution_by_decision",
        "warning_fits",
        "rank_summary",
        "fairness",
        "group_importance",
        "robustness",
    ]:
        (out / ("v34_" + key + ".csv")).write_bytes(safe("tables/" + key + ".csv").read_bytes())
    print("Decisions and ranks saved. Bootstrapping error regressions.", flush=True)
    results, draws = coefficient_bootstrap(first, p, event, v, f)
    save(out, "coefficient_intervals", results)
    save(out, "coefficient_draws", pd.DataFrame(draws, columns=["fixed_prior", "both_years"]))
    write(out / "receipt.json", {p.name: sha(p) for p in sorted(out.iterdir())})
    print("Completed", results, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.checkpoint, args.output)
