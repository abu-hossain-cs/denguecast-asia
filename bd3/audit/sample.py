"""Deterministic source sample. No outcome enters the allocation."""

import hashlib
import json
import random
import sys
import urllib.request as url
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path

import pandas as pd


def sample(dev):
    rng = random.Random(29501)
    x = pd.read_csv(
        dev / "dengue_district_daily.csv", usecols=["region", "division", "region_type"]
    )
    z = x[x.region_type == "district"].drop_duplicates()
    assert len(z) == 64
    m = pd.read_csv(
        dev / "source_manifest.csv",
        usecols=["date", "status", "original_url", "archive_url", "sha256", "era"],
    )
    m = m[(m.status == "parsed") & (m.date < "2026-01-01")].sort_values("date")
    assert m.date.min() >= "2022-01-01"
    pool = {}
    for div, g in z.groupby("division"):
        queue = sorted(set(g.region) - {"Dhaka"})
        rng.shuffle(queue)
        pool[div] = queue
    rows = []
    for year in range(2022, 2026):
        selected = ["Dhaka"]
        for div in sorted(pool):
            if div != "Dhaka":
                selected.append(
                    pool[div].pop()
                    if pool[div]
                    else rng.choice(sorted(z[z.division == div].region))
                )
        while len(selected) < 25:
            options = sorted([r for queue in pool.values() for r in queue if r not in selected])
            if options:
                r = rng.choice(options)
                pool[z[z.region == r].division.iloc[0]].remove(r)
            else:
                r = rng.choice(sorted(set(z.region) - set(selected)))
            selected.append(r)
        rng.shuffle(selected)
        for q in range(4):
            dates = m[
                (m.date.str[:4] == str(year)) & ((m.date.str[5:7].astype(int) - 1) // 3 == q)
            ]
            indices = list(dates.index)
            rng.shuffle(indices)
            for _ in range(6 + (q == year % 4)):
                a = selected.pop()
                pick = [m.loc[indices.pop()].to_dict() for _ in range(4)]
                rows.append(
                    dict(
                        id=len(rows) + 1,
                        district=a,
                        division=z[z.region == a].division.iloc[0],
                        quarter=q + 1,
                        candidates=pick,
                    )
                )
    assert len(set(r["district"] for r in rows)) == 64
    return rows


def acquire(base, r):
    for idx, c in enumerate(r["candidates"]):
        p = base / "pdf" / (c["date"] + ".pdf")
        for key in ("original_url", "archive_url"):
            link = c[key]
            if (
                not isinstance(link, str)
                or not link.startswith(
                    ("https://dashboard.dghs.gov.bd/", "https://web.archive.org/")
                )
                or not link.endswith(c["date"].replace("-", "") + "_dengue_all.pdf")
            ):
                continue
            try:
                raw = p.read_bytes() if p.exists() else url.urlopen(link, timeout=125).read()
                if (
                    not raw.startswith(b"%PDF")
                    or hashlib.sha256(raw).hexdigest() != c["sha256"]
                ):
                    continue
                if not p.exists():
                    p.write_bytes(raw)
                return (r["id"], idx, key, c["date"])
            except (OSError, HTTPException):
                continue
    return (r["id"], -1, "unavailable", "")


if __name__ == "__main__":
    base = Path(sys.argv[1])
    dev = Path((base / "development").read_text().strip())
    rows = sample(dev)
    (base / "sample.json").write_text(json.dumps(rows, indent=2))
    fixed = (
        pd.read_csv(Path(__file__).with_name("selection.csv")).set_index("id").date.to_dict()
    )
    for row in rows:
        row["candidates"] = [c for c in row["candidates"] if c["date"] == fixed[row["id"]]]
        if len(row["candidates"]) != 1:
            raise ValueError("Selection changed")
    with ThreadPoolExecutor(6) as ex:
        for k in ex.map(lambda r: acquire(base, r), rows):
            print(*k, flush=True)
