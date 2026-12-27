"""Download weather only, for two predefined ERA5 test boxes. No case API is used."""

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import Request, urlopen

from .access import tiny_request

BASE = "https://archive-api.open-meteo.com/v1/archive"
START_YEAR = {"MY": 2014, "BD": 2020}
LAST_YEAR = 2025
RAW = Path("data/raw/era5-pilot")
MAX_BYTES = 4_000_000
UNITS = {"time": "iso8601", "temperature_2m": "°C", "dew_point_2m": "°C", "precipitation": "mm"}


def cells(country: str) -> list[tuple[float, float]]:
    north, west, south, east = tiny_request(country)["area"]
    return [(lat, lon) for lat in (south, north) for lon in (west, east)]


def query(country: str, year: int) -> str:
    if country not in START_YEAR or not START_YEAR[country] <= year <= LAST_YEAR:
        raise ValueError("Outside approved weather pilot")
    grid = cells(country)
    lat = ",".join(f"{y:.2f}" for y, _ in grid)
    lon = ",".join(f"{x:.2f}" for _, x in grid)
    # UTC padding for the first local day and the preceding-hour precipitation convention.
    return (
        f"{BASE}?latitude={lat}&longitude={lon}&start_date={year - 1}-12-31"
        f"&end_date={year}-12-31&hourly=temperature_2m,dew_point_2m,precipitation"
        "&models=era5&timezone=GMT&cell_selection=nearest&elevation=nan,nan,nan,nan"
    )


def parse(raw: bytes, country: str) -> list[dict]:
    data = json.loads(raw)
    if not isinstance(data, list) or len(data) != 4:
        raise ValueError("Expected four grid cells")
    for site, coords in zip(data, cells(country), strict=True):
        if (site["latitude"], site["longitude"]) != coords or site["utc_offset_seconds"] != 0:
            raise ValueError("Unexpected cell or UTC offset")
        if site["hourly_units"] != UNITS:
            raise ValueError("Unexpected weather units")
    return data


def archive(root: Path, country: str, year: int, raw: bytes, received: str) -> None:
    url = query(country, year)
    parse(raw, country)
    if datetime.fromisoformat(received).utcoffset() != UTC.utcoffset(None):
        raise ValueError("UTC receipt required")
    entry = {
        "country": country,
        "year": year,
        "url": url,
        "retrieved_utc": received,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "source": "Open-Meteo ERA5",
        "licence": "CC BY 4.0",
        "terms": "https://open-meteo.com/en/licence",
        "release_vintage": "UNKNOWN",
        "use": "CLIMATE_QC_ONLY",
    }
    folder = root / f"{country}_{year}"
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "response.json").open("xb") as f:
        f.write(raw)
    with (folder / "receipt.json").open("x", encoding="utf-8") as f:
        json.dump(entry, f, indent=2)
        f.write("\n")


def checked(root: Path, country: str, year: int) -> tuple[dict, list[dict]]:
    folder = root / f"{country}_{year}"
    receipt = json.loads((folder / "receipt.json").read_text(encoding="utf-8"))
    raw = (folder / "response.json").read_bytes()
    if (
        receipt["url"] != query(country, year)
        or receipt["country"] != country
        or receipt["year"] != year
        or receipt["licence"] != "CC BY 4.0"
        or receipt["source"] != "Open-Meteo ERA5"
        or receipt["terms"] != "https://open-meteo.com/en/licence"
        or receipt["release_vintage"] != "UNKNOWN"
        or receipt["use"] != "CLIMATE_QC_ONLY"
        or datetime.fromisoformat(receipt["retrieved_utc"]).utcoffset() != UTC.utcoffset(None)
        or receipt["bytes"] != len(raw)
        or receipt["sha256"] != hashlib.sha256(raw).hexdigest()
    ):
        raise ValueError("Weather cache or receipt mismatch")
    return receipt, parse(raw, country)


def tasks():
    for country, start in START_YEAR.items():
        for year in range(start, LAST_YEAR + 1):
            yield country, year


def acquire(root: Path) -> None:
    last = None
    for country, year in tasks():
        if (root / f"{country}_{year}").exists():
            checked(root, country, year)
            continue
        # Each request covers four locations and about 26 fortnights.
        if last is not None:
            time.sleep(max(0, 16 - (time.monotonic() - last)))
        last = time.monotonic()
        req = Request(
            query(country, year),
            headers={"User-Agent": "DengueCast-Asia/0.1 (university research)"},
        )
        with urlopen(req, timeout=90) as response:
            if (
                response.status != 200
                or response.headers.get_content_type() != "application/json"
            ):
                raise ValueError("Invalid weather response")
            raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Weather response too large")
        archive(root, country, year, raw, datetime.now(UTC).isoformat(timespec="seconds"))
        print(country, year, "archived", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=RAW)
    acquire(parser.parse_args().cache)
