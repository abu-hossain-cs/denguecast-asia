"""Match the exact Open-Meteo bulk slabs to public ARCO ERA5 at the pilot hours."""

import csv
import hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from numcodecs import Blosc

from denguecast.process.regional import matrix

from .bulk import BOX, ROOT, VARS, download, parts
from .compare import NAMES, STAMP, pull
from .geography import DEST, save

FIELDS = (
    "utc iso variable grid_cells grid_bias grid_mae grid_max_abs "
    "areas area_bias area_mae area_max_abs"
)
REGIONS = {"MYS": "MY", "BGD": "BD"}


def load_csv(name):
    with (DEST / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def slab(row, var):
    """Check the entire decoded slab against the original regional build receipt."""
    part = Path(row["object"]).stem
    with np.load(ROOT / f"{part}_{var}.npz", allow_pickle=False) as raw:
        if str(raw["url"]) != row["object"] or str(raw["etag"]).strip('"') != row["etag"]:
            raise ValueError("Object version mismatch")
        start = datetime.fromisoformat(row["utc_start"])
        offset = (start - datetime.fromisoformat(str(raw["first"]))).days * 24
        if offset < 0:
            raise ValueError("Incorrect UTC origin")
        hours = int(row["hours"])
        arr = raw[row["iso"]][:, :, offset : offset + hours]
        digest = hashlib.sha256(np.moveaxis(arr, -1, 0).tobytes()).hexdigest()
        if digest != row["float32_sha256"] or arr.shape[-1] != hours:
            raise ValueError("Bulk receipt mismatch")
    return arr


def align(values, box):
    # OM rows run south to north from -90. ARCO starts at +90 and decreases.
    # OM longitudes start at -180. ARCO uses 0 through 359.75.
    s, n, w, e = box
    if values.shape != (721, 1440):
        raise ValueError("Unexpected ARCO grid")
    y = 720 - np.arange(s, n)
    x = (np.arange(w, e) - 720) % 1440
    return values[np.ix_(y, x)]


def reference(stamp, var, receipts):
    hour = int((stamp - datetime(1900, 1, 1)).total_seconds() / 3600)
    key = f"{NAMES[VARS.index(var)]}/{hour}.0.0"
    raw = pull(key)
    if hashlib.sha256(raw).hexdigest() != receipts[key]:
        raise ValueError("ARCO receipt mismatch")
    values = np.frombuffer(Blosc().decode(raw), dtype="<f4").reshape(721, 1440).astype(float)
    return values * 1000 if var == "precipitation" else values - 273.15


def summary(delta):
    if not delta.size or not np.isfinite(delta).all():
        raise ValueError("Invalid paired data")
    return [
        delta.size,
        *[
            round(float(x), 8)
            for x in (delta.mean(), np.abs(delta).mean(), np.abs(delta).max())
        ],
    ]


def compare_points(ref, box, points):
    s, n, w, e = box
    if len(points) != 4:
        raise ValueError("Expected four points per box")
    seen = set()
    for row in points:
        y = round((90 + float(row["lat"])) * 4) - s
        x = round((180 + float(row["lon"])) * 4) - w
        if not (0 <= y < n - s and 0 <= x < e - w) or (y, x) in seen:
            raise ValueError("Invalid point coordinates")
        seen.add((y, x))
        if abs(ref[y, x] - float(row["arco_era5"])) > 0.0000051:
            raise ValueError("Pilot and regional coordinates disagree")


def plan(rows):
    work = {}
    for iso in BOX:
        for var in VARS:
            for t in STAMP:
                matches = []
                for r in rows:
                    if (r["iso"], r["variable"]) != (iso, var):
                        continue
                    start = datetime.fromisoformat(r["utc_start"])
                    if start <= t < start + timedelta(hours=int(r["hours"])):
                        matches.append((r, int((t - start).total_seconds() / 3600)))
                if len(matches) != 1:
                    raise ValueError("Missing or overlapping UTC slab")
                row, h = matches[0]
                work.setdefault((iso, var, row["object"]), []).append((row, t, h))
    return work


def main():
    work = plan(load_csv("archive.csv"))
    starts = dict(parts())
    jobs = sorted({(Path(url).stem, starts[Path(url).stem], var) for iso, var, url in work})
    ROOT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(download, jobs))
    checks = {r["key"]: r["sha256"] for r in load_csv("arco.csv")}
    pilot = load_csv("comparison.csv")
    weights = pq.read_table(DEST / "weights.parquet").to_pylist()
    matrices = {
        (iso, y): matrix([r for r in weights if r["iso"] == iso and r["year"] == y], iso)[1]
        for iso in BOX
        for y in {t.year for t in STAMP}
    }
    results = []
    for (iso, var, _), group in work.items():
        data = slab(group[0][0], var)
        for _row, stamp, hour in group:
            utc = stamp.isoformat() + "Z"
            ref = align(reference(stamp, var, checks), BOX[iso])
            points = [
                r
                for r in pilot
                if (r["utc"], r["country"], r["variable"]) == (utc, REGIONS[iso], var)
            ]
            compare_points(ref, BOX[iso], points)
            delta = (data[:, :, hour].astype(float) - ref).ravel()
            regional = matrices[iso, stamp.year] @ delta
            results.append([utc, iso, var, *summary(delta), *summary(regional)])
    save(DEST / "bulk_comparison.csv", FIELDS, sorted(results))


if __name__ == "__main__":
    main()
