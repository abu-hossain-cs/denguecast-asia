"""Extract dates, area names and index coverage, without collecting patient or case fields."""

import html
import json
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from .structure import calendar

DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def catalogue(page: str) -> dict:
    block = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not block:
        raise ValueError("Unrecognised catalogue")
    data = json.loads(block[1])["props"]["pageProps"]["collection"]
    items = [i for section in data.values() for group in section.values() for i in group]
    if not items:
        raise ValueError("Empty index")
    pattern = re.compile(r"\bdengue\b|\bdenggi\b|\bdhf\b", re.I)
    matches = [item["id"] for item in items if pattern.search(str(item))]
    return {"distinct_ids": len({i["id"] for i in items}), "matches": matches}


def selangor(page: str) -> dict:
    reports = {}
    for year, week in re.findall(
        r'href="/images/(\d{4})/denggi/ME(\d+)[^"]*\.pdf"', page, re.I
    ):
        reports.setdefault(year, set()).add(int(week))
    if not reports:
        raise ValueError("No report links")
    return {
        y: {
            "linked_weeks": len(w),
            "first": min(w),
            "last": max(w),
            "missing_inside": sorted(set(range(min(w), max(w) + 1)) - w),
        }
        for y, w in reports.items()
    }


def idengue(page: str) -> dict:
    labels = re.findall(r"<tr[^>]*>\s*<td[^>]*>\s*([^<]+)", page, re.I)
    return {
        "first_column": [html.unescape(t).strip() for t in labels if html.unescape(t).strip()],
        "header_dates": re.findall(r"id='txt'>\s*(\d+ \w+ \d{4})", page),
        "daily_and_cumulative": all(k in page for k in ("KES HARIAN", "KES TERKUMPUL")),
    }


def archive_dates(page: str) -> list[date]:
    matches = re.findall(r'href="[^"]*/vpr/(\d{8})_dengue_all\.pdf"', page, re.I)
    return [datetime.strptime(day, "%Y%m%d").date() for day in matches]


def pair(report: str, publication: str) -> tuple[date, date]:
    return (
        datetime.strptime(report, "%d/%m/%Y").date(),
        datetime.strptime(publication, "%d-%m-%Y").date(),
    )


def releases(page: str) -> list[tuple[date, date]]:
    pairs = []
    for row in re.findall(r'<tr class="table-tr">(.*?)</tr>', page.translate(DIGITS), re.S):
        if "ডেঙ্গু" not in row:
            continue
        report = re.search(r'data-column="title">[^<]*?(\d+/\d+/\d{4})', row)
        published = re.search(r'data-column="publish_date">\s*<span>(\d+-\d+-\d{4})', row)
        if not report or not published or not re.search(r'href="[^"]+\.pdf"', row):
            raise ValueError("Unrecognised DGHS release row")
        pairs.append(pair(report[1], published[1]))
    return pairs


def detail(page: str) -> tuple[date, date]:
    page = page.translate(DIGITS)
    report = re.search(r"<h2>[^<]*ডেঙ্গু[^<]*?(\d+/\d+/\d{4})", page)
    published = re.search(r"প্রকাশের তারিখ:\s*(\d+-\d+-\d{4})", page)
    if not report or not published or not re.search(r'href="[^"]+\.pdf"', page):
        raise ValueError("Missing detail fields")
    return pair(report[1], published[1])


def release_audit(older: str, newer: str, extra: list[str]) -> dict:
    days = archive_dates(older)
    listed = releases(newer)
    pairs = listed + [detail(page) for page in extra]
    dates = {}
    for reported, published in pairs:
        if dates.setdefault(reported, published) != published:
            raise ValueError("Conflicting publication metadata")
    delays = {d: (p - d).days for d, p in dates.items()}
    return {
        "older_vpr_links": calendar(days),
        "older_legacy_links_outside_vpr": len(
            re.findall(r'href="[^"]+/Notice/2019/dengue/[^"]+\.pdf"', older, re.I)
        ),
        "recent_index_only": calendar([d for d, _ in listed]),
        "publication_dates_including_detail_pages": len(dates),
        "publication_minus_report_days": dict(sorted(Counter(delays.values()).items())),
        "nonzero_delays": {str(d): str(dates[d]) for d, k in sorted(delays.items()) if k},
        "all_modern_links_after_deduplication": calendar(sorted(set(days) | dates.keys())),
    }


def pdf_structure(path: Path) -> dict:
    """Check report headers and layout signals. No case-count extraction."""
    from pypdf import PdfReader

    reader = PdfReader(path)
    result = {"pages": len(reader.pages)}
    if path.stem == "bbs_pocketbook":
        result["table_2_3_page_16_has_text"] = bool(reader.pages[15].extract_text().strip())
        return result
    first = " ".join(reader.pages[0].extract_text().split()).translate(DIGITS)
    if path.stem.startswith("bd_"):
        result.update(
            date_labels=sorted(
                set(re.findall(r"\b\d\d[-/](?:\d\d|[A-Za-z]{3})[-/](?:20\d\d|\d\d)\b", first))
            ),
            english_admitted="admitted" in first.lower(),
            english_last_24h="last 24 hours" in first.lower(),
            eight_am="সকাল 8" in first,
            pages_with_district_text_signal=[
                i
                for i, p in enumerate(reader.pages, 1)
                if re.search("জেলা|বজলা|কক্স", p.extract_text())
            ],
        )
    else:
        result.update(
            week_headers=sorted(
                set(
                    re.findall(
                        r"Bagi Minggu Epidemiologi \d+/\d{4}|EPID WEEK \d+|EW \d+", first
                    )
                )
            ),
            ranges=re.findall(r"\d\d[./]\d\d[./]20\d\d\s*[-–]\s*\d\d[./]\d\d[./]20\d\d", first),
            terms=[
                token
                for token in (
                    "DENGUE FEVER",
                    "DENGUE HAEMORRHAGIC FEVER",
                    "DEMAM DENGGI",
                    "KES MINGGUAN",
                    "DAERAH",
                )
                if token in first.upper()
            ],
        )
    return result
