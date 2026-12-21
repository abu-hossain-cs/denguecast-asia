"""Examine only geography, time keys, labels and provenance. Never use counts as evidence."""

import csv
import re
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

from ..holdout import guard_period

MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def calendar(days: list[date]) -> dict:
    """Report gaps *within* observed ends and separate partial from complete calendar years."""
    found = set(days)
    first, last = min(found), max(found)
    span = (last - first).days + 1
    gaps = [d.isoformat() for i in range(span) if (d := first + timedelta(days=i)) not in found]
    by_year = Counter(d.year for d in found)
    complete = [
        y for y, n in sorted(by_year.items()) if n == (date(y + 1, 1, 1) - date(y, 1, 1)).days
    ]
    return dict(
        first=str(first),
        last=str(last),
        distinct=len(found),
        duplicates=len(days) - len(found),
        unlisted_count=len(gaps),
        unlisted_first_30=gaps[:30],
        dates_per_year=dict(sorted(by_year.items())),
        complete_calendar_years=complete,
    )


def daily_csv(path: Path) -> dict:
    with path.open(encoding="utf-8-sig") as file:
        header = next(csv.reader([next(file)]))
        if header[0] != "Date":
            raise ValueError("Date must be first")
        dates = [
            datetime.strptime(line.partition(",")[0].strip(), "%d-%m-%y").date()
            for line in file
            if line.partition(",")[0].strip()
        ]
    if dates:
        guard_period(min(dates), max(dates))
    return {"columns": header, **calendar(dates)}


def dosm(path: Path) -> dict:
    areas = defaultdict(list)
    with path.open(encoding="utf-8-sig") as file:
        reader = csv.reader(file)
        header = next(reader)
        if header[:5] != ["state", "date", "sex", "age", "ethnicity"]:
            raise ValueError("Unexpected population keys")
        for row in reader:
            if row[2:5] == ["both", "overall", "overall"]:
                areas[row[0]].append(int(row[1][:4]))
    return {
        "columns": header,
        "years_by_state": {
            k: {
                "first": min(v),
                "last": max(v),
                "distinct": len(set(v)),
                "duplicates": len(v) - len(set(v)),
            }
            for k, v in areas.items()
        },
    }


def workbook_keys(path: Path, country: str) -> dict:
    """Project the two pinned XLSX layouts onto their keys, expanding only explicit merges."""
    if country not in {"MY", "BD"}:
        raise ValueError("Unknown workbook schema")
    with zipfile.ZipFile(path) as z:
        if sum(f.file_size for f in z.infolist()) > 20_000_000:
            raise ValueError("Unexpected workbook size")
        strings = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    ranges = [cell.get("ref") for cell in sheet.findall(".//{*}mergeCell")]
    values = {}
    for row in sheet.findall(".//{*}row"):
        n = int(row.get("r"))
        for cell in row:
            col = re.fullmatch(r"([A-Z]+)\d+", cell.get("r"))[1]
            if country == "MY" and n != 3 and col != "A":
                continue
            if country == "BD" and n != 1 and col not in {"A", "B", "C"}:
                continue
            val = cell.findtext("{*}v")
            if val is not None:
                values[col, n] = strings[int(val)] if cell.get("t") == "s" else val
    if country == "MY":
        if values.get(("A", 4)) != "NEGERI":
            raise ValueError("Unexpected MY sheet")
        years = [
            int(v) for (_, n), v in values.items() if n == 3 and re.fullmatch(r"(19|20)\d\d", v)
        ]
        guard_period(date(min(years), 1, 1), date(max(years), 12, 31))
        return {
            "years": years,
            "area_labels": [values["A", i] for i in range(5, 20)],
            "internal_title": values.get(("A", 1), "").strip(),
        }
    if [values.get((col, 1)) for col in "ABC"] != ["Division", "Year", "Month"]:
        raise ValueError("Unexpected BD sheet")
    for rng in ranges:
        match = re.fullmatch(r"([AB])(\d+):\1(\d+)", rng)
        if match:
            col, start, end = match.groups()
            for n in range(int(start) + 1, int(end) + 1):
                values[col, n] = values[col, int(start)]
    rows = sorted(n for col, n in values if col == "C" and n > 1)
    keys = [
        (values["A", n].strip(), int(values["B", n]), MONTHS.index(values["C", n].strip()) + 1)
        for n in rows
    ]
    areas = sorted({k[0] for k in keys})
    years = sorted({k[1] for k in keys})
    guard_period(date(min(years), 1, 1), date(max(years), 12, 31))
    missing = {
        (a, y, m)
        for a in areas
        for y in range(min(years), max(years) + 1)
        for m in range(1, 13)
    } - set(keys)
    return {
        "headers": [v for (_, n), v in values.items() if n == 1],
        "merges": len(ranges),
        "area_labels": areas,
        "years": years,
        "keyed_rows": len(keys),
        "distinct": len(set(keys)),
        "duplicates": len(keys) - len(set(keys)),
        "missing": len(missing),
        "last_period": max(f"{y}-{m:02}" for _, y, m in keys),
    }


