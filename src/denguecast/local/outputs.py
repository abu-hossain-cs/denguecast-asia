"""Render only ephemeral software-verification files. No agency-file interface."""

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from denguecast.evaluate.scores import wis
from denguecast.evaluate.secondary import run as matched
from denguecast.models.calibration import allowed, conformal
from denguecast.models.experiment import TASKS, collect, key
from denguecast.origins import PROJECT, origins
from denguecast.process.synthetic import LABEL

MARK = "SYNTHETIC"


def render(out):
    """All displayed values come from one checked machine-readable result file."""
    obj = json.loads((out / "SYNTHETIC-results.json").read_text())
    if obj.get("dataset") != LABEL or obj.get("watermark") != MARK:
        raise PermissionError("Rehearsal outputs only")
    for name in ("validation", "adjustments", "ratios", "warnings"):
        tab = pd.DataFrame(obj[name])
        if tab.empty:
            raise ValueError("Missing output rows")
        tab.insert(0, "watermark", MARK)
        tab.to_csv(out / f"SYNTHETIC-{name}.csv", index=False)
    table = pd.DataFrame(obj["validation"])
    for metric, title in [
        ("relative", "Relative WIS vs seasonal naive"),
        ("coverage90", "90% coverage"),
    ]:
        rows = table[table.model == "ensemble"]
        if (
            rows.empty
            or not set(rows.task) <= set(map(key, TASKS))
            or set(rows.year) != {2023, 2024}
        ):
            raise ValueError("Invalid chart source")
        max_x = max(1, float(rows[metric].max()))
        lines = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="660">',
            '<rect width="100%" height="100%" fill="white"/>',
            '<g font-family="sans-serif" fill="#173c46">',
            f'<text x="25" y="35" font-size="21">SYNTHETIC · {title}</text>',
            '<text x="25" y="61">Software test only · no empirical interpretation</text>',
        ]
        for i, r in enumerate(rows.itertuples()):
            value = float(getattr(r, metric))
            if not np.isfinite(value) or value < 0:
                raise ValueError("Nonfinite chart value")
            y = 95 + 33 * i
            color = "#036b72" if r.year == 2023 else "#72508c"
            lines += [
                f'<text x="25" y="{y}">{r.task} · {int(r.year)}</text>',
                f'<rect x="238" y="{y - 15}" width="{550 * value / max_x}" height="18" '
                f'fill="{color}"/><text x="815" y="{y}">{value:.3f}</text>',
            ]
        lines.append(
            '<text x="200" y="475" transform="rotate(-25 200 475)" '
            'font-size="85" fill="#bf4a32" opacity=".27">SYNTHETIC</text></g></svg>'
        )
        (out / f"SYNTHETIC-{metric}.svg").write_text("\n".join(lines))


def results(root: Path, out: Path):
    import yaml

    calendar = list(origins(yaml.safe_load(PROJECT.read_text())))
    matched(root, root / "secondary")
    summary = json.loads((root / "secondary" / "comparison.json").read_text())
    checks = []
    alerts = []
    adjustments = []
    ratios = []
    for task in TASKS:
        name = key(task)
        audit = json.loads((root / name / "audit.json").read_text())
        if audit["dataset"] != LABEL:
            raise PermissionError("Unexpected archive")
        roles = ["seasonal", "persistence", "historical", "glm", "lgb", "dlnm", "ensemble"]
        for year in [2023, 2024]:
            data, bank = collect(root, task, year)
            ref = wis(data.y, bank["seasonal"])["wis"].mean()
            for model in roles:
                stats = wis(data.y, bank[model])
                checks.append(
                    dict(
                        task=name,
                        year=year,
                        model=model,
                        selected=model == audit["selection"],
                        n=len(data),
                        relative=float(stats["wis"].mean() / ref) if ref else None,
                        **{k: float(v.mean()) for k, v in stats.items()},
                    )
                )
        cal, bank = collect(root, task, 2025)
        deadlines = sorted(
            {
                r.issue_date
                for r in calendar
                if r.split == "locked_test" and (r.country, r.unit, r.horizon) == task
            }
        )
        for model in roles:
            fields = audit["validation_checks"][model]
            alerts.append(
                dict(
                    task=name,
                    model=model,
                    **{
                        k: fields[k]
                        for k in (
                            "brier",
                            "sensitivity",
                            "fpr",
                            "false_alert_share",
                            "n",
                            "events",
                        )
                    },
                )
            )
            # Recover widening amounts on a constant vector, never a protected target.
            old = bank[model]
            for issue in deadlines:
                use = allowed(cal, issue)
                if not use.any() or cal.end[use].max() > date(2025, 12, 31):
                    raise ValueError("Invalid calibration set")
                centre = float(1 + cal.y[use].max() + old[use].max())
                vec = np.full((1, 23), centre)
                after, unsupported = conformal(cal, old, vec, issue, fields["coverage90"])
                if (np.diff(after) < 0).any() or after[0, 11] != centre:
                    raise ValueError("Invalid calibration map")
                adjustments.append(
                    dict(
                        task=name,
                        model=model,
                        as_of=str(issue),
                        n=int(use.sum()),
                        eligible_through=str(cal.end[use].max()),
                        trigger=fields["coverage90"] < 0.8,
                        unsupported=list(unsupported),
                        widening=(after[0, 12:] - centre).tolist(),
                    )
                )
    for lead, src in summary["leads"].items():
        for fold, entry in src["folds"].items():
            ratios.append(dict(lead=lead, validation=fold, **entry))
    payload = dict(
        dataset=LABEL,
        watermark=MARK,
        validation=checks,
        warnings=alerts,
        adjustments=adjustments,
        ratios=ratios,
        matched=summary["summary"],
    )
    (out / "SYNTHETIC-results.json").write_text(json.dumps(payload, allow_nan=False))
    render(out)
