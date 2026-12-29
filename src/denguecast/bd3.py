"""Bangladesh protocol rehearsal. No observed-data entry point and no production schedule."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import lightgbm as lgb
import numpy as np
import pandas as pd
import statsmodels.api as sm
from patsy import build_design_matrices, dmatrix
from statsmodels.stats.multitest import multipletests

from denguecast.evaluate.scores import Q, alert_metrics, exceed, repair, wis
from denguecast.explain.analysis import probability_shap, tree_shap
from denguecast.models.bank import Trees, ensemble, nb_quantiles

ZONE = ZoneInfo("Asia/Dhaka")
LOW = "not enough evidence"


def origin(friday, lead):
    if friday.weekday() != 4 or lead not in (1, 2, 3, 4):
        raise ValueError("Require Friday and a lead from one to four")
    return datetime.combine(friday, time(7), tzinfo=ZONE), friday + timedelta(weeks=lead)


def available(day, field, receipt=None, *, strict=False, extra=0):
    if field not in ("admission", "weather", "label") or extra not in (0, 1, 2):
        raise ValueError("Bad release rule")
    if receipt is not None and (receipt.tzinfo is None or receipt.utcoffset() is None):
        raise ValueError("Require a zoned receipt")
    if strict and receipt is None:
        return None
    lag = {"admission": 3, "weather": 8, "label": 29}[field]
    earliest = datetime.combine(day, time(8), tzinfo=ZONE)
    if field == "weather":
        earliest = datetime.combine(day + timedelta(days=1), time(), tzinfo=ZONE)
    if receipt is None or field == "label":
        earliest = datetime.combine(day + timedelta(days=lag), time(), tzinfo=ZONE)
    return max(earliest, receipt or earliest) + timedelta(weeks=extra)


def snapshot(log, friday, weather, *, strict=False, extra=0):
    """log[(end,field)] holds versions (receipt, number of days, aggregate tuple)."""
    issue, _ = origin(friday, 1)
    out = {}
    for field, lags, names in [
        ("admission", [1, 2, 3, 4], ["lag"]),
        ("weather", [2, 3] if weather else [], ["temp", "rain", "humidity"]),
    ]:
        for lag in lags:
            end = friday - timedelta(weeks=lag + extra)
            known = {}
            for stamp, n, values in log.get((end, field), []):
                when = available(end, field, stamp, strict=strict, extra=extra)
                if when and when < issue:
                    if when in known:
                        raise ValueError("Ambiguous vintage")
                    known[when] = (n, values)
            if not known:
                return None
            n, values = known[max(known)]
            if n != 7 or not np.isfinite(values).all():
                return None
            for col, v in zip(names, values, strict=True):
                if field == "admission" and (v < 0 or v != int(v)):
                    return None
                out[col + str(lag)] = np.log1p(v) if field == "admission" else v
    return out


def supported(weeks):
    a = np.asarray(weeks, dtype=float)
    return bool(
        len(a) == 156
        and (np.isfinite(a) & (a >= 0)).sum() >= 0.9 * 156
        and (a > 0).sum() >= 30
        and (a >= 5).sum() >= 10
        and not np.isinf(a).any()
    )


def threshold(weeks):
    a = np.array(weeks, dtype=float)
    if len(a) < 52 or not np.isfinite(a).all() or min(a) < 0:
        return None
    return max(4, np.quantile(a, 0.90, method="higher"))


def grade(y, t, p, prior, *, support, ends, freeze):
    if not support or t is None or len(y) < 25:
        return LOW
    if not (len(y) == len(p) == len(ends)) or len(set(ends)) != len(ends):
        raise ValueError("Require unique matched observations")
    if any(available(d, "label") >= freeze or d.year != 2025 for d in ends):
        raise PermissionError("Use only mature 2025 grade inputs")
    q = repair(p)[0]
    inc = np.asarray(y) > t
    pr = exceed(q, t)
    m = alert_metrics(y, t, pr)
    ref = np.mean((inc - prior) ** 2)
    if min(sum(inc), sum(~inc), sum(pr >= 0.5)) < 3 or not 0 <= prior <= 1 or ref <= 0:
        return LOW
    cover = np.mean(wis(y, q)["coverage90"])
    if (
        m["brier"] < ref
        and cover >= 0.80
        and m["sensitivity"] >= 0.70
        and m["false_alert_share"] <= 0.30
    ):
        return "A"
    if (
        m["brier"] <= ref
        and cover >= 0.75
        and m["sensitivity"] >= 0.50
        and m["false_alert_share"] <= 0.5
    ):
        return "B"
    return LOW


def retain(ratio, upper, delta_brier, support):
    return bool(
        len(support) == 4
        and all(x is not None and np.isfinite(x) for x in (ratio, upper, delta_brier, *support))
        and 0 <= ratio <= 0.98
        and ratio <= upper < 1
        and delta_brier <= 0
        and min(support) >= 0.9
        and max(support) <= 1
    )


def selective(event, p, grades, areas):
    y, prob, g, d = map(np.asarray, (event, p, grades, areas))
    if not (y.shape == prob.shape == g.shape == d.shape) or not np.all(
        (prob >= 0) & (prob <= 1)
    ):
        raise ValueError("Unmatched probabilities")
    if not np.isin(y, [True, False]).all():
        raise ValueError("Require binary labels")
    y = y.astype(bool)
    alert = prob >= 0.5
    strong = g == "A"
    for name, use in [
        ("all", np.ones(len(y), bool)),
        ("A+B", strong | (g == "B")),
        ("A", strong),
        ("A10", strong & (abs(prob - 0.5) >= 0.10 - 1e-12)),
        ("A20", strong & (abs(prob - 0.5) >= 0.20 - 1e-12)),
    ]:
        yield {
            "rule": name,
            "kept": int(use.sum()),
            "lost": len(set(d) - set(d[use])),
            "partial_or_lost": len(set(d[~use])),
            "withheld_events": int(y[~use].sum()),
            "errors": int(((alert != y) & use).sum()),
            "missed_all": int((y & ~(use & alert)).sum()),
            "brier": float(((prob[use] - y[use]) ** 2).mean()) if use.any() else None,
        }


def adjusted(local, secondary):
    if len(local) != 64 * 4 * 4 * 3 or len(secondary) != 3:
        raise ValueError("Incomplete family")

    def adjust(a, method):
        x = np.array([1.0 if v is None else v for v in a])
        if not np.all((x >= 0) & (x <= 1)):
            raise ValueError("Invalid p-value")
        return multipletests(x, method=method)[1]

    return adjust(local, "fdr_by"), adjust(secondary, "holm")


def _nb(x, y, spline):
    cols = [c for c in x if c.startswith(("lag", "temp", "rain", "humidity"))]
    terms = [
        f"cr({c},quantiles_dummy, constraints='center')"
        if (spline and c in cols and x[c].nunique() >= 4)
        else c
        for c in x
    ]
    # Interior knots depend only on the training rows and are held fixed at prediction.
    for i, c in enumerate(x):
        if "quantiles_dummy" in terms[i]:
            a = x[c]
            knots = sorted(
                set(float(v) for v in a.quantile([0.25, 0.5, 0.75]) if a.min() < v < a.max())
            )
            terms[i] = terms[i].replace("quantiles_dummy", f"knots={knots}") if knots else c
    design = dmatrix("1+" + "+".join(terms), x, return_type="dataframe")
    alpha = 0.1
    for _ in range(15):
        fit = sm.GLM(y, design, family=sm.families.NegativeBinomial(alpha=alpha)).fit(
            maxiter=150
        )
        if not fit.converged:
            raise ValueError("NB convergence")
        mu = np.array(fit.fittedvalues)
        new = max(1e-6, (((y - mu) ** 2 - mu).sum() / np.dot(mu, mu)))
        if abs(new - alpha) < 1e-6:
            break
        alpha = new

    def predict(z):
        return nb_quantiles(
            fit.predict(build_design_matrices([design.design_info], z)[0]), 1 / alpha
        )

    return predict


def _reference(y, series, areas, n):
    residual = y - series[:n]
    if len(residual) < 30:
        raise ValueError("Sparse reference")
    grouped = {}
    for a in np.unique(areas):
        local = residual[areas[:n] == a]
        grouped[a] = np.quantile(local if len(local) >= 30 else residual, Q)
    return repair(np.array([grouped[k] for k in areas[n:]]) + series[n:, None])[0]


def rehearse(*, lead=1, weather=False):
    """Generate ephemeral fictional districts inside this function. No file parameter."""
    rng = np.random.default_rng(29501)
    dates = pd.date_range("2022-01-07", periods=120, freq="W-FRI").date
    rows = []
    for a in range(4):
        log = {}
        y = rng.negative_binomial(4, 0.35 + 0.05 * a, len(dates))
        for j, end in enumerate(dates):
            log[(end, "admission")] = [(None, 7, (y[j],))]
            log[(end, "weather")] = [
                (None, 7, (rng.normal(27, 2), rng.gamma(2, 3), rng.uniform(60, 95)))
            ]
        for i in range(52, 112):
            ft = snapshot(log, dates[i], weather)
            issue, target = origin(dates[i], lead)
            phase = (target - dates[0]).days * 2 * np.pi / 365.25
            for h in (1, 2):
                ft[f"sin{h}"], ft[f"cos{h}"] = np.sin(h * phase), np.cos(h * phase)
            for k in range(1, 4):
                ft[f"area{k}"] = float(k == a)
            rows.append(
                (
                    issue,
                    available(target, "label"),
                    ft,
                    y[i + lead],
                    a,
                    y[i - 1],
                    y[i + lead - 52],
                    np.mean(y[i - 4 : i]),
                )
            )
    cutoff = origin(dates[104], 1)[0]
    train = [r for r in rows if r[1] < cutoff]
    held = [r for r in rows if r[0] >= cutoff]
    if max(r[1] for r in train) >= min(r[0] for r in held):
        raise PermissionError("Leakage")
    joined = train + held
    n = len(train)
    f = pd.DataFrame([r[2] for r in joined], dtype=float)
    x, z = f.iloc[:n], f.iloc[n:]
    actual = np.array([r[3] for r in joined])
    areas = np.array([r[4] for r in joined])
    y = actual[:n]
    refs = [_reference(y, np.array([r[k] for r in joined]), areas, n) for k in (5, 6, 7)]
    glm, gam = _nb(x, y, False), _nb(x, y, True)
    ds = lgb.Dataset(x, label=y, free_raw_data=False)
    models = [
        lgb.train(
            dict(
                objective="quantile",
                alpha=float(t),
                learning_rate=0.05,
                num_leaves=7,
                min_data_in_leaf=20,
                lambda_l2=1,
                deterministic=True,
                force_col_wise=True,
                verbosity=-1,
                seed=42,
                num_threads=1,
            ),
            ds,
            num_boost_round=150,
        )
        for t in Q
    ]
    tree = Trees(models, x, z, False)

    def members(df):
        return glm(df), gam(df), repair(tree.predict(df))[0]

    def forward(df):
        return ensemble(*members(df))

    predictions = members(z)
    out = ensemble(*predictions)
    for q in [*refs, *predictions, out]:
        wis(actual[n:], q)
        alert_metrics(actual[n:], 4, exceed(q, 4))
    _, _, groups = tree_shap(tree)
    explained = probability_shap(x, z.iloc[0], forward, 4, draws=3, repeats=8)
    return dict(
        label="SYNTHETIC",
        shape=out.shape,
        groups=set(groups.columns),
        additivity=np.isclose(explained["probability"], exceed(out, 4)[0]),
        models=7,
    )
