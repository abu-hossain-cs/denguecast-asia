"""Pre-test temporal folds, empirical prediction intervals and candidate selection."""

from dataclasses import dataclass
from datetime import date

import numpy as np

from denguecast.eligibility import MINIMUM_BASELINE_ERRORS, MINIMUM_PRIOR_SEASONS
from denguecast.evaluate.scores import Q, repair, wis
from denguecast.features.asof import fictional, issue_for
from denguecast.origins import DAY

BASE = ("seasonal", "persistence", "historical")


@dataclass
class Fold:
    train: object
    held: object
    year: int


def folds(df):
    fictional(df)
    if (
        len(df[["country", "lead", "unit"]].drop_duplicates()) != 1
        or df.duplicated(["area", "end"]).any()
    ):
        raise ValueError("One task and one observation per area and target")
    if any(
        r.issue != issue_for(r.end, r.unit, r.lead)
        or r.mature != r.end + 90 * DAY
        or r.history_n < MINIMUM_PRIOR_SEASONS
        or r.weather_end + 7 * DAY > r.issue
        or r.case_end > r.issue
        for r in df.itertuples()
    ):
        raise ValueError("Inconsistent snapshot clocks")
    for year in (2023, 2024, 2025):
        cap = date(year - 1, 7, 31)
        cutoff = date(year - 1, 10, 31)
        train = df[(df.end <= cap) & (df.mature <= cutoff)].reset_index(drop=True)
        held = df[df.end.map(lambda d, y=year: d.year == y)].reset_index(drop=True)
        if held.empty or train.empty or min(held.issue) <= cutoff:
            raise ValueError("Invalid fold")
        yield Fold(train, held, year)


def reference(train, held, model):
    fictional(train)
    fictional(held)
    if model not in BASE or train.mature.max() >= held.issue.min():
        raise ValueError("Unsafe split")
    err = train.y.to_numpy() - train[model].to_numpy()
    if len(err) < MINIMUM_BASELINE_ERRORS:
        raise ValueError("Need 30 training errors")
    return repair(held[model].to_numpy()[:, None] + np.quantile(err, Q)[None, :])[0]


def relative(y, candidate, ref):
    a = wis(y, candidate)["wis"].mean()
    b = wis(y, ref)["wis"].mean()
    return float(a / b) if b > 0 else None


def rolling(df, callback):
    """Prepare every bank, including 2025, before looking at any selection score."""
    bank = {}
    for fold in folds(df):
        train, held = fold.train, fold.held
        predictors = held.drop(columns=["mature", "y"])
        preds = {name: reference(train, predictors, name) for name in BASE}
        preds.update(callback(train, predictors, fold.year))
        if any(v.shape != (len(held), 23) for v in preds.values()):
            raise ValueError("Missing candidate predictions")
        for v in preds.values():
            v.setflags(write=False)
        bank[fold.year] = (held, preds)
    return bank


def select(bank, names):
    """Compare only validation years. The earlier name wins exact ties."""
    if not names or not {2023, 2024} <= bank.keys():
        raise ValueError("Both validation folds needed")
    scores = {}
    for name in names:
        values = []
        for year in (2023, 2024):
            held, preds = bank[year]
            if any(d.year != year for d in held.end):
                raise ValueError("Wrong validation targets")
            if name not in preds:
                raise ValueError("Unpaired model")
            v = relative(held.y, preds[name], preds["seasonal"])
            if v is None:
                raise ValueError("Undefined relative WIS")
            values.append(v)
        scores[name] = sum(values) / 2
    return min(scores, key=scores.get), scores


def choose(bank):
    winner, scores = select(bank, ["dlnm", "ensemble", "lgb"])
    return winner if scores[winner] < 1 else "seasonal"
