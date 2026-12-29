"""Quantify reproducibility and agreement. Never use explanations to change a forecast."""

from itertools import combinations

import numpy as np
import pandas as pd
from forecast import D, data, json, read, require
from metrics import ci, freq, ratio, save
from stability import corr, groups, setup, summarise


def summaries():
    y, wx, *_ = data()
    rows = []
    pairs = []
    detail = []
    illustrate = []
    conditions = []
    depend = []
    stability = []
    perms = []
    for yr in [2024, 2025]:
        for h in range(1, 5):
            loc, x, b, z, t, o = setup(y, wx, yr, h)
            d = read("base", yr, h, 0).query("model=='ensemble'").reset_index(drop=True)
            require(o[["a", "j"]].equals(d[["a", "j"]]), "Attribution keys")
            group = groups(x)
            keys = np.array(list(group))
            matrix = x.corr(method="spearman").values
            for i, j in zip(*np.where(abs(np.tril(matrix, -1)) >= 0.8), strict=True):
                aa, bb = x.columns[i], x.columns[j]
                ga, gb = [next(k for k, v in group.items() if col in v) for col in [aa, bb]]
                depend.append(
                    dict(
                        year=yr,
                        lead=h,
                        feature1=aa,
                        feature2=bb,
                        rho=matrix[i, j],
                        group1=ga,
                        group2=gb,
                        merged_same_as_primary=ga == gb,
                    )
                )
                require(ga == gb, "Regroup connected features")
            path = np.load(D / f"coalitions/{yr}_{h}.npz")
            ref = np.load(D / f"stability/{yr}_{h}.npz")
            meta = json.loads((D / f"stability/{yr}_{h}.json").read_text())
            base, rep = ref["base"], ref["rep"]
            pp = path["contributions"]
            ok = d.obs.notna().values
            ev = d.event_p75.values == 1
            al = d.pr_p75.values >= 0.5
            typ = np.where(
                ~ok,
                "unscored",
                np.where(
                    ev,
                    np.where(al, "hit", "miss"),
                    np.where(al, "false alarm", "correct negative"),
                ),
            )
            r = d[
                ["district", "lead", "issue", "target", "a", "j", "pr_p75", "raw_width90"]
            ].copy()
            r["year"] = yr
            r["decision_class"] = typ
            r["raw_median_base"] = meta["base"]
            r["probability_base"] = path["base"]
            median = base.sum(1) + meta["base"]
            r["raw_tree_median"] = median
            for k, v in summarise(base, rep).items():
                r[k] = v
            r["dominant"] = np.where(r.sign != 0, keys[r.dominant.values], "unavailable")
            for i, k in enumerate(keys):
                r["median_" + k] = base[:, i]
                r["probability_" + k] = pp[:, i]
            r["prob_dominant"] = np.where(
                abs(pp).max(1) > 0, keys[abs(pp).argmax(1)], "unavailable"
            )
            r["prob_concentration"] = ratio(abs(pp).max(1), abs(pp).sum(1))
            du = np.max(abs(pp.sum(1) + path["base"] - d.pr_p75.values))
            require(du < 1e-4, "Ensemble attribution error")
            # Pair ranks require three common groups and at least 20 rows.
            for label, mask in [
                ("all", ok),
                *[(k, typ == k) for k in ["hit", "miss", "false alarm", "correct negative"]],
            ]:
                u = r[mask]
                row = dict(
                    year=yr,
                    lead=h,
                    category=label,
                    rows=len(u),
                    support=len(u) >= 20,
                    mean_instability=u.instability.mean(),
                    median_instability=u.instability.median(),
                    jaccard=u.jaccard.mean(),
                    sign_agreement=u.sign_agreement.mean(),
                    median_concentration=u.concentration.mean(),
                    probability_concentration=u.prob_concentration.mean(),
                    width90=u.raw_width90.mean(),
                    dominant_history=(u.dominant == "History").mean(),
                    usable=u.instability.notna().sum(),
                )
                if len(u) >= 20:
                    counts = np.bincount(u.j, minlength=43 if yr == 2024 else 44)
                    total = np.bincount(
                        u.j, weights=u.instability.fillna(0), minlength=len(counts)
                    )
                    den = np.bincount(u.j, weights=u.instability.notna(), minlength=len(counts))
                    v = freq(len(counts))
                    boot = ratio(v @ total, v @ den)
                    if len(u) >= 25:
                        row["instability_low"], row["instability_high"] = ci(boot)
                conditions.append(row)
                if label != "all" and len(u):
                    first = u.sort_values(["issue", "district"]).iloc[0].to_dict()
                    illustrate.append(first)
            detail.append(r)
            for name, values, donors, importance in [
                ("LightGBM raw median", base, path["conditional_median"], path["mae_increase"]),
                (
                    "ensemble probability",
                    pp,
                    path["conditional_probability"],
                    path["brier_increase"],
                ),
            ]:
                orig = abs(values)
                mask = (np.isfinite(importance).all((1, 2))) & ok
                ma = orig[mask].mean(0)
                mi = importance[mask].mean((0, 2))
                mc = abs(donors[ok]).mean(0)
                domain = (orig.max(1) > 0) & (abs(donors).max(1) > 0) & ok
                dom = orig.argmax(1)
                chosen = abs(donors).argmax(1)
                same = dom == chosen
                sign = np.sign(values[np.arange(len(d)), dom]) == np.sign(
                    donors[np.arange(len(d)), dom]
                )
                for j, g in enumerate(keys):
                    rows.append(
                        dict(
                            year=yr,
                            lead=h,
                            output=name,
                            group=g,
                            rows=ok.sum(),
                            mean_absolute=orig[ok, j].mean(),
                            matched_permutation=mask.sum(),
                            matched_abs=ma[j],
                            permutation_loss_increase=mi[j],
                            rho_permutation=corr(ma, mi),
                            conditional_abs=mc[j],
                            conditional_rho=corr(orig[ok].mean(0), mc),
                            supported_swaps=domain.sum(),
                            dominant_agree=same[domain].mean(),
                            sign_agree=sign[domain].mean(),
                            additivity_max=du
                            if name.startswith("ensemble")
                            else meta["additivity"],
                        )
                    )
                    for itr, v in enumerate(importance[mask, j].mean(0)):
                        perms.append(
                            dict(
                                year=yr,
                                lead=h,
                                output=name,
                                group=g,
                                iteration=itr + 1,
                                matched=mask.sum(),
                                increase=v,
                            )
                        )
                for scope in ["district", "season"]:
                    labels = (
                        r.district.values
                        if scope == "district"
                        else np.where(
                            r.issue.dt.month.between(6, 10), "June–October", "November–May"
                        )
                    )
                    vectors = {}
                    for k in np.unique(labels):
                        take = ok & (labels == k)
                        vectors[k] = (take.sum(), orig[take].mean(0))
                    for a, b in combinations(vectors, 2):
                        na, va = vectors[a]
                        nb, vb = vectors[b]
                        rho = corr(va, vb) if min(na, nb) >= 20 else np.nan
                        pairs.append(
                            dict(
                                year=yr,
                                lead=h,
                                output=name,
                                scope=scope,
                                left=a,
                                right=b,
                                n1=na,
                                n2=nb,
                                rho=rho,
                            )
                        )
            for j, item in enumerate(meta["refits"]):
                stability.append(
                    dict(
                        year=yr,
                        lead=h,
                        **item,
                        reference=meta["base"],
                        independent_shap_error=meta["shap_crosscheck"],
                        rho=corr(abs(base[ok]).mean(0), abs(rep[j, ok]).mean(0)),
                    )
                )
    df = pd.DataFrame(pairs)
    agg = (
        df.groupby(["year", "lead", "scope", "output"])
        .rho.agg(["size", "count", "mean", "median", "min", "max"])
        .reset_index()
    )
    agg["unsupported"] = agg["size"] - agg["count"]
    save("group_importance", rows)
    save("rank_correlations", pairs)
    save("rank_summary", agg)
    save("attribution_by_decision", conditions)
    save("explanation_examples", illustrate)
    save("correlated_inputs", depend)
    save("refits", stability)
    save("permutation_draws", perms)
    all_rows = pd.concat(detail, ignore_index=True)
    all_rows.insert(0, "stage", "development")
    all_rows.to_parquet(D / "explanations.parquet", index=False)
    print(
        all_rows.groupby(["year", "decision_class"]).instability.agg(["count", "mean"]).round(4)
    )


if __name__ == "__main__":
    summaries()
