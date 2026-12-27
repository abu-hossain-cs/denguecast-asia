"""Offline Stage 4 exercise. No case reader, external dataset or forecast is accepted."""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

from denguecast.holdout import read_partition
from denguecast.origins import DAY
from denguecast.process.climate import Weather, periods, summarize, weighted_daily, write_table

LABEL = "SYNTHETIC_ONLY"
CREDIT = "Artificial reports, population, weather and geography. No empirical interpretation."
FIRST = date(2019, 12, 29)  # Sunday of the first artificial 2020 week
LAST = date(2025, 12, 31)
AREAS = {f"SYN-{c}-{s}": c for c in ("MY", "BD") for s in ("A", "B")}
DELAY = 7  # Deliberately fictional. Never use as an estimate for either country.
MATURITY = 90


@dataclass(frozen=True, order=True)
class Key:
    country: str
    area_id: str
    unit: str
    start: date
    end: date


@dataclass(frozen=True)
class Report:
    key: Key
    released: date
    cases: int | None
    reason: str = ""
    dataset: str = LABEL


def schedule() -> Iterator[Key]:
    for area, country in AREAS.items():
        for unit in ["week", "month"] if country == "MY" else ["month"]:
            for start, end in periods(FIRST, LAST, unit):
                yield Key(country, area, unit, start, end)


def fixture() -> Iterator[Report]:
    """Native week and month sums come separately from invented daily values."""
    for key in schedule():
        count = sum(
            (key.start.toordinal() + i + ord(key.area_id[-1])) % 11
            for i in range((key.end - key.start).days + 1)
        )
        if key.end == date(2021, 6, 30):
            yield Report(key, key.end + DELAY * DAY, None, "report_missing")
        elif key.end == date(2022, 2, 28):
            yield Report(key, key.end + DELAY * DAY, 0)
        elif key.end == date(2023, 4, 30):
            yield Report(key, key.end + 91 * DAY, count)
        elif key.end == date(2024, 2, 29):
            yield Report(key, key.end + DELAY * DAY, count - 1)
            yield Report(key, key.end + 90 * DAY, count)
            yield Report(key, key.end + 91 * DAY, count + 1)
        else:
            yield Report(key, key.end + DELAY * DAY, count)


def validate(reports: list[Report]) -> dict[Key, list[Report]]:
    required = set(schedule())
    groups = defaultdict(list)
    seen = set()
    for report in reports:
        key = report.key
        if report.dataset != LABEL or key not in required or key.end > LAST:
            raise ValueError("Foreign dataset, geography, calendar or date")
        if type(report.released) is not date or report.released < key.end:
            raise ValueError("Invalid release date")
        if (key, report.released) in seen:
            raise ValueError("Duplicate period and release")
        seen.add((key, report.released))
        if report.cases is None:
            if report.reason not in {"report_missing", "suppressed"}:
                raise ValueError("Missingness requires a reason")
        elif type(report.cases) is not int or report.cases < 0 or report.reason:
            raise ValueError("Invalid count or reason")
        groups[key].append(report)
    if required != groups.keys():
        raise ValueError("Time gap without an explicit missing report")
    return dict(groups)


def snapshot(versions: list[Report], as_of: date, *, delay_days: int) -> Report:
    """Use only versions released by the given local date, respecting the delay floor."""
    if type(delay_days) is not int or delay_days < 0 or not versions:
        raise ValueError("Invalid delay or no versions")
    key = versions[0].key
    if key.end > LAST or any(v.key != key or v.dataset != LABEL for v in versions):
        raise ValueError("Unsafe or mixed versions")
    if key.end + delay_days * DAY > as_of:
        return Report(key, as_of, None, "delay_not_met")
    return max(
        (v for v in versions if v.released <= as_of),
        key=lambda v: v.released,
        default=Report(key, as_of, None, "no_vintage_by_cutoff"),
    )


