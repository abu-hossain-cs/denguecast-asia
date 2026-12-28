"""Synthetic bank for registered horizons. This CLI never accepts surveillance files."""

import argparse
import hashlib
import json
import subprocess
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from denguecast.evaluate.rolling import BASE, choose, rolling, select
from denguecast.evaluate.scores import alert_metrics, episodes, exceed, paired, repair, wis
from denguecast.features.asof import assemble, fictional
from denguecast.models.bank import DLNM, GLM, TREE, dlnm, ensemble, glm, lightgbm
from denguecast.models.calibration import conformal
from denguecast.process.synthetic import LABEL

TASKS = [("MY", "week", i) for i in (1, 2, 4, 8)] + [
    (c, "month", i) for c in ("MY", "BD") for i in (1, 2)
]
SPECS = {"glm": GLM, "dry_glm": GLM, "dlnm": DLNM, "lgb": TREE, "dry_lgb": TREE}


def key(task):
    return "-".join(map(str, task))


def metrics(held, q):
    s = wis(held.y, q)
    p = exceed(q, held.threshold)
    return {
        **{n: float(np.mean(v)) for n, v in s.items()},
        **alert_metrics(held.y, held.threshold, p),
    }


def run(task, root, grid=False, areas=6, options=None, *, rehearsal=False):
    df, loss = assemble(*task, areas=areas, **(options or {}))
    if rehearsal:
        from denguecast.local.fixture import roundtrip

        df = roundtrip(df)
    out = root / key(task)
    out.mkdir(parents=True, exist_ok=False)
    loss.to_csv(out / "excluded.csv", index=False)
    df.to_parquet(out / "panel.parquet")
    configs = {n: specs if grid else specs[:1] for n, specs in SPECS.items()}
    crossing = {}

    def candidates(train, x, year):
        path = out / str(year)
        path.mkdir()
        results = {}
        for name, specs in configs.items():
            for i, spec in enumerate(specs):
                tag = f"{name}_{i}"
                if name == "dlnm":
                    results[tag] = dlnm(train, x, path / tag, spec)
                elif "glm" in name:
                    results[tag] = glm(train, x, spec, name == "glm")
                else:
                    tree = lightgbm(train, x, spec, weather=name == "lgb")
                    results[tag], bad = repair(tree.predict())
                    crossing[f"{year}-{tag}"] = int(bad.sum())
                    if name == "lgb" and year < 2025:
                        folder = path / tag
                        folder.mkdir()
                        for j, m in enumerate(tree.models):
                            m.save_model(str(folder / f"{j}.txt"))
        with (path / "candidates.npz").open("xb") as f:
            np.savez_compressed(f, **results)
        return results

    bank = rolling(df, candidates)
    winners = {}
    validation = {}
    for name, specs in configs.items():
        tags = [f"{name}_{i}" for i in range(len(specs))]
        winners[name], validation[name] = select(bank, tags)
    for year, (_, preds) in bank.items():
        preds.update({n: preds[tag] for n, tag in winners.items()})
        for n in ("lgb", "glm"):
            preds["matched_dry_" + n] = preds["dry_" + winners[n]]
        preds["ensemble"] = ensemble(preds["glm"], preds["dlnm"], preds["lgb"])
        np.savez_compressed(
            out / str(year) / "selected.npz",
            **{
                n: preds[n]
                for n in [*BASE, *SPECS, "ensemble", "matched_dry_glm", "matched_dry_lgb"]
            },
        )
    decision = choose(bank)
    y = pd.concat([bank[year][0] for year in (2023, 2024)], ignore_index=True)
    summary = {}
    for name in [*BASE, *SPECS, "ensemble", "matched_dry_glm", "matched_dry_lgb"]:
        q = np.vstack([bank[year][1][name] for year in (2023, 2024)])
        ref = np.vstack([bank[year][1]["seasonal"] for year in (2023, 2024)])
        score = metrics(y, q)
        score["paired"] = paired(
            pd.DataFrame(
                {
                    "end": y.end,
                    "candidate": wis(y.y, q)["wis"],
                    "reference": wis(y.y, ref)["wis"],
                }
            ),
            task[1],
        )
        # Exercise every adjustment path using design dates only, without forecasting
        # any protected target. Retain adjustment metadata only.
        cal, pred = bank[2025]
        overlays = []
        for cutoff in (date(2025, 11, 8), date(2026, 4, 1)):
            example, missing = conformal(
                cal, pred[name], pred[name][:1], cutoff, score["coverage90"]
            )
            if (np.diff(example) < 0).any():
                raise ValueError("Non-nested recalibration")
            overlays.append({"as_of": str(cutoff), "unsupported": missing})
        score["adjustment_checks"] = overlays
        summary[name] = score
    obj = {
        "dataset": LABEL,
        "purpose": "software verification only",
        "task": task,
        "grid": configs,
        "seed": 42,
        "crossings": crossing,
        "winners": winners,
        "selection": decision,
        "validation_search": validation,
        "validation_checks": summary,
        "n_validation": len(y),
        "n_calibration": len(bank[2025][0]),
        "signature": list(df.columns),
        "sha256": hashlib.sha256((out / "panel.parquet").read_bytes()).hexdigest(),
    }
    (out / "audit.json").write_text(json.dumps(obj, indent=2, allow_nan=False))
    print(key(task), "synthetic checks complete", flush=True)
    return key(task)


def load_panel(root, task):
    if task not in TASKS:
        raise PermissionError("Unknown fixture")
    folder = root / key(task)
    audit = json.loads((folder / "audit.json").read_text())
    if (
        audit.get("dataset") != LABEL
        or audit.get("purpose") != "software verification only"
        or audit.get("task") != list(task)
    ):
        raise PermissionError("Unverified synthetic manifest")
    path = folder / "panel.parquet"
    if hashlib.sha256(path.read_bytes()).hexdigest() != audit.get("sha256"):
        raise PermissionError("Changed synthetic panel")
    df = pd.read_parquet(path)
    fictional(df)
    return df


def collect(root, task, year):
    if year not in (2023, 2024, 2025):
        raise PermissionError("Only synthetic development years")
    folder = root / key(task)
    df = load_panel(root, task)
    held = df[df.end.map(lambda d: d.year == year)].reset_index(drop=True)
    with np.load(folder / str(year) / "selected.npz") as data:
        pred = dict(data)
    return held, pred


def all_tasks(root, workers=2, grid=False):
    root.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(workers) as pool:
        jobs = [pool.submit(run, task, root, grid) for task in TASKS]
        complete = [j.result() for j in jobs]
    checks = {}
    for c, u in (("MY", "week"), ("MY", "month"), ("BD", "month")):
        joined = []
        for task in TASKS:
            if task[:2] != (c, u):
                continue
            for year in (2023, 2024):
                df, q = collect(root, task, year)
                joined.append(df.assign(p=exceed(q["ensemble"], df.threshold)))
        checks[c + "-" + u] = episodes(pd.concat(joined))
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    (root / "run.json").write_text(
        json.dumps(
            {
                "dataset": LABEL,
                "revision": rev,
                "tasks": complete,
                "grid": grid,
                "episode_checks": checks,
                "weekly_job": False,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--grid", action="store_true", help="Exercise the entire registered grid")
    args = ap.parse_args()
    all_tasks(args.out, args.workers, args.grid)
