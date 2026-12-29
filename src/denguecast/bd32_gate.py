"""Validate the author's private DGHS worksheet. No admission files or remote IO."""

import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import date
from pathlib import Path

SELECTION = "09acde2ffca7a5122ecd4fcb0bb39964e2cadd642d62c2439bba22774824df1c"
COLUMNS = ["ID", "District", "Date", "PDF", "Deposit", "Review", "Note"]


@dataclass(frozen=True)
class Check:
    disagreements: int
    digest: str

    @property
    def can_continue(self):
        return 0 <= self.disagreements < 2


def inspect_review(export: bytes, sample: bytes) -> Check:
    """Final Disagree means author-confirmed. Unresolved or malformed exports fail closed."""
    # CRLF in the committed sample is significant. Allow normalized line endings on checkout.
    normalized = sample.replace(b"\r\n", b"\n")
    if SELECTION not in {
        hashlib.sha256(raw).hexdigest()
        for raw in (normalized, normalized.replace(b"\n", b"\r\n"))
    }:
        raise ValueError("Unrecognised sample")
    expected = {
        row["id"]: (row["district"], row["date"])
        for row in csv.DictReader(io.StringIO(normalized.decode("utf-8")))
    }
    if len(expected) != 100 or set(expected) != {str(i) for i in range(1, 101)}:
        raise ValueError("Incomplete source manifest")
    reader = csv.reader(io.StringIO(export.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != COLUMNS:
        raise ValueError("Use the author's completed District-review.csv export")
    disagreements = 0
    for row in reader:
        if len(row) != len(COLUMNS):
            raise ValueError("Unexpected review columns")
        key, district, day = row[:3]
        if (
            expected.pop(key, None) != (district, day)
            or not 2022 <= date.fromisoformat(day).year <= 2025
        ):
            raise ValueError("Duplicate or unmatched sample key")
        if row[5] not in {"Agree", "Disagree"}:
            raise ValueError("Author review incomplete or unclear")
        disagreements += int(row[5] == "Disagree")
    if expected:
        raise ValueError("Missing review rows")
    return Check(disagreements, hashlib.sha256(export).hexdigest())


def require_review(private_csv, selection):
    if private_csv is None:
        raise PermissionError("Author check required before development")
    try:
        verdict = inspect_review(Path(private_csv).read_bytes(), Path(selection).read_bytes())
    except (OSError, ValueError, csv.Error):
        raise PermissionError("Missing, invalid or unresolved author check") from None
    if not verdict.can_continue:
        raise PermissionError("Stop at two or more confirmed disagreements")
    return verdict
