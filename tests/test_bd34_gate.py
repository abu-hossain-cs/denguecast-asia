"""Synthetic review records against fixed sample keys, never a live audit export."""

import csv
import io
import json
from pathlib import Path

import pytest

from denguecast import bd34_gate as gate
from denguecast.bd32 import DATES

ROOT = Path(__file__).resolve().parents[1]
BD = ROOT / "bd34"
S = (ROOT / "bd3/audit/selection.csv").read_bytes()
GRID = list(csv.DictReader((ROOT / "bd33/evidence/seasonal.csv").read_text().splitlines()))


def emit(rows):
    out = io.StringIO()
    csv.writer(out).writerows(rows)
    return out.getvalue().encode("utf-8-sig")


def fake(bad=(), personal_bad=None):
    keys = gate.sample(S)
    ai = [gate.COLUMNS] + [
        [
            str(k),
            *keys[k],
            "3",
            "7" if k in bad else "3",
            "Disagree" if k in bad else "Agree",
            gate.AI_NOTE,
        ]
        for k in keys
    ]
    flags = set(bad if personal_bad is None else personal_bad)
    author = [gate.AUTH_COLUMNS] + [
        [str(k), *keys[k], *gate.AUTH_LABELS, "Disagree" if k in flags else "Agree"]
        for k in gate.PERSONAL
    ]
    return ai, author


def test_separate_complete_reviews():
    a, b = fake()
    c = gate.validate(emit(a), emit(b), S)
    assert (c.ai.n, c.personal.n, c.affected) == (100, 20, ())
    assert c.personal.digest != c.ai.digest
    assert gate.validate(emit(a), emit([b[0]] + b[1:][::-1]), S).affected == ()


@pytest.mark.parametrize("bad", [(1,), (5,), (100,)])
def test_overlapping_disagreement_counted_once(bad):
    a, b = fake(bad)
    assert gate.validate(emit(a), emit(b), S).affected == bad


@pytest.mark.parametrize("bad", [(1, 2), (5, 9), (3, 9), (49, 86, 92)])
def test_two_stops_with_ids(bad):
    a, b = fake(bad)
    with pytest.raises(gate.Hold) as err:
        gate.validate(emit(a), emit(b), S)
    assert str(bad) in str(err.value)


def test_conflict_held_for_resolution():
    a, b = fake((), [9])
    with pytest.raises(gate.Hold, match="9"):
        gate.validate(emit(a), emit(b), S)


@pytest.mark.parametrize(
    "channel,row,col,value",
    [
        (0, 1, 0, "3"),
        (0, 5, 1, "unknown"),
        (0, 7, 2, "2021-12-31"),
        (0, 3, 3, "-1"),
        (0, 16, 4, "9"),
        (0, 13, 5, "Pending"),
        (0, 33, 6, "Author"),
        (1, 1, 0, "6"),
        (1, 4, 1, "unknown"),
        (1, 6, 2, "2021-12-31"),
        (1, 7, 3, "AI"),
        (1, 11, 4, "date only"),
        (1, 12, 5, "random"),
        (1, 16, 6, "Pending"),
    ],
)
def test_invalid_row_carries_locator(channel, row, col, value):
    a, b = fake()
    (a, b)[channel][row][col] = value
    with pytest.raises(gate.Hold, match=f"record {row}"):
        gate.validate(emit(a), emit(b), S)


@pytest.mark.parametrize(
    "fault", ["missing_ai", "missing_author", "copied", "bad_manifest", "shifted", "empty"]
)
def test_incomplete_or_unrecognised(fault):
    a, b = fake()
    if fault == "missing_ai":
        a.pop()
    if fault == "missing_author":
        b.pop(2)
    if fault == "shifted":
        del b[2][1]
    if fault == "empty":
        b = []
    with pytest.raises(gate.Hold):
        gate.validate(
            emit(a),
            emit(a if fault == "copied" else b),
            S + b"x" if fault == "bad_manifest" else S,
        )


def test_gate_before_panel_factory(tmp_path):
    a, b = fake((5, 9))
    ai, person, manifest = [tmp_path / name for name in ["ai", "person", "selection"]]
    ai.write_bytes(emit(a))
    person.write_bytes(emit(b))
    manifest.write_bytes(S)

    def fail():
        pytest.fail("Opened panel before both checks")

    for missing in [None, person]:
        with pytest.raises(gate.Hold):
            gate.development_warnings(ai, missing, manifest, DATES, fail, controls=GRID)
    a, b = fake()
    ai.write_bytes(emit(a))
    person.write_bytes(emit(b))
    with pytest.raises(PermissionError):
        gate.development_warnings(ai, person, manifest, DATES, fail, controls=GRID[:-1])
    with pytest.raises(gate.Hold):
        gate.development_warnings(ai, person, manifest, DATES[1:], fail, controls=GRID)


def test_exact_subset_and_receipts():
    assert gate.PERSONAL == (
        5,
        9,
        23,
        33,
        36,
        38,
        42,
        48,
        49,
        50,
        52,
        57,
        65,
        72,
        86,
        88,
        91,
        92,
        95,
        100,
    )
    a, b = [
        json.loads((BD / "evidence" / name).read_text())
        for name in ["ai_check.json", "author_check.json"]
    ]
    assert a["review"] == "Claude" and b["review"] == "Author"
    assert (a["rows"], b["rows"]) == (100, 20)
    assert a["private_sha256"] != b["private_sha256"]
    assert tuple(b["row_ids"]) == gate.PERSONAL


def test_no_analysis_change():
    a = (ROOT / "bd33/PROTOCOL-v3.3.md").read_text().splitlines()
    b = (BD / "PROTOCOL-v3.4.md").read_text().splitlines()
    assert [i for i, (x, y) in enumerate(zip(a, b, strict=True), 1) if x != y] == [5, 7, 19]
    assert a[18].split("The completed 100-row")[0] == b[18].split("Claude performed")[0]
    for f in ["OSF.md", "Manuscript.md", "PROTOCOL-v3.4.md", "DECISIONS.md"]:
        text = (BD / f).read_text()
        assert "Claude" in text and "20" in text and "100" in text
        assert "not a random sample" in text and "after the AI check" in text
        assert "Two or more confirmed disagreements" in text
        assert "author reports completing" not in text.lower()
    for f in ["OSF.md", "DECISIONS.md", "PROGRESS.md"]:
        t = (ROOT / "bd33" / f).read_text()
        assert "reports completing" not in t
        assert "report of a completed independent check" not in t
