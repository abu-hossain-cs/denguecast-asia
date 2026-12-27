"""Validate the weather archive and derive grid summaries for quality checks only."""

import argparse
import csv
import hashlib
import json
import math
from calendar import isleap
from collections import Counter, defaultdict
from collections.abc import Iterator, Mapping
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import fmean

import pyarrow as pa
import pyarrow.parquet as pq

from denguecast.ingest.era5 import LAST_YEAR, RAW, START_YEAR, UNITS, checked, tasks
from denguecast.origins import DAY, month_end

OFFSET = {"MY": 8, "BD": 6}
PILOT = "REAL_ERA5_GRID_QC_ONLY"
CREDIT = (
    "ERA5 via Open-Meteo (https://open-meteo.com/), ECMWF, Copernicus Climate Change "
    "Service. Modified for local calendar summaries and derived humidity. "
    "CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ "
    "https://doi.org/10.24381/cds.adbb2d47"
)


@dataclass(frozen=True)
class Weather:
    tmean_c: float
    tmin_c: float
    tmax_c: float
    precipitation_mm: float
    rh_pct: float

    def __post_init__(self):
        if not (
            all(math.isfinite(v) for v in vars(self).values())
            and self.tmin_c <= self.tmean_c <= self.tmax_c
            and self.precipitation_mm >= 0
            and 0 <= self.rh_pct <= 100
        ):
            raise ValueError("Invalid weather summary")


def humidity(t: float, td: float) -> float:
    """Magnus approximation over water, temperatures in degrees Celsius."""
    if not (-100 <= t <= 65 and -100 <= td <= t + 0.100000001):
        raise ValueError("Temperature or dew point outside pilot checks")
    td = min(t, td)  # Only one displayed increment is tolerated, logged in build().
    return 100 * math.exp(17.67 * (td / (243.5 + td) - t / (243.5 + t)))


def hourly_days(hourly: dict, year: int, country: str) -> Iterator[tuple[date, Weather]]:
    days = 365 + isleap(year)
    size = (days + 1) * 24
    if set(hourly) != set(UNITS) or any(len(series) != size for series in hourly.values()):
        raise ValueError("Missing or unexpected hourly fields or length")
    times = hourly["time"]
    temp, dew = hourly["temperature_2m"], hourly["dew_point_2m"]
    rain = hourly["precipitation"]
    first = datetime(year - 1, 12, 31)
    rh = []
    for i, stamp in enumerate(times):
        if stamp != (first + timedelta(hours=i)).isoformat(timespec="minutes"):
            raise ValueError("Missing, duplicate or out-of-order UTC hour")
        if (
            any(
                type(v) not in (int, float) or not math.isfinite(v)
                for v in (temp[i], dew[i], rain[i])
            )
            or rain[i] < 0
        ):
            raise ValueError("Invalid hourly observation")
        rh.append(humidity(temp[i], dew[i]))
    for d in range(days):
        # Instantaneous readings at 00..23. Precipitation is for the preceding hour,
        # hence use stamps 01..00 (next midnight), once each.
        j = 24 - OFFSET[country] + d * 24
        t = temp[j : j + 24]
        yield (
            date(year, 1, 1) + d * DAY,
            Weather(
                fmean(t), min(t), max(t), math.fsum(rain[j + 1 : j + 25]), fmean(rh[j : j + 24])
            ),
        )


def weighted_daily(
    day: date, cells: Mapping[str, Weather], people: Mapping[str, int], released: date
) -> Weather:
    """Use a dated population layer, with exactly one entry per contributing cell."""
    if (
        not cells
        or cells.keys() != people.keys()
        or type(released) is not date
        or released > day
    ):
        raise ValueError("Incomplete or future population layer")
    if any(type(n) is not int or n < 0 for n in people.values()) or not sum(people.values()):
        raise ValueError("Invalid population weights")
    return Weather(
        **{
            field: fmean(
                [getattr(cells[k], field) for k in people], weights=list(people.values())
            )
            for field in Weather.__annotations__
        }
    )


