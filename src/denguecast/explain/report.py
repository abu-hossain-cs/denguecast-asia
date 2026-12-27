"""Local checks and a deliberately fictional, validation-only website export."""

import argparse
import json
from datetime import date
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from denguecast.evaluate.rolling import folds, reference
from denguecast.evaluate.scores import exceed, repair, wis
from denguecast.explain.analysis import (
    ale,
    examples,
    group,
    permute,
    probability_shap,
    row_draws,
    stability,
    stability_bands,
    tree_shap,
)
from denguecast.features.asof import REGIONS, synthetic_panel
from denguecast.models.bank import Trees, design, dlnm, ensemble, glm, lightgbm
from denguecast.models.experiment import TASKS, collect, key
from denguecast.process.synthetic import LABEL


def task_info(root, task, year):
    folder = root / key(task)
    audit = json.loads((folder / "audit.json").read_text())
    if audit["dataset"] != LABEL or year not in (2023, 2024):
        raise PermissionError
    winners = audit["winners"]
    data = pd.read_parquet(folder / "panel.parquet")
    fold = next(f for f in folds(data) if f.year == year)
    x, z = design(fold.train, fold.held, tree=True)
    loc = folder / str(year) / winners["lgb"]
    tree = Trees(
        [lgb.Booster(model_file=str(loc / f"{i}.txt")) for i in range(23)], x, z, False
    )
    specs = {n: audit["grid"][n][int(t.split("_")[-1])] for n, t in winners.items()}
    return fold, tree, audit, specs


def explain_alert(root, task, row, folder):
    fold, tree, audit, specs = task_info(root, task, row.end.year)
    model = audit["selection"]
    train = fold.train
    exclude = {
        "y",
        "mature",
        "country",
        "end",
        "issue",
        "dataset",
        "population",
        "threshold",
        "unit",
        "lead",
        "case_end",
        "weather_end",
        "history_n",
    }
    cols = [v for v in train if v not in exclude]

    def forward(x):
        z = x.assign(dataset=LABEL, issue=row.issue, end=row.end, unit=row.unit, lead=row.lead)
        if model == "seasonal":
            return reference(train, z, "seasonal")
        _, features = design(train, z, tree=True)
        a = repair(tree.predict(features))[0]
        if model == "lgb":
            return a
        # Reconstruct the frozen GAM from exactly the same training snapshot.
        b = dlnm(train, z, folder, specs["dlnm"])
        if model == "dlnm":
            return b
        return ensemble(glm(train, z, specs["glm"]), b, a)

    answer = probability_shap(train[cols], row[cols], forward, row.threshold)
    if not np.isclose(answer["probability"], row.p, atol=1e-6):
        raise ValueError("Alert explanation mismatches archived probability")
    return answer


def by_lag(raw):
    d = {}
    for c in raw:
        if "_g" in c:
            name = group(c) + " " + c.split("_g")[1]
            d[name] = d.get(name, 0) + raw[c]
    return pd.DataFrame(d)


def export_task(root, task, details):
    country, unit, lead = task
    anchor = date(2024, 9, 28 if unit == "week" else 30)
    fold, tree, audit, specs = task_info(root, task, 2024)
    test, pred = collect(root, task, 2024)
    if not np.allclose(repair(tree.predict())[0], pred["lgb"]):
        raise ValueError("Bank mismatch")
    base, raw, grouped = tree_shap(tree)
    lag = by_lag(raw)
    early, earlier, _, _ = task_info(root, task, 2023)
    both = pd.concat([early.held, test], ignore_index=True)
    lag = pd.concat([by_lag(tree_shap(earlier)[1]), lag], ignore_index=True)
    means = lag.abs().mean()
    q = pred["ensemble"]
    p = exceed(q, test.threshold)
    ale_curves = {n: ale([earlier, tree], n, row_draws(both)) for n in ("temp_g1", "rain_g1")}
    records = []
    for i, row in test[test.issue == anchor].iterrows():
        n = int(row.area.split("-")[-1])
        panel = synthetic_panel(country, unit, row.area, n)
        history = [
            e.count(anchor) if e.end <= row.case_end else None
            for e in panel.entries
            if e.end <= anchor
        ][-12:]
        train = fold.train
        normal = train[train.area == row.area]
        anomaly = {
            k: round(float(row[k] - normal[k].mean()), 2)
            for k in ("rain_g1", "temp_g1", "humidity_g1")
        }
        contributions = grouped.loc[i]
        previous = grouped[(test.area == row.area) & (test.end < row.end)]
        unusual = bool(contributions.abs().idxmax() != previous.abs().mean().idxmax())
        records.append(
            dict(
                name=REGIONS[n + (6 if country == "BD" else 0)],
                end=str(row.end),
                issue=str(row.issue),
                history=history,
                threshold=round(row.threshold, 2),
                quantiles=np.round(q[i, [2, 6, 11, 16, 20]], 2).tolist(),
                prob=round(float(p[i]), 5),
                drivers=contributions.round(4).to_dict(),
                base=round(base, 4),
                unusual=unusual,
                ranking=raw.loc[i].abs().nlargest(3).index.tolist(),
                anomaly=anomaly,
                components=[float(pred[k][i, 11]) for k in ("glm", "dlnm", "lgb")],
            )
        )
    if len(records) != 6:
        raise ValueError("Expected six fictional areas")
    record = {}
    for label, values in pred.items():
        if label not in ("seasonal", "ensemble", "glm", "dlnm", "lgb"):
            continue
        scores = wis(test.y, values)
        record[label] = {k: round(float(v.mean()), 5) for k, v in scores.items()}
    details["training_background"] = min(256, len(fold.train))
    details["ensemble_components"] = {
        n: float(pred[n][:, 11].mean() / 3) for n in ("glm", "dlnm", "lgb")
    }
    return dict(
        areas=records,
        ale=ale_curves,
        scores=record,
        heat=means.to_dict(),
        n=len(test),
        lead=lead,
    ), lag.assign(end=both.end).groupby("end").agg(lambda s: s.abs().mean())


