"""Bidirectional synthetic rate transfer with frozen source and matched local reference."""

from datetime import date

import numpy as np

from denguecast.evaluate.rolling import folds, reference, relative, select
from denguecast.evaluate.scores import repair
from denguecast.features.asof import assemble
from denguecast.models.bank import TREE, lightgbm
from denguecast.models.calibration import affine


def counts(logq, frame):
    return repair(np.expm1(logq) * frame.population.to_numpy()[:, None] / 1e5)[0]


def overlap(x, z):
    if list(x) != list(z):
        raise ValueError("Noncomparable predictors")
    return ((z < x.min()) | (z > x.max())).mean().to_dict()


def apply_map(frozen, params):
    if params is None:
        raise ValueError("Insufficient local support")
    return np.maximum(0, params[0] + params[1] * frozen)


def tuned(source, dest, specs):
    """Select using source labels only. Align destination covariates after fitting."""
    bank = {}
    cross = {}
    for f, g in zip(folds(source), folds(dest), strict=True):
        if set(f.held.end) != set(g.held.end) or set(f.held.issue) != set(g.held.issue):
            raise ValueError("Unmatched forecast calendar")
        if (
            f.held.unit.iloc[0] != g.held.unit.iloc[0]
            or f.held.lead.iloc[0] != g.held.lead.iloc[0]
        ):
            raise ValueError("Incomparable horizons")
        predictions = {"seasonal": reference(f.train, f.held, "seasonal")}
        for i, spec in enumerate(specs):
            from denguecast.models.bank import design

            tree = lightgbm(f.train, f.held, spec, transfer=True)
            _, z = design(
                f.train, g.held.drop(columns=["y", "mature"]), transfer=True, tree=True
            )
            predictions[i] = counts(tree.predict(), f.held)
            cross[f.year, i] = (
                g.held,
                np.sort(tree.predict(z), axis=1),
                overlap(tree.training, z),
            )
        bank[f.year] = f.held, predictions
    idx, _ = select(bank, list(range(len(specs))))
    return specs[idx], {y: cross[y, idx] for y in bank}


def compare(source, destination, specs=TREE):
    if set(source.area) & set(destination.area):
        raise ValueError("Shared training geography")
    spec, remote = tuned(source, destination, specs)
    local_spec, local = tuned(destination, destination, specs)
    out = {"source_setting": spec, "destination_setting": local_spec}
    for f in folds(destination):
        y = f.year
        target, z, share = remote[y]
        if not target.equals(local[y][0]):
            raise ValueError("Different rows")
        if y < 2025:
            ref = reference(f.train, target, "seasonal")
            a = relative(target.y, counts(z, target), ref)
            b = relative(target.y, counts(local[y][1], target), ref)
            out[str(y)] = {
                "zero_shot": a,
                "local": b,
                "difference": None if a is None or b is None else a - b,
                "outside": share,
            }
        else:
            adjustments = []
            for issue in (date(2025, 11, 8), date(2026, 4, 1)):
                params = affine(target, z, issue)
                if params is not None:
                    q = counts(apply_map(z, params), target)
                    if np.any(np.diff(q) < 0):
                        raise ValueError("Nonmonotone transfer")
                adjustments.append(
                    {
                        "issue": str(issue),
                        "available": params is not None,
                        "coefficients": params,
                    }
                )
            out["frozen_maps"] = adjustments
    return out


def run_transfer(grid=False):
    results = {}
    specs = TREE if grid else TREE[:1]
    for h in (1, 2):
        my, bd = [assemble(c, "month", h)[0] for c in ("MY", "BD")]
        for name, source, dest in (("MY-BD", my, bd), ("BD-MY", bd, my)):
            results[f"{name}-{h}"] = compare(source, dest, specs)
    return results


def leave_one_out(df, specs=TREE):
    for area in sorted(set(df.area)):
        yield area, compare(df[df.area != area], df[df.area == area], specs)
