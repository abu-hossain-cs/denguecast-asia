"""Bounded checkpoint reader. No forecast fits or reserved data paths."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from synthetic import verify

from denguecast import bd32, bd35

HERE = Path(__file__).resolve().parent
CHECKPOINT = "50b30a48d4bcc549c18f260efb47d945e79e7386af168f3e8861ee7637093459"
KEY = ["issue", "district", "lead"]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(dest, name, rows, stage="development"):
    x = pd.DataFrame(rows).copy()
    if "stage" in x:
        x.drop(columns=["stage"], inplace=True)
    x.insert(0, "stage", stage)
    x.to_csv(dest / (name + ".csv"), index=False, float_format="%.15g")


def write(dest, data):
    dest.write_text(
        json.dumps(data, indent=2, allow_nan=False, default=lambda x: x.tolist()) + "\n"
    )


def panel(t, key, year):
    n = {2024: 43, 2025: 44, 2026: 44}[year]
    need(not t.duplicated(["j", "a", "lead"]).any(), "Duplicate forecast")
    values = np.full((n, 64, 4), np.nan)
    values[t.j, t.a, t.lead - 1] = t[key]
    return values


def clocks(t, yr):
    origin = pd.date_range(f"{yr}-01-01", f"{yr}-10-31", freq="W-FRI")
    need(
        t.j.between(0, len(origin) - 1).all()
        and t.lead.between(1, 4).all()
        and t.a.between(0, 63).all(),
        "Index",
    )
    need(
        (t.issue == origin[t.j]).all() and ((t.target - t.issue).dt.days == 7 * t.lead).all(),
        "Calendar",
    )
    need(not t.duplicated(KEY + ["model"]).any(), "Duplicate key")
    y = t[t.model == "ensemble"]
    need(
        y.district.nunique() == 64
        and y.a.nunique() == 64
        and len(y[["a", "district"]].drop_duplicates()) == 64,
        "Names",
    )
    need(
        (y.obs.isna() == y.event_p75.isna()).all()
        and (y.loc[y.obs.notna(), "event_p75"] == (y.obs > y.p75)[y.obs.notna()]).all(),
        "Event",
    )
    return origin


def maturity(t, year, wait=28):
    origins = clocks(t, year)
    freeze = pd.date_range(f"{year + 1}-01-01", periods=1, freq="W-FRI")[0] + pd.Timedelta(
        hours=7
    )
    rows = []
    for h in range(1, 5):
        g = t[(t.lead == h) & (t.model == "ensemble")]
        active = g[g.obs.notna()]
        last = active.target.max()
        due = active.target + pd.Timedelta(days=wait + 1)
        if "later_receipt" in active:
            due = pd.concat([due, active.later_receipt], axis=1).max(axis=1)
        rows.append(
            dict(
                history_year=year,
                lead=h,
                scheduled=64 * len(origins),
                issued=len(g),
                paired=len(active),
                latest_target=last,
                latest_maturity=due.max(),
                first_next_issue=freeze,
                late=int((due >= freeze).sum()),
                mature=int((due < freeze).sum()),
            )
        )
    return rows


def arrays(t, yr):
    g = t[t.model == "ensemble"]
    p, y = [panel(g, k, yr) for k in ("pr_p75", "event_p75")]
    return p, y, bd32.wrong_decision(p, y)


def load(d):
    with (HERE / "evidence/seasonal.csv").open() as f:
        verify(csv.DictReader(f))
    ref = d / "complete.json"
    need(sha(ref) == CHECKPOINT, "Unrecognised v3.4 checkpoint")
    hashes = json.loads(ref.read_text())["files"]

    def safe(file):
        path = d / file
        need(sha(path) == hashes[file], "Checkpoint mismatch " + file)
        return path

    x, y = [pd.read_parquet(safe(f"development_{yr}.parquet")) for yr in (2024, 2025)]
    for yr, t in [(2024, x), (2025, y)]:
        need(t.stage.eq("development").all() and (~t.weather).all(), "Selected history only")
        need(not any(a["late"] for a in maturity(t, yr)), "Unverified maturity")

    def names(t):
        return t.groupby("a").district.first().sort_index().tolist()

    order = names(x)
    need(order == names(y), "District change")

    def ordered(table):
        r = pd.read_csv(safe("tables/" + table + ".csv"))
        return r.set_index(["district", "lead"]).reindex(
            pd.MultiIndex.from_product([order, range(1, 5)])
        )

    hist = ordered("frozen_history")
    vol = hist.volume.to_numpy().reshape(64, 4)[:, 0]
    support = ordered("frozen_support").volume.to_numpy().reshape(64, 4)[:, 0].astype(bool)
    fraction = y.groupby(["a", "lead"]).prior_p75.first().unstack().values
    need(
        np.allclose(fraction, hist.event_fraction.to_numpy().reshape(64, 4)),
        "Training fraction",
    )
    return x, y, order, vol, fraction, support, safe


def rates(t, year, support):
    p, e, w = arrays(t, year)
    valid = np.isfinite(w)
    al = (p >= 0.5) & valid
    pos = e == 1
    neg = e == 0
    n = valid.sum(0)
    r, m, H = bd35.prior_rates(w)

    def pool(success, trial):
        return bd35.prior_rates(np.where(trial, success, np.nan))[0]

    se = pool(al, pos & valid)
    far = pool(neg, al)
    fpr = pool(al, neg & valid)
    g = t[t.model == "ensemble"]
    prior = panel(g, "prior_p75", year)
    brier = np.nansum((prior - e) ** 2, 0)
    ok = (
        support[:, None]
        & (n >= 25)
        & (pos.sum(0) >= 8)
        & (neg.sum(0) >= 8)
        & (al.sum(0) >= 3)
        & np.isfinite(se + far + fpr + r)
        & (brier > 0)
        & np.all(~valid | np.isfinite(prior), axis=0)
    )
    return dict(
        n=n,
        wrong=np.nansum(w, 0),
        events=pos.sum(0),
        alerts=al.sum(0),
        m=m,
        r=r,
        H=H,
        se=se,
        far=far,
        fpr=fpr,
        eligible=ok,
        standard=ok & (se >= 0.5) & (far <= 0.5),
        strict=ok & (se >= 0.7) & (far <= 0.3),
    )


def freeze_rows(r, names):
    return [
        dict(district=names[i], lead=h + 1, **{k: a[i, h] for k, a in r.items()})
        for i, h in np.ndindex(64, 4)
    ]


def regression(model):
    scaler, lr = model.steps[0][1], model.steps[1][1]
    return dict(
        mean=scaler.mean_,
        scale=scaler.scale_,
        beta=lr.coef_[0],
        intercept=float(lr.intercept_[0]),
    )


def probability(reg, x):
    from scipy.special import expit

    return expit(
        ((x - np.asarray(reg["mean"])) / np.asarray(reg["scale"])) @ np.asarray(reg["beta"])
        + reg["intercept"]
    )


def withholding(t, year, prior):
    from inference import bounds, counts, indices

    u = t[t.model == "ensemble"]
    p, y, w = arrays(t, year)
    loss = {k: panel(u, k, year) for k in ("log_wis", "raw_wis", "brier_p75")}
    masks = {
        "all": np.isfinite(w),
        "standard": np.isfinite(w) & prior["standard"],
        "strict": np.isfinite(w) & prior["strict"],
    }
    for tol in [0.1, 0.2]:
        masks[f"strict_margin_{tol}"] = masks["strict"] & (np.abs(p - 0.5) >= tol)
    b = counts(indices()[1], 44)
    result = []
    for label, mask in masks.items():
        for h in range(5):
            frame = np.ones_like(mask)
            if h:
                frame[:, :, np.arange(4) != h - 1] = False
            known = frame & np.isfinite(w)
            keep = mask & frame
            withheld = known & ~keep
            num = (keep & (w == 1)).sum((1, 2))
            den = keep.sum((1, 2))

            def divide(a, b):
                return np.divide(a, b, where=b > 0, out=np.full_like(a, np.nan, dtype=float))

            hits = (keep & (y == 1) & (p >= 0.5)).sum()
            events = (known & (y == 1)).sum()
            lo, hi, good = (
                bounds(divide(b @ num, b @ den))
                if (keep.sum(0) >= 25).any()
                else (np.nan, np.nan, 0)
            )
            scores = {}
            for key, z in loss.items():
                means = divide(np.where(keep, z, 0).sum(0), keep.sum(0))
                bylead = divide(np.nansum(means, 0), np.isfinite(means).sum(0))
                scores[key] = np.nanmean(bylead) if np.isfinite(bylead).any() else np.nan
            result.append(
                dict(
                    policy=label,
                    lead=h,
                    scheduled=frame.sum(),
                    forecast=(frame & np.isfinite(p)).sum(),
                    paired=known.sum(),
                    retained=keep.sum(),
                    retained_fraction=divide(keep.sum(), known.sum()),
                    withheld=withheld.sum(),
                    districts_losing_any=withheld.any((0, 2)).sum(),
                    districts_losing_all=(known.any((0, 2)) & ~keep.any((0, 2))).sum(),
                    districts_retained=keep.any((0, 2)).sum(),
                    withheld_events=(withheld & (y == 1)).sum(),
                    events=events,
                    errors=num.sum(),
                    error_per_retained=divide(num.sum(), den.sum()),
                    lo=lo,
                    hi=hi,
                    valid=good,
                    sensitivity_including_withheld=divide(hits, events),
                    **scores,
                )
            )
    detail = u[KEY + ["target", "event_p75", "pr_p75"]].copy()
    for key, val in masks.items():
        detail[key] = np.where(np.isfinite(w), val, np.nan)[u.j, u.a, u.lead - 1]
    return result, detail
