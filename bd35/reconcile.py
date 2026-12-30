"""Second calculation using row keys, sufficient statistics and a direct ridge likelihood."""

import argparse
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from panels import load, need, save
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr


def direct(q, z):
    p = q.pr_p75.to_numpy()
    x = np.column_stack(
        [np.minimum(p, 1 - p), q.lead == 2, q.lead == 3, q.lead == 4, q.volume, q.prior_p75, z]
    )
    design = np.column_stack([np.ones(len(q)), (x - x.mean(0)) / x.std(0)])
    y = q.error.values.astype(float)

    def obj(b):
        score = design @ b
        return np.logaddexp(0, score).sum() - y @ score + np.dot(b[1:], b[1:]) / 2

    def grad(b):
        return design.T @ (expit(design @ b) - y) + np.r_[0.0, b[1:]]

    fit = minimize(obj, np.zeros(8), jac=grad, method="BFGS", tol=1e-7)
    need(np.linalg.norm(grad(fit.x), np.inf) < 0.0001, "Independent likelihood")
    return fit.x[-1]


def check(root, derived, dest):
    x, y, _, _, _, _, safe = load(root)

    def keep(v):
        t = v[(v.model == "ensemble") & v.obs.notna()].copy()
        t["error"] = t.pr_p75.ge(0.5).ne(t.obs.gt(t.p75))
        return t

    prior, after = keep(x), keep(y)
    need(
        pd.Timestamp(prior.target.max()).to_pydatetime() + timedelta(days=29)
        < pd.Timestamp(after.issue.min()).to_pydatetime() + timedelta(hours=7),
        "Maturity",
    )
    ids = ["district", "lead"]
    g = prior.groupby(ids).error.agg(["sum", "size", "mean"])
    t = g.groupby(level=1)[["sum", "size"]].transform("sum") - g[["sum", "size"]]
    m = (t["sum"] + 0.5) / (t["size"] + 1)
    r = (g["sum"] + 8 * m) / (g["size"] + 8)

    def odds(a):
        return a.clip(0.001, 0.999) / (1 - a.clip(0.001, 0.999))

    g["H"] = np.log(odds(r) / odds(m))
    v = pd.read_csv(safe("tables/frozen_history.csv"))[ids + ["volume"]]
    a = after.merge(g.reset_index(), on=ids, validate="many_to_one").merge(
        v, on=ids, validate="many_to_one"
    )
    b = direct(a, a.H)
    coefs = pd.read_csv(derived / "warning_coefficients.csv").set_index("model")
    need(abs(b - coefs.loc["MH", "coefficient"]) < 1e-6, "Previous-year estimate")
    out = [dict(check="MH prior year", value=b, reviewer=0.056, difference=b - 0.056)]
    observed = after.groupby(ids).error.mean()
    ranks = (
        pd.read_csv(derived / "rank_transfer.csv")
        .query('rate=="observed" and block==8')
        .set_index("lead")
    )
    for lead in range(1, 5):
        rho = spearmanr(g.xs(lead, level=1)["mean"], observed.xs(lead, level=1)).statistic
        need(abs(rho - ranks.loc[lead, "rho"]) < 1e-12, "Ranks")
        out.append(dict(check=f"Rank lead {lead}", value=rho))
    H = np.load(safe("history_development.npz"))
    ix = (a.j, a.a, a.lead - 1)
    a["old"] = np.log(odds(pd.Series(H["crossfit"][ix])) / odds(pd.Series(H["peer"][ix])))
    a = a[H["included"][ix]].copy()
    a["centered"] = a.old - a.groupby([a.j // 4, a.lead]).old.transform("mean")
    for term, key, ref in [
        ("old", "MH_same_year", -0.564),
        ("centered", "H_block_lead_demeaned", -0.10),
    ]:
        beta = direct(a, a[term])
        need(abs(beta - coefs.loc[key, "coefficient"]) < 1e-6, "Same-year check")
        out.append(dict(check=key, value=beta, reviewer=ref, difference=beta - ref))
    for model in ("ensemble", "persistence"):
        u = y[(y.model == model) & y.obs.notna()]
        counts = pd.crosstab(u.pr_p75.ge(0.5), u.obs.gt(u.p75)).to_numpy()
        ref = pd.read_csv(derived / "alert_comparison.csv")
        q = ref[(ref.model == model) & ref.lead.eq(0)].iloc[0]
        need(np.array_equal(counts, [[q.tn, q.fn], [q.fp, q.tp]]), "Confusion table")
    save(dest, "independent_checks", out)
    print("PASS. Calendar, coefficients, ranks and confusion tables verified.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    v = ap.parse_args().root
    check(v / "run", v / "derived", v)
