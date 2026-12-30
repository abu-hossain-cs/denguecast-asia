"""Single guarded evaluation command. Dry mode uses only the saved development checkpoint."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from development import comparisons
from gate import ROOT, authorize, dispatch
from inference import rank_summary
from panels import (
    KEY,
    arrays,
    clocks,
    load,
    need,
    panel,
    probability,
    rates,
    save,
    sha,
    withholding,
    write,
)
from sklearn.metrics import average_precision_score, roc_auc_score
from statsmodels.stats.multitest import multipletests

from denguecast import bd32, bd33

for key in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[key] = "1"
sys.path.insert(0, str(ROOT / "bd34" / "run"))

FAMILY = ("ensemble_seasonal", "ensemble_mean4", "MH_M0", "tree_persistence")
FROZEN = "546205e66188fe4db2ab1640b8dc013669dae9a035ef0ea14b05b18776d801d1"


def holm(records):
    need(len(records) == 4 and set(records) == set(FAMILY), "Holm family")
    p = np.array([records[k] for k in FAMILY], dtype=float)
    observed = np.isfinite(p)
    need(np.all((p[observed] >= 0) & (p[observed] <= 1)), "Invalid p")
    vals = multipletests(np.where(observed, p, 1), method="holm")[1]
    return [
        dict(
            comparison=k,
            p=p[i],
            adjusted=vals[i] if observed[i] else None,
            suppressed=not observed[i],
        )
        for i, k in enumerate(FAMILY)
    ]


def warning_battery(t, yr, explanations, pars, vol, prior, save_to):
    """Only reserved outcomes or synthetic fixtures may be scored here."""
    from metrics import pair

    need(yr == 2026, "Later comparison only")
    x = t[t.model == "ensemble"].merge(
        explanations[KEY + ["instability", "valid_refits"]],
        on=KEY,
        how="left",
        validate="one_to_one",
    )
    p, e, w = arrays(x, yr)
    frac = (
        x.groupby(["a", "lead"])
        .prior_p75.first()
        .unstack()
        .reindex(index=range(64), columns=range(1, 5))
        .values
    )
    design = bd32.benchmark_design(p, vol, frac)
    term = np.broadcast_to(prior["H"], w.shape)
    raw = np.broadcast_to(prior["r"], w.shape)
    peers = np.broadcast_to(prior["m"], w.shape)
    inst = panel(x, "instability", yr)
    inst[~(panel(x, "valid_refits", yr) >= 16)] = np.nan
    details = []
    measures = []
    bins = []
    frozen = pars["models"]
    preds = {}
    pairs = [
        ("MH_M0", "M0", "MH", term),
        ("raw_M0", "M0", "raw_previous", raw),
        ("v34_M0", "M0_same_year", "MH_same_year", term),
        ("MI_M0", "M0_RQ3", "MI", inst),
    ]
    for name, m0, add, z in pairs:
        xx = np.concatenate([design, z[..., None]], axis=-1)
        cand = probability(frozen[add], xx)
        ref = probability(frozen[m0], design)
        same = np.isfinite(cand + ref + w)
        preds[name] = np.stack([np.where(same, cand, np.nan), np.where(same, ref, np.nan)])
        for label, q in [(add, cand), (m0, ref)]:
            a = w[same]
            b = q[same]
            ok = len(np.unique(a)) == 2
            measures.append(
                dict(
                    pair=name,
                    model=label,
                    paired=len(a),
                    wrong=a.sum(),
                    excluded=np.isfinite(w).sum() - len(a),
                    roc_auc=roc_auc_score(a, b) if ok else np.nan,
                    average_precision=average_precision_score(a, b) if ok else np.nan,
                )
            )
            for k in range(5):
                ix = np.minimum((b * 5).astype(int), 4) == k
                bins.append(
                    dict(
                        pair=name,
                        model=label,
                        bin=k + 1,
                        n=ix.sum(),
                        interpret=ix.sum() >= 10,
                        predicted=b[ix].mean() if ix.any() else np.nan,
                        observed=a[ix].mean() if ix.any() else np.nan,
                    )
                )
    # Compare different shrinkage strengths with the same fit recipe and later masks.
    for strength in [4, 16]:
        rr = (prior["wrong"] + strength * prior["m"]) / (prior["n"] + strength)
        hh = bd33.history_term(rr, prior["m"])
        alternative = np.broadcast_to(hh, w.shape)
        xx = np.concatenate([design, alternative[..., None]], axis=-1)
        name = f"MH_strength_{strength}"
        preds[name] = np.stack(
            [probability(frozen[name], xx), probability(frozen["M0"], design)]
        )
    preds["pooled_peer"] = np.stack([raw, peers])
    for name, (a, b) in preds.items():
        for block in (8, 4, 12):
            rows, _ = pair((a - w) ** 2, (b - w) ** 2, block)
            details.extend(dict(comparison=name, **r) for r in rows)
    if save_to is not None:
        for name, data in [
            ("warning_brier", details),
            ("warning_discrimination", measures),
            ("warning_calibration", bins),
        ]:
            save(save_to, name, data, "reserved retrospective")
        np.savez_compressed(save_to / "warning_predictions.npz", **preds)
    return next(
        row.get("p")
        for row in details
        if row["comparison"] == "MH_M0" and row["block"] == 8 and row["lead"] == 0
    )


def assess(t, year, previous, vol, volume, prior, out, explanations=None, pars=None):
    from metrics import pair

    stage = "development dry run" if year == 2025 else "reserved retrospective"
    clocks(t, year)
    _, _, wrong = arrays(t, year)
    need(
        tuple(t.groupby("a").district.first()) == tuple(previous.groupby("a").district.first()),
        "District mismatch",
    )
    before = arrays(previous, year - 1)[2]
    for k in ("r", "m", "H", "standard", "strict"):
        need(
            np.allclose(rates(previous, year - 1, volume)[k], prior[k], equal_nan=True),
            "History mismatch",
        )
    save(
        out, "rank_transfer", [r for k in (8, 4) for r in rank_summary(before, wrong, k)], stage
    )
    kept, detail = withholding(t, year, prior)
    save(out, "withholding", kept, stage)
    save(out, "deployment_rows", detail, stage)
    scores, monthly = comparisons(t)
    save(out, "alerts", scores, stage)
    save(out, "monthly", monthly, stage)
    table = []
    tests = {}
    for m, ref in [
        ("ensemble", "persistence"),
        ("ensemble", "seasonal"),
        ("ensemble", "mean4"),
        ("tree", "persistence"),
    ]:
        for metric in ["log_wis", "raw_wis", "brier_p75"]:
            a, b = [panel(t[t.model == model], metric, year) for model in [m, ref]]
            for block in (8,) if metric == "brier_p75" else (8, 4, 12):
                rows, _ = pair(a, b, block)
                table.extend(dict(model=m, baseline=ref, metric=metric, **row) for row in rows)
                if (
                    block == 8
                    and metric == "log_wis"
                    and (m, ref) != ("ensemble", "persistence")
                ):
                    tests[m + "_" + ref] = rows[0].get("p")
    save(out, "contrasts", table, stage)
    if year == 2025:
        need(
            pars is None and explanations is None,
            "Never evaluate a fitted warning model on its fit year",
        )
        print("2025 substituted. Later warning scoring and Holm inference withheld.")
    else:
        tests["MH_M0"] = warning_battery(t, year, explanations, pars, vol, prior, out)
        save(out, "holm", holm(tests), stage)
    return len(table)


def frozen(root):
    z = root / "derived" / "frozen_warnings.json"
    need(sha(z) == FROZEN, "Frozen parameters changed")
    return json.loads(z.read_text())


def dry(root):
    x, y, names, v, f, vol, safe = load(root / "run")
    prior = rates(x, 2024, vol)
    out = root / "dry-run"
    number = 1
    while out.exists():
        number += 1
        out = root / f"dry-run-{number}"
    out.mkdir(exist_ok=False)
    os.environ["D"] = str(out)
    print("DEVELOPMENT DRY RUN | input verified against v3.4 checkpoint")
    size = assess(y, 2025, x, v, vol, prior, out)
    run = pd.read_csv(out / "contrasts.csv")
    fixed = pd.read_csv(safe("tables/paired_2025.csv"))
    keys = ["model", "baseline", "metric", "lead", "block"]
    merge = run.merge(fixed, on=keys, validate="one_to_one")
    need(len(merge) == size == 140, "Missing paired row")
    for col in ["candidate", "reference", "difference", "lower", "upper", "used", "ratio"]:
        need(
            np.allclose(
                merge[col + "_x"], merge[col + "_y"], atol=1e-9, rtol=1e-9, equal_nan=True
            ),
            "Score replay " + col,
        )
    frozen_params = frozen(root)
    need(
        frozen_params["names"] == names and np.allclose(frozen_params["volume"], v),
        "Frozen district order",
    )
    for table, original in [
        ("withholding", "withholding_deployment"),
        ("rank_transfer", "rank_transfer"),
        ("alerts", "alert_comparison"),
        ("monthly", "by_month"),
        ("deployment_rows", "deployment_rows"),
    ]:
        a = pd.read_csv(out / (table + ".csv"))
        b = pd.read_csv(root / "derived" / (original + ".csv"))
        pd.testing.assert_frame_equal(
            a.drop(columns="stage"), b.drop(columns="stage"), check_exact=True
        )
    print(len(merge), "paired comparisons reproduced including suppressed intervals.")
    print("Withholding, ranks, alert and monthly tables matched. Forecast fits 0.")
    print("No reserved input, in-sample warning performance, recalibration or publication.")
    print("PASS")


def reserved(root, revision):
    # Gate first, including when invoked directly instead of through the CLI.
    need(authorize(root) == revision, "Evidence changed")
    frozen_parameters = frozen(root)
    x, y, names, v, f, vol, safe = load(root / "run")
    need(
        names == frozen_parameters["names"]
        and np.allclose(v, frozen_parameters["volume"])
        and np.array_equal(vol, frozen_parameters["support"]),
        "District order and volume",
    )
    out = root / "reserved-analysis"
    out.mkdir(exist_ok=False)
    os.environ["D"] = str(out)
    from later import produce

    fresh, explain, volume_panel = produce(root, out, revision, names)
    prior = {k: np.asarray(vv) for k, vv in frozen_parameters["rates"].items()}
    historical = rates(y, 2025, vol)
    for key in ("n", "wrong"):
        prior[key] = historical[key]
    assess(fresh, 2026, y, v, vol, prior, out, explain, frozen_parameters)
    from later import follow_up

    follow_up(fresh, historical, volume_panel, out)
    write(
        out / "complete.json",
        dict(
            revision=revision,
            files={
                str(p.relative_to(out)): sha(p) for p in sorted(out.rglob("*")) if p.is_file()
            },
        ),
    )


def main():
    os.umask(0o077)
    a = argparse.ArgumentParser(description="Protocol v3.5, local files only")
    a.add_argument("--mode", choices=["dry-run", "reserved"], required=True)
    a.add_argument("--root", type=Path, required=True)
    args = a.parse_args()
    root = args.root.resolve()
    need(not root.is_relative_to(ROOT), "Private files belong outside the repository")
    try:
        dispatch(args.mode, root, dry, reserved)
    except PermissionError as exc:
        raise SystemExit(f"SEALED | {exc}") from None


if __name__ == "__main__":
    main()
