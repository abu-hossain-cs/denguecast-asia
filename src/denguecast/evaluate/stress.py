"""Rerun settings fixed on the main task. Report common targets and all losses."""

import json
from pathlib import Path

from denguecast.evaluate.rolling import folds, reference, relative
from denguecast.evaluate.scores import alert_metrics, exceed, repair
from denguecast.features.asof import assemble
from denguecast.models.bank import dlnm, ensemble, glm, lightgbm
from denguecast.models.experiment import collect, key

SCENARIOS = {
    "delay1": {"extra": 1},
    "delay2": {"extra": 2},
    "threshold1": {"sigma": 1.0},
    "threshold1.5": {"sigma": 1.5},
    "land_fixture": {"land": True},
    "exclude": {"exclude": (2020, 2021)},
}


def sensitivity(root, task, out):
    audit = json.loads((root / key(task) / "audit.json").read_text())
    fixed = {
        n: audit["grid"][n][int(tag.split("_")[-1])] for n, tag in audit["winners"].items()
    }
    results = {}
    for name, opts in SCENARIOS.items():
        df, _ = assemble(*task, **opts)
        for f in folds(df):
            if f.year == 2025:
                continue
            original, base = collect(root, task, f.year)
            cols = ["end", "area"]
            z = f.held.merge(original[cols], on=cols, validate="one_to_one")
            orig = original.merge(z[cols], on=cols, validate="one_to_one")
            if not z[cols].equals(orig[cols]):
                raise ValueError("Pair order")
            if not len(z):
                results[name + str(f.year)] = {"status": "unavailable", "lost": len(original)}
                continue
            if "sigma" in opts:
                q = base["ensemble"]
            else:
                x = z.drop(columns=["y", "mature"])
                a = glm(f.train, x, fixed["glm"])
                b = dlnm(f.train, x, Path(out) / name / str(f.year), fixed["dlnm"])
                c = repair(lightgbm(f.train, x, fixed["lgb"]).predict())[0]
                q = ensemble(a, b, c)
            ref = reference(f.train, z, "seasonal")
            results[name + str(f.year)] = {
                "shared": len(z),
                "lost": len(original) - len(z),
                "relative": relative(z.y, q, ref),
                "alerts": alert_metrics(z.y, z.threshold, exceed(q, z.threshold)),
            }
    return results