def diagnostics(root, task, out):
    """Validation-only explanation tests, with the model picked by validation."""
    samples = []
    magnitudes = []
    strata = {}
    check = {}
    for year in (2023, 2024):
        f, tree, a, specs = task_info(root, task, year)
        held, pred = collect(root, task, year)
        _, raw, g = tree_shap(tree)
        alert = exceed(pred[a["selection"]], held.threshold)
        samples.append(held.assign(p=alert))
        imp = by_lag(raw)
        magnitudes.append(imp.abs().mean())
        strata[str(year)] = g.abs().groupby(held.y > held.threshold).mean().to_dict("index")
        if year == 2024:
            check["permutations"] = permute(tree, held)
            shuffled = f.train.assign(y=f.train.y.sample(frac=1, random_state=42).to_numpy())
            diagnostic = lightgbm(shuffled, held, specs["lgb"])
            check["shuffled_importance"] = tree_shap(diagnostic)[2].abs().mean().to_dict()
            check["original_importance"] = g.abs().mean().to_dict()
            folder = root / key(task) / str(year) / a["winners"]["dlnm"]
            compare = {}
            for name, title in [("temp", "Temperature"), ("rain", "Precipitation")]:
                r = pd.read_csv(folder / f"{name}.csv")
                curves = np.array(
                    [
                        r[f"lag{i}"].abs().mean()
                        for i in range(1, 13 if task[1] == "week" else 4)
                    ]
                )
                compare.update(
                    {
                        title + " " + str(i + 1): float(v.mean())
                        for i, v in enumerate(np.split(curves, 3))
                    }
                )
            check["lag_comparison"] = stability(imp.abs().mean(), pd.Series(compare))
    check["year_stability"] = stability(*magnitudes)
    check["by_event"] = strata
    check["model"] = a["selection"]
    rows = pd.concat(samples)
    check["examples"] = []
    for label, examples_df in examples(rows):
        for _, r in examples_df.iterrows():
            result = explain_alert(root, task, r, out / key(task) / label / str(r.end) / r.area)
            check["examples"].append(
                {
                    "class": label,
                    "area": r.area,
                    "end": str(r.end),
                    "issue": str(r.issue),
                    "threshold": r.threshold,
                    "y": r.y,
                    **result,
                }
            )
    return check


def build(root, out, deep=True):
    out.mkdir(exist_ok=False, parents=True)
    dashboard = {"dataset": LABEL, "banner": "DEMO - SYNTHETIC DATA", "tasks": {}}
    panels = {}
    details = {}
    for task in TASKS:
        info = {}
        dashboard["tasks"][key(task)], panels[task] = export_task(root, task, info)
        details[key(task)] = info
        print("Synthetic export", key(task), flush=True)
    for h in (1, 2):
        a, b = [panels[c, "month", h] for c in ("MY", "BD")]
        if not a.index.equals(b.index):
            raise ValueError("Unpaired months")
        details[f"stability-{h}"] = {
            "ranks": stability(a.mean(), b.mean()),
            "bands": stability_bands(a, b, a.index, "month"),
        }
    (out / "latest.json").write_text(
        json.dumps(dashboard, allow_nan=False, separators=(",", ":")) + "\n"
    )
    if deep:
        for task in (("BD", "month", 1), ("MY", "week", 4)):
            details[key(task)]["diagnostics"] = diagnostics(root, task, out)
            print("Synthetic diagnostics", key(task), flush=True)
    (out / "checks.json").write_text(json.dumps(details, indent=2, allow_nan=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--preview-only", action="store_true")
    a = p.parse_args()
    build(a.run, a.out, not a.preview_only)
