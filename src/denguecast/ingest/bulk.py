"""Bounded reads of Open-Meteo's public ERA5 archive on AWS. No case source."""

import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import requests
from omfiles import OmFileReader

ROOT = Path("data/raw/era5-aws")
URL = "https://openmeteo.s3.amazonaws.com/data/copernicus_era5"
VARS = ("temperature_2m", "dew_point_2m", "precipitation")
BOX = {"MYS": (363, 390, 1118, 1198), "BGD": (442, 467, 1072, 1092)}
END = date(2025, 12, 31)
EPOCH = date(1970, 1, 1)


def parts():
    for year in range(2013, 2022):
        yield f"year_{year}", date(year, 1, 1)
    for n in range(904, (END - EPOCH).days // 21 + 1):
        yield f"chunk_{n}", EPOCH + timedelta(days=21 * n)


class Ranges:
    """Read adjacent byte ranges once per stripe. Verify response identity and length."""

    def __init__(self, url):
        self.url = url
        self.http = requests.Session()
        self.tag = None
        self.annual = "year_" in url
        self.footer, self.tail, self.length = self.get("-3300000" if self.annual else "-360000")
        self.cache = b""
        self.offset = 0

    def get(self, spec):
        for attempt in range(4):
            try:
                r = self.http.get(
                    self.url,
                    headers={"Range": "bytes=" + spec},
                    verify=os.getenv("SSL_CERT_FILE") or True,
                    timeout=90,
                )
                if r.status_code != 206:
                    raise OSError(f"Range status {r.status_code}")
                bounds, total = r.headers["Content-Range"].split("/")
                lo, hi = map(int, bounds.split()[1].split("-"))
                if hi - lo + 1 != len(r.content):
                    raise OSError("Incomplete range")
                tag = r.headers["ETag"]
                if self.tag and tag != self.tag:
                    raise ValueError("Changed object version")
                self.tag = tag
                return r.content, lo, int(total)
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)

    def size(self, path):
        return self.length

    def cat_file(self, path, start, end):
        if start >= self.tail:
            return self.footer[start - self.tail : end - self.tail]
        if start < self.offset or end > self.offset + len(self.cache):
            ahead = 5_500_000 if self.annual else 3_200_000
            if start > self.length * 0.97:
                ahead = 1_000_000
            block, base, _ = self.get(
                f"{start}-{min(self.length, max(end, start + ahead)) - 1}"
            )
            if base != start:
                raise ValueError("Wrong byte range")
            self.offset, self.cache = base, block
        return self.cache[start - self.offset : end - self.offset]


def download(item):
    part, first, var = item
    path = ROOT / f"{part}_{var}.npz"
    if path.exists():
        return
    link = f"{URL}/{var}/{part}.om"
    try:
        io = Ranges(link)
        reader = OmFileReader.from_fsspec(io, link)
        seconds = reader.shape[-1]
        if reader.shape[:2] != (721, 1440) or seconds not in (504, 8760, 8784):
            raise ValueError(reader.shape)
        result = {}
        for iso, (south, north, west, east) in BOX.items():
            if iso == "BGD" and first.year < 2019:
                continue
            start = (seconds - 24) if first.year == 2013 else 0
            stop = min(seconds, 24 * ((END - first).days + 1))
            data = reader[south:north, west:east, start:stop]
            if not np.isfinite(data).all():
                raise ValueError("Missing climate values")
            result[iso] = data
        reader.close()
        np.savez_compressed(
            path.with_suffix(".partial.npz"),
            **result,
            url=link,
            etag=io.tag,
            first=str(first + timedelta(hours=start)),
            n=stop - start,
        )
        path.with_suffix(".partial.npz").replace(path)
        print(part, var, "ok", flush=True)
    except Exception as exc:
        print(part, var, "FAILED", repr(exc)[:200], flush=True)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    items = [(part, first, var) for part, first in reversed(list(parts())) for var in VARS]
    with ThreadPoolExecutor(12) as pool:
        list(pool.map(download, items))
    if any(not (ROOT / f"{p}_{v}.npz").exists() for p, _, v in items):
        raise SystemExit("Incomplete archive. See log, resolve and resume.")


if __name__ == "__main__":
    main()
