"""Pinned ADM1 boundaries and historical WorldPop rasters. No surveillance input."""

import csv
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import Window

ROOT = Path("data/raw/geography")
DEST = Path("data/geography")
GB = "8ce2700661a28ee944350e2b329bbabb58d2ff83"
WP = "https://data.worldpop.org/GIS/Population/"
START = {"MYS": 2014, "BGD": 2020}


def sources():
    for iso, start in START.items():
        for suffix in ["-metaData.json", ".geojson"]:
            yield (
                iso + suffix,
                (
                    f"https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/{GB}"
                    f"/releaseData/gbOpen/{iso}/ADM1/geoBoundaries-{iso}-ADM1{suffix}"
                ),
            )
        for year in range(start, 2026):
            url = (
                f"{WP}Global_2015_2030/R2025A/{year}/{iso}/v1/100m/constrained/"
                f"{iso.lower()}_pop_{year}_CN_100m_R2025A_v1.tif"
            )
            if year == 2014:
                url = f"{WP}Global_2000_2020/2014/MYS/mys_ppp_2014.tif"
            yield f"{iso}{year}.tif", url


def fetch(pair):
    name, url = pair
    file = ROOT / name
    if not file.exists():
        for attempt in range(3):
            try:
                with urlopen(url, timeout=120) as r:
                    content = r.read()
                    if name.endswith(".tif"):
                        if content[:2] != b"II" or len(content) < 1_000_000:
                            raise ValueError("Incomplete raster")
                    else:
                        json.loads(content)
                with file.open("xb") as stream:
                    stream.write(content)
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
                time.sleep(5)
    sha = hashlib.file_digest(file.open("rb"), "sha256").hexdigest()
    print(name, file.stat().st_size, flush=True)
    return {
        "asset": name,
        "url": url,
        "sha256": sha,
        "retrieved_utc": datetime.fromtimestamp(file.stat().st_mtime, UTC).isoformat(),
    }


def weights(iso, year):
    features = json.loads((ROOT / (iso + ".geojson")).read_bytes())["features"]
    areas = [f["properties"] for f in features]
    if len(areas) != {"MYS": 16, "BGD": 8}[iso] or len({a["shapeID"] for a in areas}) != len(
        areas
    ):
        raise ValueError("Check ADM1 crosswalk")
    totals = {}
    outside = 0.0
    with rasterio.open(ROOT / f"{iso}{year}.tif") as ds:
        if ds.crs.to_epsg() != 4326 or ds.count != 1 or ds.transform.b or ds.transform.d:
            raise ValueError("Expected an unrotated WGS84 raster")
        if year != 2014 and "CC-BY-4.0" not in str(ds.tags()):
            raise ValueError("Check population licence")
        x = np.rint(4 * (ds.transform.c + ds.transform.a * (np.arange(ds.width) + 0.5))).astype(
            int
        )
        for i in range(0, ds.height, 256):
            w = Window(0, i, ds.width, min(256, ds.height - i))
            pix = ds.read(1, window=w, masked=True).filled(0)
            if not np.isfinite(pix).all() or np.any(pix < 0):
                raise ValueError("Invalid population")
            y = np.rint(
                4 * (ds.transform.f + ds.transform.e * (np.arange(i, i + w.height) + 0.5))
            ).astype(int)
            m = rasterize(
                [(f["geometry"], n + 1) for n, f in enumerate(features)],
                out_shape=pix.shape,
                transform=ds.window_transform(w),
                dtype="uint8",
            )
            outside += pix[m == 0].sum(dtype=float)
            r, c = np.nonzero((pix > 0) & (m > 0))
            if not len(r):
                continue
            idx = m[r, c].astype(int) * 1_000_000 + y[r] * 1000 + x[c]
            ids, inv = np.unique(idx, return_inverse=True)
            for code, total in zip(ids, np.bincount(inv, pix[r, c]), strict=True):
                totals[code] = totals.get(code, 0.0) + total
    rows = []
    for n, a in enumerate(areas):
        cells = {k % 1_000_000: v for k, v in totals.items() if k // 1_000_000 == n + 1}
        total = sum(cells.values())
        if total <= 0:
            raise ValueError(a)
        for k, v in sorted(cells.items()):
            rows.append(
                (
                    iso,
                    year,
                    a["shapeID"],
                    a["shapeName"],
                    (k // 1000) / 4,
                    (k % 1000) / 4,
                    round(v, 5),
                    round(v / total, 12),
                )
            )
    return rows, (iso, year, len(rows), round(sum(totals.values()), 3), round(outside, 3))


def save(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(rows)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    DEST.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        receipts = list(pool.map(fetch, sources()))
    save(
        DEST / "sources.csv",
        "asset url sha256 retrieved_utc",
        [list(r.values()) for r in receipts],
    )
    detail, audit = [], []
    for iso, first in START.items():
        for year in range(first, 2026):
            rows, log = weights(iso, year)
            print(log, flush=True)
            audit.append(log)
            detail.extend(rows)
    save(DEST / "coverage.csv", "iso year area_cells assigned_people unmatched_people", audit)
    import pyarrow as pa
    import pyarrow.parquet as pq

    cols = (
        "iso",
        "year",
        "shape_id",
        "source_name",
        "latitude",
        "longitude",
        "people",
        "weight",
    )
    table = pa.Table.from_pylist([dict(zip(cols, row, strict=True)) for row in detail])
    pq.write_table(
        table.replace_schema_metadata(
            {
                "scope": "RETROSPECTIVE_QC_ONLY",
                "release_history": "UNKNOWN",
                "credit": "WorldPop, geoBoundaries and OpenStreetMap contributors. See README.",
            }
        ),
        DEST / "weights.parquet",
        compression="zstd",
    )


if __name__ == "__main__":
    main()