def weather(area: str) -> dict[date, Weather]:
    """Two imaginary cells per area, with annually dated population weights."""
    days = {}
    for i in range((LAST - FIRST).days + 1):
        day = FIRST + i * DAY
        t = 23 + (i + ord(area[-1])) % 5
        people = {"west": 100 + day.year - 2019, "east": 300}
        cells = {
            "west": Weather(t, t - 3, t + 2, i % 4, 68),
            "east": Weather(t + 2, t - 1, t + 4, i % 5, 74),
        }
        days[day] = weighted_daily(day, cells, people, date(day.year, 1, 1))
    return days


def raw_csv(reports: list[Report]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["dataset", *Key.__annotations__, "released", "cases", "reason"])
    for report in reports:
        writer.writerow(
            [
                report.dataset,
                *asdict(report.key).values(),
                report.released,
                report.cases,
                report.reason,
            ]
        )
    return buf.getvalue().encode("utf-8")


def parse_fixture(raw: bytes) -> list[Report]:
    rows = []
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        value = row["cases"]
        if value and not (value.isascii() and value.isdecimal()):
            raise ValueError("Expected an unsigned integer")
        key = Key(
            row["country"],
            row["area_id"],
            row["unit"],
            date.fromisoformat(row["start"]),
            date.fromisoformat(row["end"]),
        )
        rows.append(
            Report(
                key,
                date.fromisoformat(row["released"]),
                int(value) if value else None,
                row["reason"],
                row["dataset"],
            )
        )
    return rows


def build(out: Path) -> dict:
    # The only loader generates an in-memory fixture. Never scan or accept a case path.
    raw = read_partition(FIRST, LAST, lambda: raw_csv(list(fixture())))
    reports = parse_fixture(raw)
    groups = validate(reports)
    counts = Counter()
    case_rows, climate_rows = [], []
    daily = {a: weather(a) for a in AREAS}
    for key, versions in sorted(groups.items()):
        cutoff = key.end + MATURITY * DAY
        label = snapshot(versions, cutoff, delay_days=0)
        slot = (
            (key.end.timetuple().tm_yday - 1) // 7 + 1 if key.unit == "week" else key.end.month
        )
        common = {"dataset": LABEL, **asdict(key), "synthetic_slot": slot}
        case_rows.append(
            {
                **common,
                "cases": label.cases,
                "missing_reason": label.reason,
                "vintage_date": None
                if label.reason == "no_vintage_by_cutoff"
                else label.released,
                "maturity_date": cutoff,
                "versions": len(versions),
            }
        )
        climate_rows.append(
            {
                **common,
                **asdict(summarize(daily[key.area_id], key.start, key.end)),
                "population_layer": "SYNTHETIC_ANNUAL",
                "synthetic_release": key.end + 5 * DAY,
            }
        )
        counts[f"{key.country}_{key.unit}"] += 1
        counts["releases_after_maturity"] += sum(v.released > cutoff for v in versions)
        counts["explicit_zero"] += label.cases == 0
        if label.reason:
            counts[label.reason] += 1
    dest = out / LABEL
    dest.mkdir(parents=True, exist_ok=False)
    with (dest / "SYNTHETIC_reports.csv").open("xb") as f:
        f.write(raw)
    report = {
        "dataset": LABEL,
        "description": CREDIT,
        "target_range": ["2020-01-01", LAST.isoformat()],
        "areas": list(AREAS),
        "raw_versions": len(reports),
        "case_periods": len(case_rows),
        "climate_periods": len(climate_rows),
        **counts,
        "eligible_for_modelling": False,
        "sha256": {
            "SYNTHETIC_reports.csv": hashlib.sha256(raw).hexdigest(),
            "SYNTHETIC_cases.parquet": write_table(
                dest / "SYNTHETIC_cases.parquet", case_rows, LABEL, CREDIT
            ),
            "SYNTHETIC_climate.parquet": write_table(
                dest / "SYNTHETIC_climate.parquet", climate_rows, LABEL, CREDIT
            ),
        },
    }
    (dest / "quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Parent of new SYNTHETIC_ONLY")
    print(json.dumps(build(parser.parse_args().out), indent=2))
