"""Separate calendar loop verifying the public aggregate diagnostics from repository root."""

import collections
import csv
import hashlib
import io
import math
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

from denguecast.bd31_audit import DEV_SHA, bounded_prefix


def check(path):
    with (
        zipfile.ZipFile(path) as z,
        z.open(next(i for i in z.namelist() if i.endswith("/dengue_district_daily.csv"))) as f,
    ):
        data = bounded_prefix(f)
    assert hashlib.sha256(data).hexdigest() == DEV_SHA
    a = collections.defaultdict(dict)
    one = timedelta(1)
    week = 7 * one
    for x in csv.DictReader(io.StringIO(data.decode())):
        if x["new_total_24h"] == "":
            continue
        day = date.fromisoformat(x["date"])
        assert day.year <= 2025
        d = x["region"] if x["region"] != "Dhaka City" else "Dhaka"
        v = tuple(
            int(float(x[s])) for s in ("new_total_24h", "cum_admitted", "currently_admitted")
        )
        a[d][day] = tuple(s + t for s, t in zip(a[d].get(day, (0, 0, 0)), v, strict=True))
    weekly = {}
    tot = collections.Counter()
    p75floor = 0
    p90rise = 0
    strict = 0
    non = 0
    for d, v in a.items():
        s = {}
        for i in range(208):
            friday = date(2022, 1, 7) + week * i
            days = [friday - j * one for j in range(7)]
            if not all(j in v for j in days):
                continue
            y = sum(v[j][0] for j in days)
            s[friday] = y
            if y == 0:
                tot["zero"] += 1
                tot["any_current"] += int(any(v[j][2] > 0 for j in days))
                tot["end_current"] += int(v[friday][2] > 0)
                tot["any_daily_rise"] += int(
                    any(
                        v[j][1] > v[j - one][1]
                        for j in days
                        if j - one in v and (j - one).year == j.year
                    )
                )
        weekly[d] = s
        ref = sorted(n for dy, n in s.items() if dy.year < 2024)
        ref22 = sorted(n for dy, n in s.items() if dy.year == 2022)
        p75floor += ref[75] <= 4
        p90rise += max(4, ref[90]) > max(4, ref22[46])
        strict += max(4, ref[90]) > max(4, ref[75])
    for row in csv.DictReader(Path("bd31/evidence/support.csv").read_text().splitlines()):
        s = weekly[row["district"]]
        h = int(row["lead"])
        ref = sorted(n for dy, n in s.items() if dy.year < 2024)
        assert len(ref) == 101
        y = int(row["window"])
        t = date(y, 1, 1)
        t += timedelta(days=(4 - t.weekday()) % 7)
        e = n = 0
        while t.month <= 10:
            before = [s.get(t - k * week) for k in range(1, 5)]
            target = s.get(t + h * week)
            if target is not None and None not in before:
                cut = {
                    "P75": max(4, ref[75]) + 1,
                    "P90": max(4, ref[90]) + 1,
                    "Surge": max(10, math.ceil(3 * sum(before) / 8)),
                }[row["definition"]]
                e += int(target >= cut)
                n += int(target < cut)
            t += week
        assert (e, n) == (int(row["events"]), int(row["non_events"]))
        non += 1
    assert non == 1536
    checks = next(
        r
        for r in csv.DictReader(Path("bd31/evidence/zero_summary.csv").read_text().splitlines())
        if r["year"] == "All"
    )
    assert all(int(checks[k]) == tot[k] for k in tot)
    print(
        "independent rows checked",
        non,
        "zero indicators checked",
        dict(tot),
        "floor binds",
        p75floor,
        "P90 higher vs 22",
        p90rise,
        "P90 > P75",
        strict,
    )


if __name__ == "__main__":
    check(sys.argv[1])
