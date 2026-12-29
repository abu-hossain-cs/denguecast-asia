"""Prospective performance is outside this module. These are development fits."""

import sys

import numpy as np
import pandas as pd
from forecast import SCENARIOS, D, cube, data, require
from metrics import load, save
from stability import refit, summarise

from denguecast import bd32, bd33


def run(sc):
    y, wx, zc, _ = data()
    if sc == "dropzero":
        y = y.mask(zc["broad_flag"])
    if sc == "rise":
        y = y.mask(zc["any_daily_rise"] | zc["net_rise"])
    m = SCENARIOS[sc][1]
    folder = (D if sc == "base" else D / sc) / "stability"
    x = load(sc, 2025).query("model=='ensemble'").reset_index(drop=True)
    ii = []
    nn = []
    for h in range(1, 5):
        refit(2025, h, y, wx, sc)
        a = np.load(folder / f"2025_{h}.npz")
        info = summarise(a["base"], a["rep"])
        ii.extend(info["instability"])
        nn.extend(info["valid_refits"])
    x["instability"] = ii
    x["usable"] = nn
    p = cube(x, "pr_p75", 44)
    event = cube(x, "event_p75", 44)
    vol = (
        y.loc[y.index + pd.Timedelta(days=m + 1) < pd.Timestamp("2025-01-03 07:00")]
        .mean()
        .values
    )
    frac = x.groupby(["a", "lead"]).prior_p75.first().unstack().values
    require(frac.shape == (64, 4), "Unmatched training fractions")
    rows = []
    flows = []
    for strength in [4, 8, 16] if sc == "base" else [8]:
        pairs, hist, skips, flow = bd33._fit_2025(
            bd32.DATES,
            p,
            event,
            vol,
            frac,
            instability=cube(x, "instability", 44),
            usable_refits=np.nan_to_num(cube(x, "usable", 44)),
            maturity=m,
            strength=strength,
        )
        flows.extend(dict(scenario=sc, strength=strength, **f) for f in flow)
        for name, model in pairs.items():
            if name == "RQ3" and strength != 8:
                continue
            members = {"M0": model.benchmark}
            if name == "RQ2":
                members.update(MH=model.mh, raw=model.raw_sensitivity)
            else:
                members["MI"] = model.augmented
            for k, f in members.items():
                w = bd32.wrong_decision(p, event)[model.included]
                rows.append(
                    dict(
                        scenario=sc,
                        strength=strength,
                        question=name,
                        model=k,
                        n=len(w),
                        wrong=w.sum(),
                        added_standardized_coefficient=f.steps[-1][1].coef_[0, -1]
                        if k != "M0"
                        else np.nan,
                        reason="",
                    )
                )
        for name, message in skips.items():
            rows.append(dict(scenario=sc, strength=strength, question=name, reason=message))
    save("sensitivity_warning_" + sc, rows)
    save("sensitivity_blocks_" + sc, flows)
    print(sc, "done", flush=True)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        run(s)