def periods(first: date, last: date, unit: str) -> Iterator[tuple[date, date]]:
    """Only complete periods. Edges may be partial, interior gaps are errors."""
    if unit not in {"week", "month"} or last < first:
        raise ValueError("Invalid period range")
    if unit == "week":
        start = first + ((6 - first.weekday()) % 7) * DAY
        while start + 6 * DAY <= last:
            yield start, start + 6 * DAY
            start += 7 * DAY
    else:
        start = first if first.day == 1 else month_end(first.year, first.month) + DAY
        while (end := month_end(start.year, start.month)) <= last:
            yield start, end
            start = end + DAY


def summarize(days: Mapping[date, Weather], start: date, end: date) -> Weather:
    try:
        rows = [days[start + i * DAY] for i in range((end - start).days + 1)]
    except KeyError as exc:
        raise ValueError("Incomplete period") from exc
    return Weather(
        fmean(r.tmean_c for r in rows),
        min(r.tmin_c for r in rows),
        max(r.tmax_c for r in rows),
        math.fsum(r.precipitation_mm for r in rows),
        fmean(r.rh_pct for r in rows),
    )


def write_table(path: Path, rows: list[dict], label: str, credit: str) -> str:
    if not rows or any(row["dataset"] != label for row in rows):
        raise ValueError("Missing or mixed dataset markers")
    table = pa.Table.from_pylist(rows).replace_schema_metadata(
        {"dataset": label, "provenance": credit, "eligible_for_modelling": "false"}
    )
    with path.open("xb") as dest:
        pq.write_table(table, dest, compression="zstd")
    if not pq.read_table(path).equals(table, check_metadata=True):
        raise ValueError("Parquet round-trip failed")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(cache: Path, out: Path) -> dict:
    grids = defaultdict(dict)
    receipts = []
    flags = []
    for country, year in tasks():
        receipt, sites = checked(cache, country, year)
        receipts.append(receipt)
        for site in sites:
            series = grids[country, site["latitude"], site["longitude"]]
            for day, obs in hourly_days(site["hourly"], year, country):
                if day in series:
                    raise ValueError("Duplicate grid day")
                series[day] = obs
            h = site["hourly"]
            for stamp, t, td in zip(
                h["time"], h["temperature_2m"], h["dew_point_2m"], strict=True
            ):
                if td > t:
                    flags.append(
                        {
                            "country": country,
                            "latitude": site["latitude"],
                            "longitude": site["longitude"],
                            "utc": stamp + "Z",
                            "air_c": t,
                            "dewpoint_c": td,
                            "action": "RH capped at 100% for grid QC only",
                        }
                    )
    counts = Counter()
    rows = []
    for (country, lat, lon), series in sorted(grids.items()):
        first, last = date(START_YEAR[country], 1, 1), date(LAST_YEAR, 12, 31)
        if (
            len(series) != (last - first).days + 1
            or min(series) != first
            or max(series) != last
        ):
            raise ValueError("Grid coverage mismatch")
        counts[f"{country}_grid_days"] += len(series)
        for unit in ["week", "month"] if country == "MY" else ["month"]:
            covered = 0
            for start, end in periods(first, last, unit):
                counts[f"{country}_grid_{unit}s"] += 1
                covered += (end - start).days + 1
                rows.append(
                    {
                        "dataset": PILOT,
                        "country": country,
                        "latitude": lat,
                        "longitude": lon,
                        "unit": unit,
                        "start": start,
                        "end": end,
                        "available_at_issue": None,
                        "release_vintage": "UNKNOWN",
                        **asdict(summarize(series, start, end)),
                    }
                )
            counts[f"{country}_{unit}_edge_days_omitted"] += len(series) - covered
    out.mkdir(parents=True, exist_ok=False)
    with (out / "manifest.csv").open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=receipts[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(receipts)
    report = {
        "dataset": PILOT,
        "credit": CREDIT,
        "receipts_verified": len(receipts),
        "grid_cells": len(grids),
        "local_hours_over_cells": 24 * sum(map(len, grids.values())),
        **counts,
        "period_rows": len(rows),
        "flags": flags,
        "complete_periods_only": True,
        "availability_at_historical_issue": "UNVERIFIED",
        "population_weighted": False,
        "case_join": False,
        "eligible_for_modelling": False,
        "parquet_sha256": write_table(out / "era5_periods.parquet", rows, PILOT, CREDIT),
    }
    (out / "quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=RAW)
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    args = parser.parse_args()
    print(json.dumps(build(args.cache, args.out), indent=2))
