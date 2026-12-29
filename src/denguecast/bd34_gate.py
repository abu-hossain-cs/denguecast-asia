"""v3.4 only changes the provenance of the source checks. Files stay separate."""

import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from denguecast.bd32_gate import COLUMNS, SELECTION

PERSONAL = (5, 9, 23, 33, 36, 38, 42, 48, 49, 50, 52, 57, 65, 72, 86, 88, 91, 92, 95, 100)
AUTH_COLUMNS = ["ID", "District", "Date", "Reviewer", "Checked", "Sampling", "Review"]
AUTH_LABELS = [
    "Author",
    "DGHS image: district, date and 24-hour total",
    "Purposive after the AI check",
]
AI_NOTE = "AI visual check by Claude 2026-12-30. Not the author review."


class Hold(PermissionError):
    """Private diagnostic with data record numbers and sample IDs only."""


def _read(data, header, label):
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != header:
        raise Hold(f"{label} header mismatch")
    return list(reader)


def sample(pinned):
    data = pinned.replace(b"\r\n", b"\n")
    if SELECTION not in {
        hashlib.sha256(x).hexdigest() for x in (data, data.replace(b"\n", b"\r\n"))
    }:
        raise Hold("Unrecognised source manifest")
    manifest = csv.DictReader(io.StringIO(data.decode()))
    rows = {int(s["id"]): (s["district"], s["date"]) for s in manifest}
    if sorted(rows) != list(range(1, 101)) or not all(
        2022 <= date.fromisoformat(t).year <= 2025 for _, t in rows.values()
    ):
        raise Hold("Unrecognised district-day list")
    return rows


@dataclass(frozen=True)
class Record:
    kind: str
    n: int
    disagreements: tuple[int, ...]
    digest: str


@dataclass(frozen=True)
class Clearance:
    ai: Record
    personal: Record

    @property
    def affected(self):
        # Count distinct affected sample rows, never the number of overlapping reviews.
        return tuple(sorted(set(self.ai.disagreements) | set(self.personal.disagreements)))


def _validate(data, expected, ai):
    kind = "Claude" if ai else "Author"
    cols = COLUMNS if ai else AUTH_COLUMNS
    try:
        rows = _read(data, cols, kind)
    except (UnicodeError, csv.Error) as exc:
        raise Hold(f"Unreadable {kind} CSV") from exc
    seen, problems, diffs = {}, [], []
    for i, fields in enumerate(rows, 1):
        loc = f"{kind} data record {i}"
        if len(fields) != len(cols) or fields[0] not in {str(j) for j in expected}:
            problems.append(f"{loc} unexpected ID or field count")
            continue
        k = int(fields[0])
        loc += f" (ID {k})"
        if k in seen:
            problems.append(f"{loc} duplicates record {seen[k]}")
        seen[k] = i
        if tuple(fields[1:3]) != expected[k]:
            problems.append(f"{loc} district or date mismatch")
        if ai:
            if fields[6] != AI_NOTE:
                problems.append(f"{loc} missing Claude provenance")
            decision = fields[5]
            values = fields[3:5]
            if not all(v.isascii() and v.isdecimal() and len(v) <= 10 for v in values):
                problems.append(f"{loc} invalid source comparison")
            elif (int(values[0]) == int(values[1])) != (decision == "Agree"):
                problems.append(f"{loc} unresolved source comparison")
        else:
            if fields[3:6] != AUTH_LABELS:
                problems.append(f"{loc} wrong reviewer, scope or sampling")
            decision = fields[6]
        if decision not in ("Agree", "Disagree"):
            problems.append(f"{loc} unresolved decision")
        if decision == "Disagree":
            diffs.append(k)
    missing = sorted(set(expected) - set(seen))
    if missing:
        problems.append(f"{kind} missing IDs {missing}")
    if problems:
        raise Hold(" | ".join(problems))
    return Record(kind, len(rows), tuple(sorted(diffs)), hashlib.sha256(data).hexdigest())


def validate(ai, personal, manifest):
    """Validate two separate records, never infer author decisions from the AI export."""
    expected = sample(manifest)
    clearance = Clearance(
        _validate(ai, expected, True),
        _validate(personal, {k: expected[k] for k in PERSONAL}, False),
    )
    if len(clearance.affected) >= 2:
        raise Hold(f"At least two disagreements, stop at IDs {clearance.affected}")
    if not set(clearance.ai.disagreements).intersection(PERSONAL) == set(
        clearance.personal.disagreements
    ):
        raise Hold(f"Conflicting checks, adjudication needed for IDs {clearance.affected}")
    return clearance


def require_reviews(ai, personal, manifest):
    if any(p is None for p in (ai, personal, manifest)):
        raise Hold("Separate AI and author records plus the fixed selection are required")
    try:
        return validate(*[Path(p).read_bytes() for p in (ai, personal, manifest)])
    except OSError as exc:
        raise Hold("Source review file unavailable") from exc


def development_warnings(ai, personal, manifest, dates, panel_factory, *, controls):
    """Same seasonal checks, same RQ2 and RQ3 fits. Require both review records first."""
    from denguecast.bd32 import DATES
    from denguecast.bd33 import _fit_2025
    from denguecast.bd33_synthetic import verify_grid

    verify_grid(controls)
    require_reviews(ai, personal, manifest)
    if tuple(dates) != DATES:
        raise Hold("Only the frozen 2025 issue grid is eligible")
    return _fit_2025(DATES, **panel_factory())
