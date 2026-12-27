"""Population-weighted climate reconstruction. No evidence of release at past issue times."""

import hashlib
import json
from collections import defaultdict
from datetime import date

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from denguecast.ingest.bulk import BOX, ROOT, VARS, parts
from denguecast.ingest.geography import DEST, START, save
from denguecast.origins import DAY
from denguecast.process.climate import CREDIT, Weather, periods, summarize

FIRST = date(2013, 12, 31)
FIELDS = ("tmean_c", "tmin_c", "tmax_c", "precipitation_mm", "rh_pct")


def rebuild():
    """Map non-overlapping hourly slabs to disk, skipping 2021 overlap in the first chunk."""
    log = []
    for iso, (s, n, w, e) in BOX.items():
        begin = date(START[iso] - 1, 12, 31)
        size = (date(2026, 1, 1) - begin).days * 24
        for var in VARS:
            disk = np.memmap(
                ROOT / f"{iso}_{var}.f32", mode="w+", dtype="f4", shape=(size, n - s, e - w)
            )
            cursor = 0
            for part, day in parts():
                if iso == "BGD" and day.year < 2019:
                    continue
                with np.load(ROOT / f"{part}_{var}.npz") as f:
                    block = f[iso]
                    first = date.fromisoformat(str(f["first"]))
                    offset = (first - begin).days * 24
                    skip = max(0, cursor - offset)
                    if offset > cursor or skip >= block.shape[-1]:
                        raise ValueError("Weather time gap")
                    body = np.moveaxis(block[..., skip:], -1, 0)
                    if body.shape[1:] != (n - s, e - w) or not np.isfinite(body).all():
                        raise ValueError("Weather cell gap")
                    disk[cursor : cursor + len(body)] = body
                    log.append(
                        (
                            iso,
                            var,
                            begin + cursor // 24 * DAY,
                            len(body),
                            str(f["url"]),
                            str(f["etag"]).strip('"'),
                            hashlib.sha256(body.tobytes()).hexdigest(),
                        )
                    )
                    cursor += len(body)
            if cursor != size:
                raise ValueError("End of archive missing")
            disk.flush()
            del disk
    save(DEST / "archive.csv", "iso variable utc_start hours object etag float32_sha256", log)


def matrix(rows, iso):
    s, n, w, e = BOX[iso]
    ids = sorted({r["shape_id"] for r in rows})
    a = np.zeros((len(ids), n - s, e - w))
    for r in rows:
        y, x = round((90 + r["latitude"]) * 4) - s, round((180 + r["longitude"]) * 4) - w
        if not 0 <= y < n - s or not 0 <= x < e - w or r["weight"] < 0:
            raise ValueError("Invalid grid")
        a[ids.index(r["shape_id"]), y, x] += r["weight"]
    a = a.reshape(len(ids), -1)
    if not np.allclose(a.sum(1), 1, rtol=0, atol=1e-8):
        raise ValueError("Incomplete weights")
    return ids, a / a.sum(1)[:, None]


def main():
    rebuild()
    aggregate()


def aggregate():
    weights = pq.read_table(DEST / "weights.parquet").to_pylist()
    report = {}
    for iso, (s, n, w, e) in BOX.items():
        start = START[iso]
        begin = date(start - 1, 12, 31)
        country = {"MYS": "MY", "BGD": "BD"}[iso]
        offset = {"MY": 8, "BD": 6}[country]
        t, d, p = [
            np.memmap(ROOT / f"{iso}_{v}.f32", mode="r", dtype="f4").reshape(
                -1, (n - s) * (e - w)
            )
            for v in VARS
        ]
        days = defaultdict(dict)
        flags = 0
        max_diff = 0.0
        for year in range(start, 2026):
            ids, a = matrix([r for r in weights if r["iso"] == iso and r["year"] == year], iso)
            first = date(year, 1, 1)
            count = (date(year + 1, 1, 1) - first).days
            for j in range(0, count, 14):
                span = min(14, count - j)
                i = ((first - begin).days + j) * 24 - offset
                sl = slice(i, i + span * 24)
                air = t[sl].astype(float)
                dew = d[sl].astype(float)
                precip = p[i + 1 : i + 1 + span * 24].astype(float)
                if (precip < 0).any() or air.max() > 65 or dew.min() < -100:
                    raise ValueError("Units")
                flags += int((dew > air).sum())
                max_diff = max(max_diff, float((dew - air).max()))
                if max_diff > 0.10001:
                    raise ValueError(("Dew point review", iso, year, max_diff))
                rh = 100 * np.exp(17.67 * (dew / (243.5 + dew) - air / (243.5 + air)))
                means, mins, maxes, rain, hum = [
                    getattr(x.reshape(span, 24, -1), mode)(axis=1) @ a.T
                    for x, mode in [
                        (air, "mean"),
                        (air, "min"),
                        (air, "max"),
                        (precip, "sum"),
                        (np.minimum(100, rh), "mean"),
                    ]
                ]
                for k, area in enumerate(ids):
                    for z in range(span):
                        days[area][first + (j + z) * DAY] = Weather(
                            means[z, k], mins[z, k], maxes[z, k], rain[z, k], hum[z, k]
                        )
        rows = []
        for area, obs in days.items():
            for unit in ["week", "month"] if country == "MY" else ["month"]:
                for left, right in periods(date(start, 1, 1), date(2025, 12, 31), unit):
                    summary = summarize(obs, left, right)
                    rows.append(
                        dict(
                            shape_id=area,
                            unit=unit,
                            start=left,
                            end=right,
                            **{f: round(float(getattr(summary, f)), 4) for f in FIELDS},
                            use="RETROSPECTIVE_QC_ONLY",
                            available_at_issue=None,
                        )
                    )
        out = DEST / f"{iso}_climate.parquet"
        tab = pa.Table.from_pylist(rows).replace_schema_metadata(
            {
                "credit": CREDIT,
                "weights": "WorldPop, geoBoundaries and OpenStreetMap contributors.",
                "eligible_for_modelling": "false",
            }
        )
        pq.write_table(tab, out, compression="zstd")
        report[iso] = {
            "areas": len(days),
            "first_year": start,
            "last_year": 2025,
            "periods": len(rows),
            "grid_hours": (n - s) * (e - w) * 24 * (date(2026, 1, 1) - date(start, 1, 1)).days,
            "rh_capped_grid_hours": flags,
            "max_excess_c": round(max_diff, 5),
            "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        }
        print(iso, report[iso], flush=True)
    (DEST / "quality.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
