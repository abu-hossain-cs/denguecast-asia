"""Use v3.2's original source gate. Report row locators only, no reviewer notes or values."""

import argparse
import csv
import io
from pathlib import Path

from denguecast.bd32_gate import COLUMNS, require_review

SELECTION = Path(__file__).resolve().parents[1] / "bd3/audit/selection.csv"


def locators(source):
    """Explain rejected rows. Never grant access on this diagnostic's authority."""
    with SELECTION.open(encoding="utf-8", newline="") as f:
        expected = {r["id"]: (r["district"], r["date"]) for r in csv.DictReader(f)}
    reader = csv.reader(io.StringIO(source.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != COLUMNS:
        return ["Header does not match the review export"]
    seen = {}
    messages = []
    disagreements = []
    try:
        for index, row in enumerate(reader, 1):
            if len(row) != len(COLUMNS):
                messages.append(f"Data record {index} has an invalid field count")
                continue
            key = row[0]
            if key not in expected:
                messages.append(f"Data record {index} has an unknown ID")
                continue
            if key in seen:
                messages.append(
                    f"ID {key} is duplicated in data records {seen[key]} and {index}"
                )
            seen[key] = index
            if tuple(row[1:3]) != expected[key]:
                messages.append(f"ID {key} has a district or date mismatch")
            if row[5] == "Disagree":
                disagreements.append(key)
            elif row[5] != "Agree":
                messages.append(f"ID {key} needs a valid final decision")
    except csv.Error:
        messages.append(f"CSV parsing failed near line {reader.line_num}")
    missing = sorted(set(expected) - set(seen), key=int)
    if missing:
        messages.append("Missing IDs " + ", ".join(missing))
    if disagreements:
        messages.append("Disagree IDs " + ", ".join(disagreements))
    return messages


def report(export):
    try:
        check = require_review(export, SELECTION)
    except PermissionError as exc:
        lines = ["HOLD · " + str(exc)]
        passed = False
    else:
        lines = [f"REVIEW PASS · 100 matched decisions · {check.disagreements} disagreements"]
        passed = True
    if export is not None:
        try:
            lines.extend(locators(Path(export).read_bytes()))
        except (OSError, UnicodeError, csv.Error):
            lines.append("Could not read the export reliably")
            passed = False
    return passed, lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, nargs="?")
    ok, lines = report(parser.parse_args().export)
    print("\n".join(lines))
    raise SystemExit(0 if ok else 2)
