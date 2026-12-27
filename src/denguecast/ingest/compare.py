"""Point comparison with a public, CDS-derived ERA5 replica, never a live CDS request."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.request import urlopen

import numpy as np
from numcodecs import Blosc

from .bulk import ROOT, VARS
from .era5 import RAW, cells, checked
from .geography import DEST, save

ARCO = "https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3"
NAMES = ("2m_temperature", "2m_dewpoint_temperature", "total_precipitation")
STAMP = [
    datetime(y, m, 15, h)
    for y in (2020, 2023, 2025)
    for m, h in ((1, 0), (4, 6), (7, 12), (10, 18))
]


def pull(name):
    cache = ROOT.parent / "arco"
    cache.mkdir(exist_ok=True)
    path = cache / name.replace("/", "_")
    if not path.exists():
        with urlopen(f"{ARCO}/{name}", timeout=75) as r:
            content = r.read()
        path.write_bytes(content)
    return path.read_bytes()


def extract(item):
    dt, j = item
    hour = int((dt - datetime(1900, 1, 1)).total_seconds() / 3600)
    key = f"{NAMES[j]}/{hour}.0.0"
    b = pull(key)
    values = np.frombuffer(Blosc().decode(b), dtype="<f4").reshape((721, 1440)).astype(float)
    values = values * 1000 if j == 2 else values - 273.15
    rows = []
    for c in ("MY", "BD"):
        _, sites = checked(RAW, c, dt.year)
        for (lat, lon), site in zip(cells(c), sites, strict=True):
            h = site["hourly"]
            v = h[VARS[j]][h["time"].index(dt.isoformat(timespec="minutes"))]
            ref = values[round((90 - lat) * 4), round(lon * 4)]
            if not np.isfinite(ref):
                raise ValueError(key)
            rows.append(
                [
                    dt.isoformat() + "Z",
                    c,
                    lat,
                    lon,
                    VARS[j],
                    v,
                    round(ref, 5),
                    round(v - ref, 5),
                ]
            )
    return rows, [key, hashlib.sha256(b).hexdigest()]


def main():
    m = json.loads(pull(".zmetadata"))["metadata"]
    assert m["time/.zattrs"]["units"].startswith("hours since 1900-01-01")
    for name, seq in [
        ("latitude", np.arange(90, -90.1, -0.25)),
        ("longitude", np.arange(0, 360, 0.25)),
    ]:
        unit = m[name + "/.zarray"]["dtype"]
        assert np.array_equal(np.frombuffer(Blosc().decode(pull(name + "/0")), dtype=unit), seq)
    rows, logs = [], []
    with ThreadPoolExecutor(5) as pool:
        for pairs, receipt in pool.map(extract, [(d, j) for d in STAMP for j in range(3)]):
            rows.extend(pairs)
            logs.append(receipt)
    DEST.mkdir(exist_ok=True)
    save(
        DEST / "comparison.csv",
        "utc country lat lon variable open_meteo arco_era5 difference",
        rows,
    )
    save(DEST / "arco.csv", "key sha256", logs)
    for name in VARS:
        d = np.array([r[-1] for r in rows if r[4] == name])
        print(name, len(d), d.mean(), abs(d).mean(), abs(d).max())


if __name__ == "__main__":
    main()
