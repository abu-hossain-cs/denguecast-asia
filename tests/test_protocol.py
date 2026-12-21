"""Synthetic date and callback tests. No real outcomes or environment release required."""

from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import Mock

import pytest
import yaml

from denguecast import holdout
from denguecast.holdout import TestPeriodLocked as Locked
from denguecast.ingest import access, inventory
from denguecast.ingest.structure import daily_csv
from denguecast.origins import calendar_csv, month_end, origins

ROOT = Path(__file__).resolve().parents[1]
CONFIG = yaml.safe_load((ROOT / "config/project.yaml").read_text(encoding="utf-8"))
START = date(2027, 1, 1)
END = date(2027, 12, 31)


@pytest.mark.parametrize(
    "first,last",
    [
        (START, START),
        (END, END),
        (START - timedelta(days=6), START + timedelta(days=1)),
        (START - timedelta(days=1), END + timedelta(days=1)),
        (END + timedelta(days=1), date(2028, 2, 1)),
        (END, START),
        (None, None),
        ("2027-01-01", END),
    ],
)
def test_block_before_reading(first, last, monkeypatch):
    monkeypatch.delenv("UNLOCK_TEST", raising=False)
    loader = Mock(side_effect=AssertionError("loader must stay closed"))
    with pytest.raises(Locked):
        holdout.read_partition(first, last, loader)
    loader.assert_not_called()


def test_pretest_partition_allowed():
    assert (
        holdout.read_partition(date(2025, 1, 1), date(2026, 12, 31), lambda: "fixture")
        == "fixture"
    )


@pytest.mark.parametrize(
    "flag,approved,allowed",
    [
        (None, True, False),
        ("true", True, False),
        ("0", True, False),
        ("1", False, False),
        ("1", True, True),
    ],
)
def test_both_gates_required_for_synthetic_callback(flag, approved, allowed, monkeypatch):
    # An isolated fake environment and fabricated policy, never the real release flag.
    monkeypatch.setattr(holdout, "os", Mock(environ={"UNLOCK_TEST": flag}))
    monkeypatch.setattr(holdout, "_policy", lambda: (START, END, approved))
    loader = Mock(return_value="synthetic")
    if allowed:
        assert holdout.read_partition(START, END, loader) == "synthetic"
        loader.assert_called_once_with()
    else:
        with pytest.raises(Locked):
            holdout.read_partition(START, END, loader)
        loader.assert_not_called()


@pytest.mark.parametrize("config", ["", "locked_test: {}", "[", "locked_test: null"])
def test_broken_policy_fails_closed(tmp_path, config, monkeypatch):
    path = tmp_path / "policy.yaml"
    path.write_text(config)
    monkeypatch.setattr(holdout, "PROJECT", path)
    with pytest.raises(Locked):
        holdout.guard_period(date(2025, 1, 1), date(2025, 1, 2))


def test_legacy_date_inventory_rejects_locked_dates(tmp_path):
    path = tmp_path / "dates.csv"
    path.write_text("Date,place\n30-12-26,a\n02-01-27,b\n")
    with pytest.raises(Locked):
        daily_csv(path)
    (tmp_path / "manifest.csv").write_text(
        "resource_id,status,format,accessed_at_utc\nx,OK,csv,2026-12-31T17:30:00+00:00\n"
    )
    with pytest.raises(Locked):
        inventory.checked(tmp_path)


def test_live_probe_checks_before_network(tmp_path, monkeypatch):
    clock = Mock()
    clock.now.return_value.date.return_value = START
    network = Mock(side_effect=AssertionError("no network"))
    monkeypatch.setattr(access, "datetime", clock)
    monkeypatch.setattr(access, "urlopen", network)
    with pytest.raises(Locked):
        access.fetch(
            "idengue_daily", {"format": "html", "url": "https://example.org"}, tmp_path
        )
    network.assert_not_called()


def test_calendar_matches_plan_and_contains_no_case_fields():
    artifact = (ROOT / "docs/forecast_origins.csv").read_text(encoding="utf-8")
    assert artifact == calendar_csv()
    rows = list(origins(CONFIG))
    assert len(rows) == len(set(rows)) == 1152
    assert Counter(r[0] for r in rows) == {
        "validation": 704,
        "calibration": 192,
        "locked_test": 256,
    }
    p = CONFIG["protocol"]
    assert p["tuning_end"] < p["tuning_as_of"] < p["calibration_start"]
    assert p["calibration_end"] < p["calibration_as_of"] < START
    for split, country, unit, h, issue, first, end, fit in rows:
        assert fit < issue < first <= end
        if unit == "week":
            assert end.weekday() == 5 and country == "MY" and h in [1, 2, 4, 8]
            assert (end - first).days == 6 and end - issue == timedelta(weeks=h)
        else:
            assert country in {"MY", "BD"} and h in [1, 2] and first.day == 1
            assert end == month_end(end.year, end.month) and issue == month_end(
                end.year, end.month - h
            )
        if split == "validation":
            assert end <= p["tuning_end"]
        elif split == "calibration":
            assert (
                p["tuning_as_of"] < issue
                and p["calibration_start"] <= end <= p["calibration_end"]
            )
        else:
            assert split == "locked_test" and START <= end <= END
            assert p["calibration_as_of"] <= issue
    # A pre-test forecast origin does not make its target available.
    assert any(r[0] == "locked_test" and r[4] < START for r in rows)


def test_locked_target_coverage_and_transfer_matching():
    rows = [r for r in origins(CONFIG) if r[0] == "locked_test"]
    targets = Counter((r[1], r[2], r[3]) for r in rows)
    for h in [1, 2, 4, 8]:
        assert targets["MY", "week", h] == 52
    for h in [1, 2]:
        assert targets["MY", "month", h] == targets["BD", "month", h] == 12
    months = [r for r in origins(CONFIG) if r[2] == "month"]
    assert {r[2:] for r in months if r[1] == "MY"} == {r[2:] for r in months if r[1] == "BD"}


def test_manifest_without_capture_time_blocks_before_file_io(tmp_path):
    (tmp_path / "manifest.csv").write_text("resource_id,status,format\nx,OK,csv\n")
    with pytest.raises(Locked, match="Missing archive date"):
        inventory.checked(tmp_path)


def test_calendar_counts_and_protocol_sections_agree():
    document = (ROOT / "docs/PROTOCOL.md").read_text(encoding="utf-8")
    for prefix, n in (("RQ", 4), ("XQ", 5)):
        assert all(f"{prefix}{i} " in document for i in range(1, n + 1))
    assert f"{len(list(origins(CONFIG))):,}" in document
    pdf = (ROOT / "docs/PROTOCOL.pdf").read_bytes()
    assert pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF")
    assert CONFIG["xai"]["examples_per_country"] == {
        "true_alerts": 3,
        "false_alarms": 3,
        "misses": 3,
    }
