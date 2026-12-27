"""Check a generated full synthetic run and emit an inventory without performance values."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from denguecast.evaluate.rolling import BASE
from denguecast.models.experiment import SPECS, TASKS, key
from denguecast.process.synthetic import LABEL


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixture(path):
    obj = json.loads(path.read_text())
    require(obj.get("dataset") == LABEL, "Unmarked fixture")
    return obj


def check_matrix(q, n):
    require(q.shape == (n, 23), "Wrong quantile dimensions")
    require(np.isfinite(q).all() and (q >= 0).all(), "Invalid count prediction")
    require((np.diff(q, axis=1) >= 0).all(), "Crossing after repair")


def verify(root, deep, stress, transfer, preview):
    meta = fixture(root / "run.json")
    keys = list(map(key, TASKS))
    require(meta["grid"] and meta["tasks"] == keys and not meta["weekly_job"], "Run scope")
    site = fixture(deep / "latest.json")
    require(site["banner"] == "DEMO - SYNTHETIC DATA", "Missing warning")
    require(digest(deep / "latest.json") == digest(preview), "Preview differs")
    experiments = fixture(transfer / "checks.json")
    variants = fixture(stress / "checks.json")
    info = json.loads((deep / "checks.json").read_text())
    tags = {f"{n}_{i}" for n, settings in SPECS.items() for i in range(len(settings))}
    selected = {*BASE, *SPECS, "ensemble", "matched_dry_glm", "matched_dry_lgb"}
    expected = {
        f"{name}{y}"
        for y in [2023, 2024]
        for name in (
            "delay1",
            "delay2",
            "threshold1",
            "threshold1.5",
            "land_fixture",
            "exclude",
        )
    }
    evidence = {}
    examples = []
    for task in TASKS:
        code = key(task)
        path = root / code
        audit = fixture(path / "audit.json")
        require(tuple(audit["task"]) == task and audit["seed"] == 42, code)
        require(digest(path / "panel.parquet") == audit["sha256"], "Panel checksum")
        require(set(audit["validation_checks"]) == selected, "Incomplete scoring")
        evidence[code] = digest(path / "audit.json")
        require(set(variants[code]) == expected, "Incomplete stress run")
        require(len(site["tasks"][code]["areas"]) == 6, "Area count")
        require(info[code]["training_background"] == 256, "SHAP sample")
        for year in ("2023", "2024", "2025"):
            for name, labels in (("candidates", tags), ("selected", selected)):
                with np.load(path / year / f"{name}.npz", allow_pickle=False) as bank:
                    require(set(bank.files) == labels, f"Missing {name}")
                    for label in labels:
                        check_matrix(bank[label], 312 if task[1] == "week" else 72)
        if code in {"MY-week-4", "BD-month-1"}:
            checks = info[code]["diagnostics"]
            require(checks["permutations"] and checks["shuffled_importance"], "Diagnostics")
            for example in checks["examples"]:
                total = example["base"] + sum(example["contributions"].values())
                require(abs(total - example["probability"]) < 1e-6, "Probability additivity")
                examples.append(example["class"])
    for lead in (1, 2):
        require("bands" in info[f"stability-{lead}"], "Stability missing")
    require(set(experiments["fallback"]) == {f"SYN-MY-{i}" for i in range(6)}, "Fallback")
    for route in ("MY-BD", "BD-MY"):
        for lead in (1, 2):
            arm = experiments["directions"][f"{route}-{lead}"]
            require(all("local" in arm[y] for y in ("2023", "2024")), "Local reference")
            maps = arm["frozen_maps"]
            require(
                len(maps) == 2
                and all(a["available"] and a["coefficients"][1] >= 0 for a in maps),
                "Adaptation checks",
            )
    return {
        "dataset": LABEL,
        "purpose": "Software checks only. No scientific results.",
        "model_revision": meta["revision"],
        "tasks": keys,
        "years": [2023, 2024, 2025],
        "candidate_matrices": len(tags) * 3 * len(keys),
        "selected_and_reference_matrices": len(selected) * 3 * len(keys),
        "quantiles_per_row": 23,
        "stress_task_year_checks": len(expected) * len(keys),
        "monthly_direction_lead_checks": len(experiments["directions"]),
        "one_setting_fallback_checks": len(experiments["fallback"]),
        "additive_explanation_checks": len(examples),
        "classes_present": sorted(set(examples)),
        "weekly_job": False,
        "audit_sha256": evidence,
        "preview_sha256": digest(preview),
        "checks_sha256": {
            k: digest(d / "checks.json")
            for k, d in [
                ("sensitivity", stress),
                ("explanations", deep),
                ("transfer", transfer),
            ]
        },
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "deep", "stress", "transfer", "preview"):
        cli.add_argument(name, type=Path)
    print(json.dumps(verify(**vars(cli.parse_args())), indent=2))
