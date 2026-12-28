"""Prespecified weather contrast on complete fictional Malaysian state-weeks."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from denguecast.evaluate.bank_audit import audit_task
from denguecast.evaluate.rolling import folds
from denguecast.evaluate.scores import paired, repair, weekly_summary, wis
from denguecast.features.asof import assemble
from denguecast.models.bank import dlnm, ensemble, glm, lightgbm
from denguecast.models.experiment import collect, key, load_panel
from denguecast.process.synthetic import LABEL

LEADS = (1, 2, 4, 8)


def compare(frame):
    """Paired losses, then ratios of means by year and lead, then equal averages."""
    keys = ["area", "end"]
    if (
        set(frame.lead) != set(LEADS)
        or set(frame.country) != {"MY"}
        or set(frame.unit) != {"week"}
        or frame.duplicated([*keys, "lead"]).any()
        or set(d.year for d in frame.end) != {2023, 2024}
        or frame[[*keys, "y", "candidate", "reference"]].isna().any().any()
        or any(d.weekday() != 5 for d in frame.end)
    ):
        raise ValueError("Unique Malaysian validation pairs required")
    groups = frame.groupby(keys)
    if (groups.y.nunique() != 1).any():
        raise ValueError("Target differs across leads")
    common = frame[groups.lead.transform("size") == 4]
    if set(d.year for d in common.end) != {2023, 2024}:
        raise ValueError("No common support for one or both folds")
    result = weekly_summary(common)
    detail = {}
    ratios = []
    for lead, f in common.groupby("lead"):
        annual = {}
        for year, g in f.groupby(f.end.map(lambda d: d.year)):
            a, b = float(g.candidate.mean()), float(g.reference.mean())
            rel = a / b if b else None
            annual[int(year)] = {
                "state_weeks": len(g),
                "weather": a,
                "no_weather": b,
                "relative": rel,
                "difference": a - b,
            }
            ratios.append(rel)
        detail[int(lead)] = {"folds": annual, "paired": paired(f, "week")}
    # Report the point estimate even when block support is too short for an interval.
    result["relative"] = None if None in ratios else float(np.mean(ratios))
    return {
        "summary": result,
        "leads": detail,
        "common_state_weeks": len(common) // 4,
        "excluded_lead_rows": len(frame) - len(common),
    }


def _extra_delay(task, audit, panel, out, extra):
    """Refit each pair at the main settings and align to the main panel."""
    fixed = {
        name: audit["grid"][name][int(audit["winners"][name].split("_")[-1])]
        for name in ("glm", "lgb", "dlnm")
    }
    shifted, _ = assemble(*task, areas=panel.area.nunique(), extra=extra)
    rows = []
    for fold in folds(shifted):
        if fold.year == 2025:
            continue
        held = fold.held.merge(
            panel[["area", "end", "y"]], on=["area", "end", "y"], validate="one_to_one"
        )
        train = fold.train
        test = held.drop(columns=["y", "mature"])
        path = out / key(task) / str(fold.year)
        scores = held[["country", "unit", "area", "end", "lead", "y"]].copy()
        for weather, arm in ((True, "candidate"), (False, "reference")):
            q = ensemble(
                glm(train, test, fixed["glm"], weather=weather),
                dlnm(train, test, path / arm, fixed["dlnm"], weather=weather),
                repair(lightgbm(train, test, fixed["lgb"], weather=weather).predict())[0],
            )
            scores[arm] = wis(held.y, q)["wis"]
        rows.append(scores)
    return rows


def run(root, out, *, delays=False):
    """Audit the full weather bank, refit the matched GAM and seal 2025 predictions."""
    run_info = json.loads((root / "run.json").read_text())
    if run_info.get("dataset") != LABEL or run_info.get("grid") is not True:
        raise PermissionError("Full synthetic grid required")
    out.mkdir(parents=True, exist_ok=False)
    scored = []
    provenance = {}
    stress = {extra: [] for extra in ((1, 2) if delays else ())}
    for lead in LEADS:
        task = ("MY", "week", lead)
        audit = json.loads((root / key(task) / "audit.json").read_text())
        audit_task(root, task, audit)
        provenance[key(task)] = audit["sha256"]
        panel = load_panel(root, task)
        for extra, records in stress.items():
            records.extend(_extra_delay(task, audit, panel, out / f"delay{extra}", extra))
        for fold in folds(panel):
            target, pred = collect(root, task, fold.year)
            if not target.equals(fold.held):
                raise ValueError("Misaligned archived predictions")
            path = out / key(task) / str(fold.year)
            dry = dlnm(fold.train, target.drop(columns=["mature", "y"]), path, weather=False)
            matched = ensemble(pred["matched_dry_glm"], dry, pred["matched_dry_lgb"])
            np.savez_compressed(path / "matched.npz", dry_gam=dry, no_weather=matched)
            if fold.year in (2023, 2024):
                scored.append(
                    target[["country", "unit", "area", "end", "lead", "y"]].assign(
                        candidate=wis(target.y, pred["ensemble"])["wis"],
                        reference=wis(target.y, matched)["wis"],
                    )
                )
    report = {
        "dataset": LABEL,
        "purpose": "software verification only",
        "panel_sha256": provenance,
        "scored_years": [2023, 2024],
        "unscored_years": [2025],
        **compare(pd.concat(scored, ignore_index=True)),
    }
    for extra, records in stress.items():
        result = compare(pd.concat(records, ignore_index=True))
        result["lost_state_weeks"] = report["common_state_weeks"] - result["common_state_weeks"]
        report[f"extra_{extra}"] = result
    (out / "comparison.json").write_text(json.dumps(report, allow_nan=False, indent=2))
    print("Synthetic comparison complete. Four leads, two validation folds, one unscored bank.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bank", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--delays", action="store_true", help="Check both longer delays")
    args = ap.parse_args()
    run(args.bank, args.out, delays=args.delays)
