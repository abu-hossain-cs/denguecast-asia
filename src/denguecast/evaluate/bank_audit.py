"""Recompute reference forecasts, selection and combinations from synthetic archives."""

from collections import Counter

import numpy as np

from denguecast.evaluate.rolling import BASE, folds, reference, select
from denguecast.models.bank import ensemble
from denguecast.models.experiment import SPECS, key, load_panel


def check_composition(candidates, selected, winners):
    """Catch a stale, swapped or incorrectly weighted forecast even if monotone."""
    if set(winners) != set(SPECS):
        raise ValueError("Missing family")
    for name, tag in winners.items():
        if tag not in {f"{name}_{i}" for i in range(len(SPECS[name]))}:
            raise ValueError("Incorrect model family or grid position")
        if not np.array_equal(selected[name], candidates[tag]):
            raise ValueError("Selected prediction differs from archived candidate")
    for name in ("glm", "lgb"):
        if not np.array_equal(
            selected[f"matched_dry_{name}"], candidates["dry_" + winners[name]]
        ):
            raise ValueError("Weather ablation is not matched")
    expected = ensemble(*(selected[n] for n in ("glm", "dlnm", "lgb")))
    if not np.array_equal(selected["ensemble"], expected):
        raise ValueError("Invalid ensemble")


def search_again(bank, audit):
    """A selection audit must never receive 2025 labels or predictions."""
    if set(bank) != {2023, 2024}:
        raise ValueError("Expected exactly two validation years")
    for name, settings in SPECS.items():
        tags = [f"{name}_{i}" for i in range(len(settings))]
        winner, results = select(bank, tags)
        saved = audit["validation_search"][name]
        if winner != audit["winners"][name] or set(results) != set(saved):
            raise ValueError("Selection differs from original validation")
        if not all(np.isclose(saved[t], results[t], rtol=1e-12, atol=1e-12) for t in tags):
            raise ValueError("Validation score differs from archived prediction")


def audit_task(root, task, audit):
    """Reconstruct every baseline from the corresponding training period."""
    panel = load_panel(root, task)
    bank = {}
    counts = Counter()
    for fold in folds(panel):
        path = root / key(task) / str(fold.year)
        with (
            np.load(path / "candidates.npz", allow_pickle=False) as raw,
            np.load(path / "selected.npz", allow_pickle=False) as subset,
        ):
            candidates = dict(raw)
            selected = dict(subset)
        check_composition(candidates, selected, audit["winners"])
        counts["ensembles"] += 1
        counts["matched_ablations"] += 2
        predictors = fold.held.drop(columns=["y", "mature"])
        for name in BASE:
            if not np.array_equal(selected[name], reference(fold.train, predictors, name)):
                raise ValueError("Invalid training-only reference")
            counts["baselines"] += 1
        if fold.year in (2023, 2024):
            bank[fold.year] = (fold.held, {**candidates, "seasonal": selected["seasonal"]})
    search_again(bank, audit)
    counts["family_selections"] += len(SPECS)
    return counts