def spatial(path: Path, register: Path) -> dict:
    """Joint resolution inventory. Suppress the count field before decoding selected records."""
    with register.open(encoding="utf-8-sig") as data:
        refs = {r["UUID"]: r for r in csv.DictReader(data)}
    expected = {"MYS": "Malaysia", "BGD": "Bangladesh"}
    dhf_ids = {
        uid
        for uid, row in refs.items()
        if row.get("case_definition_original", "").strip().upper() == "DHF"
    }
    groups = defaultdict(list)
    with zipfile.ZipFile(path) as archive:
        info = archive.getinfo("Spatial_extract_V1_4.csv")
        if info.file_size > 650_000_000:
            raise ValueError("Unexpected spatial extract size")
        with archive.open(info) as file:
            header = next(csv.reader([next(file).decode()]))
            if header[11:] != [
                "dengue_total",
                "case_definition_standardised",
                "S_res",
                "T_res",
                "UUID",
            ]:
                raise ValueError("Unexpected OpenDengue layout")
            for line in file:
                if b'"MYS"' not in line and b'"BGD"' not in line:
                    continue
                # Last four fields are quoted labels/codes in the registered v1.4 schema.
                prefix, _, definition, space, time, uid = line.rsplit(b",", 5)
                before = prefix.rsplit(b",", 1)[0]
                labels = next(csv.reader([before.decode()]))
                case, level, period, source = next(
                    csv.reader([b",".join([definition, space, time, uid]).decode()])
                )
                if labels[4] in {"MYS", "BGD"}:
                    groups[labels[4], level, period, case].append(
                        (labels[1], labels[8], labels[9], source)
                    )
    if groups:
        ends = [date.fromisoformat(r[2]) for group in groups.values() for r in group]
        guard_period(min(ends), max(ends))
    return {
        " / ".join(k): {
            "rows": len(v),
            "adm1_labels": len({r[0] for r in v if r[0] != "NA"}),
            "first_start": min(r[1] for r in v),
            "last_end": max(r[2] for r in v),
            "by_start_year": dict(sorted(Counter(r[1][:4] for r in v).items())),
            "source_ids": sorted({r[3] for r in v}),
            "source_categories": sorted({refs[r[3]]["source_cat"] for r in v if r[3] in refs}),
            "conflicting_register_countries": {
                uid: refs[uid]["country"]
                for uid in sorted({r[3] for r in v} & refs.keys())
                if refs[uid]["country"] not in {"ALL", expected[k[0]]}
            },
            "rows_linking_to_dhf_label": sum(r[3] in dhf_ids for r in v),
            "unmatched_source_ids": sorted({r[3] for r in v if r[3] not in refs}),
        }
        for k, v in sorted(groups.items())
    }
