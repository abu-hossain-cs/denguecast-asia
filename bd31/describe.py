"""Local descriptive audit of 2022–25 only. Pass the v1 public district archive path."""

import sys
from pathlib import Path

import pandas as pd

from denguecast.bd31_audit import DEV_SHA, development, make_table, panels, weekly, zero_checks


def run(path, dest):
    x, digest = development(path)
    if digest != DEV_SHA:
        raise ValueError("Public development input changed")
    new, cum, stock = panels(x)
    w = weekly(new)
    z = zero_checks(new, cum, stock)
    roll = []
    zero_district = []
    for year in [2022, 2023, 2024, 2025, "All"]:

        def count(frame, y=year):
            return (frame if y == "All" else frame.loc[str(y)]).sum()

        counts = pd.DataFrame({k: count(v) for k, v in z.items()})
        roll.append(dict(year=year, **counts.sum().to_dict()))
        if year != "All":
            counts.insert(0, "year", year)
            zero_district.append(counts.rename_axis("district").reset_index())
    pd.DataFrame(roll).to_csv(dest / "zero_summary.csv", index=False)
    pd.concat(zero_district).to_csv(dest / "zero_by_district.csv", index=False)
    vol = pd.read_csv(
        Path(__file__).resolve().parents[1] / "bd3/audit/support.csv", index_col="district"
    ).initial
    v = w.loc[:"2024-12-31"]
    check = (v.count() >= 0.90 * len(v)) & (v.gt(0).sum() >= 30) & (v.ge(5).sum() >= 10)
    assert vol.equals(check) and len(vol) == 64
    out = []
    thresh = []
    for tag, m, mat in [
        ("base", w, False),
        ("mature_anchor", w, True),
        ("exclude_flagged", w.mask(z["broad_flag"]), False),
    ]:
        d = make_table(m, vol, mature=mat)
        assert len(d) == 1536
        if tag == "base":
            d.to_csv(dest / "support.csv", index=False)
        for (year, rule), tab in d.groupby(["window", "definition"]):
            for h, g in tab.groupby("lead"):
                ok = g.grade_ceiling.sum() if year == 2025 else None
                out.append(
                    dict(
                        analysis=tag,
                        window=year,
                        definition=rule,
                        lead=h,
                        matched=g.paired.sum(),
                        events=g.events.sum(),
                        non_events=g.non_events.sum(),
                        min_pairs=g.paired.min(),
                        max_pairs=g.paired.max(),
                        n3=g.at_least_3_each.sum(),
                        n8=g.at_least_8_each.sum(),
                        ceiling=ok,
                    )
                )
            if year == 2025:
                tally = tab.groupby("district").grade_ceiling.sum()
                thresh.append(
                    dict(
                        analysis=tag,
                        definition=rule,
                        **{f"leads_{i}": int(tally.eq(i).sum()) for i in range(5)},
                        any_lead=int(tally.gt(0).sum()),
                        all_leads=int(tally.eq(4).sum()),
                    )
                )
    agg = pd.DataFrame(out)
    agg["ceiling"] = agg.ceiling.astype("Int64")
    agg.to_csv(dest / "summary.csv", index=False)
    pd.DataFrame(thresh).to_csv(dest / "joint.csv", index=False)


if __name__ == "__main__":
    run(sys.argv[1], Path(__file__).parent / "evidence")
