"""Calendar and access-policy checks. Fixtures contain synthetic metadata only."""

from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import Mock

import pytest
import yaml

from denguecast import holdout
from denguecast.holdout import TestPeriodLocked as Locked
from denguecast.ingest import access, inventory, probe
from denguecast.ingest.structure import daily_csv
from denguecast.origins import calendar_csv, month_end, origins

ROOT = Path(__file__).resolve().parents[1]
CONFIG = yaml.safe_load((ROOT / "config/project.yaml").read_text(encoding="utf-8"))
START = date(2026, 1, 1)
END = date(2026, 12, 31)
DAY = timedelta(days=1)
ROWS = list(origins(CONFIG))


@pytest.mark.parametrize(
    "first,last",
    [
        (START, START),
        (END, END),
        (START - 4 * DAY, START + 2 * DAY),
        (START - DAY, END + DAY),
        (END + DAY, date(2027, 12, 31)),
        (END, date(2027, 1, 2)),
        (date(2028, 1, 1), date(2028, 1, 1)),
        (END, START),
        (None, None),
        ("2026-01-01", END),
    ],
)
def test_block_before_reading(first, last, monkeypatch):
    monkeypatch.setattr(holdout, "os", Mock(environ={}))
    loader = Mock(side_effect=AssertionError("must not invoke loader"))
    with pytest.raises(Locked):
        holdout.read_partition(first, last, loader)
    loader.assert_not_called()


def test_pretest_partition_allowed():
    assert holdout.read_partition(date(2025, 1, 1), START - DAY, lambda: "fixture") == "fixture"


@pytest.mark.parametrize(
    "flag,approval,record,stage,cleared,allowed",
    [
        (None, True, True, 11, True, False),
        ("true", True, True, 11, True, False),
        ("0", True, True, 11, True, False),
        ("1", False, True, 11, True, False),
        ("1", True, False, 11, True, False),
        ("1", True, True, 4, True, False),
        ("1", True, True, 11, False, False),
        ("1", True, True, 11, True, True),
    ],
)
def test_release_requires_all_controls(
    flag, approval, record, stage, cleared, allowed, monkeypatch
):
    # Simulate policy inputs, never set a release flag in the process environment.
    config = deepcopy(CONFIG)
    config["protocol"].update(stage=stage, approval="approved" if approval else "pending")
    config["locked_test"].update(
        protocol_approved=approval, release_record="synthetic-approval" if record else None
    )
    monkeypatch.setattr(holdout, "os", Mock(environ={"UNLOCK_TEST": flag}))
    monkeypatch.setattr(holdout, "_policy", lambda: config)
    check = Mock(side_effect=None if cleared else holdout.FittingBlocked("closed"))
    monkeypatch.setattr(holdout, "require_fitting_clearance", check)
    loader = Mock(return_value="synthetic")
    if allowed:
        assert holdout.read_partition(START, END, loader) == "synthetic"
        loader.assert_called_once_with()
        check.assert_called_once_with()
    else:
        with pytest.raises(Locked):
            holdout.read_partition(START, END, loader)
        loader.assert_not_called()
    # A retrospective release cannot expose mixed files or the prospective series.
    for bounds in [(START - DAY, START), (END, END + DAY), (END + DAY, date(2027, 12, 31))]:
        with pytest.raises(Locked):
            holdout.guard_period(*bounds)


@pytest.mark.parametrize("config", ["", "locked_test: {}", "[", "locked_test: null"])
def test_broken_policy_fails_closed(tmp_path, config, monkeypatch):
    path = tmp_path / "policy.yaml"
    path.write_text(config)
    monkeypatch.setattr(holdout, "PROJECT", path)
    with pytest.raises(Locked):
        holdout.guard_period(START - DAY, START - DAY)


@pytest.mark.parametrize(
    "section,key,value",
    [
        ("protocol", "version", "protocol-v1"),
        ("locked_test", "start_date", END + DAY),
        ("locked_test", "allowed_evaluations", 2),
        ("prospective", "backfill", True),
        ("prospective", "require_preissue_archive", False),
    ],
)
def test_drift_rejected_before_access(tmp_path, section, key, value, monkeypatch):
    config = deepcopy(CONFIG)
    config[section][key] = value
    p = tmp_path / "project.yaml"
    p.write_text(yaml.safe_dump(config))
    monkeypatch.setattr(holdout, "PROJECT", p)
    with pytest.raises(Locked):
        holdout.guard_period(START, END)


def test_legacy_dates_reject_2026_before_archive_open(tmp_path):
    path = tmp_path / "dates.csv"
    path.write_text("Date,place\n30-12-25,a\n02-01-26,b\n")
    with pytest.raises(Locked):
        daily_csv(path)
    (tmp_path / "manifest.csv").write_text(
        "resource_id,status,format,accessed_at_utc\nmissing,OK,csv,2025-12-31T17:30:00+00:00\n"
    )
    with pytest.raises(Locked):
        inventory.checked(tmp_path)


def test_manifest_without_capture_time_blocks_before_file_io(tmp_path):
    (tmp_path / "manifest.csv").write_text("resource_id,status,format\nx,OK,csv\n")
    with pytest.raises(Locked, match="Missing archive date"):
        inventory.checked(tmp_path)


def test_live_pinned_and_unbounded_resources_block_before_network(tmp_path, monkeypatch):
    network = Mock(side_effect=AssertionError("no network"))
    monkeypatch.setattr(access, "urlopen", network)
    for name, spec in [
        ("idengue_daily", {"format": "html"}),
        ("unknown", {"format": "csv", "expected_sha256": "0" * 64}),
        (
            "mixed",
            {
                "format": "xlsx",
                "expected_sha256": "0" * 64,
                "observation_start": "2025-12-31",
                "observation_end": "2026-01-01",
            },
        ),
    ]:
        with pytest.raises(Locked):
            access.fetch(name, dict(spec, url="https://example.org"), tmp_path)
    with pytest.raises(Locked):
        probe.run(tmp_path / "forbidden")
    assert not (tmp_path / "forbidden").exists()
    network.assert_not_called()


def test_calendar_matches_plan_and_has_only_design_fields():
    artifact = (ROOT / "docs/forecast_origins.csv").read_text(encoding="utf-8")
    assert artifact == calendar_csv()
    assert len(ROWS) == len(set(ROWS)) == 1280
    assert Counter(r.split for r in ROWS) == {
        "validation": 512,
        "recalibration": 256,
        "locked_test": 256,
        "prospective": 256,
    }
    assert len({(r.country, r.unit, r.horizon, r.target_end) for r in ROWS}) == len(ROWS)
    p = CONFIG["protocol"]
    assert p["approval"] == "approved" and CONFIG["locked_test"]["protocol_approved"] is True
    assert p["approved_on"] == date(2026, 12, 28) and p["stage"] == 4
    assert p["approved_revision"] == p["version"] == "protocol-v2.1"
    assert p["parent_revision"] == "6b22315ba9a4fdd79d1dd6ddc2627ec884fe91a7"
    assert CONFIG["locked_test"]["release_record"] is None
    assert CONFIG["prospective"]["release_record"] is None
    assert CONFIG["data_gate"]["modelling_authorised"] is False
    assert CONFIG["prospective"]["status"] == "closed"
    assert p["tuning_as_of"] == date(2025, 3, 31)
    assert p["calibration_as_of"] == date(2026, 3, 31)
    for r in ROWS:
        end, issue = r.target_end, r.issue_date
        assert r.fit_target_end_cap == date(min(end.year - 1, 2024), 7, 31)
        assert r.fit_label_as_of == date(min(end.year - 1, 2024), 10, 31)
        assert (
            r.fit_target_end_cap + 90 * DAY <= r.fit_label_as_of < issue < r.target_start <= end
        )
        assert r.target_label_as_of == end + 90 * DAY
        if r.unit == "week":
            assert end.weekday() == 5 and r.country == "MY" and r.horizon in [1, 2, 4, 8]
            assert end - r.target_start == 6 * DAY and end - issue == 7 * r.horizon * DAY
        else:
            assert r.country in {"MY", "BD"} and r.horizon in [1, 2] and r.target_start.day == 1
            assert end == month_end(end.year, end.month)
            assert issue == month_end(end.year, end.month - r.horizon)
        if end.year <= 2025:
            assert (
                r.selection_as_of
                is r.calibration_label_as_of
                is r.calibration_target_end_cap
                is None
            )
        else:
            assert r.selection_as_of == p["tuning_as_of"] < issue
            assert r.calibration_label_as_of == min(issue - DAY, p["calibration_as_of"])
            assert r.calibration_target_end_cap.year == 2025
            assert r.calibration_target_end_cap + 90 * DAY <= r.calibration_label_as_of < issue
            next_end = (
                r.calibration_target_end_cap + 7 * DAY
                if r.unit == "week"
                else month_end(2025, r.calibration_target_end_cap.month + 1)
            )
            assert next_end.year > 2025 or next_end + 90 * DAY > r.calibration_label_as_of


@pytest.mark.parametrize(
    "year,role",
    [
        (2023, "validation"),
        (2024, "validation"),
        (2025, "recalibration"),
        (2026, "locked_test"),
        (2027, "prospective"),
    ],
)
def test_complete_target_calendars_and_matched_transfer(year, role):
    rows = [r for r in ROWS if r.target_end.year == year]
    assert {r.split for r in rows} == {role}
    weeks = {
        date(year, 1, 1) + i * DAY
        for i in range(366)
        if (date(year, 1, 1) + i * DAY).weekday() == 5
        and (date(year, 1, 1) + i * DAY).year == year
    }
    assert len(weeks) == 52
    for h in (1, 2, 4, 8):
        assert {r.target_end for r in rows if r.unit == "week" and r.horizon == h} == weeks
    for country in ("MY", "BD"):
        for h in (1, 2):
            assert {
                r.target_end
                for r in rows
                if r.unit == "month" and r.country == country and r.horizon == h
            } == {month_end(year, m) for m in range(1, 13)}
    months = [r for r in rows if r.unit == "month"]
    assert {r[2:] for r in months if r.country == "MY"} == {
        r[2:] for r in months if r.country == "BD"
    }


def test_preyear_issues_and_no_future_labels():
    early = min((r for r in ROWS if r.split == "locked_test"), key=lambda r: r.issue_date)
    assert (early.issue_date, early.target_end, early.calibration_target_end_cap) == (
        date(2025, 11, 8),
        date(2026, 1, 3),
        date(2025, 8, 9),
    )
    with pytest.raises(Locked):
        holdout.guard_period(early.target_start, early.target_end)
    assert any(
        r.split == "recalibration" and r.issue_date.year == 2024 and r.selection_as_of is None
        for r in ROWS
    )
    assert any(r.split == "prospective" and r.issue_date.year == 2026 for r in ROWS)
    assert all(
        r.calibration_target_end_cap == date(2025, 12, 31)
        for r in ROWS
        if r.split == "prospective" and r.unit == "month"
    )


def test_calendar_rejects_leaky_plan():
    for path, value in [
        ("tuning_as_of", date(2024, 12, 31)),
        ("calibration_end", date(2026, 1, 1)),
    ]:
        bad = deepcopy(CONFIG)
        bad["protocol"][path] = value
        with pytest.raises(ValueError):
            list(origins(bad))
    bad = deepcopy(CONFIG)
    bad["protocol"]["training_windows"][2025]["target_cap"] = date(2024, 10, 31)
    with pytest.raises(ValueError):
        list(origins(bad))


def test_calendar_counts_and_protocol_sections_agree():
    document = (ROOT / "docs/PROTOCOL.md").read_text(encoding="utf-8")
    for prefix, n in (("RQ", 4), ("XQ", 5)):
        assert all(f"{prefix}{i} " in document for i in range(1, n + 1))
    assert f"{len(ROWS):,}" in document
    assert (
        "Protocol v2" in document and "retrospective" in document and "prospective" in document
    )
    pdf = (ROOT / "docs/PROTOCOL.pdf").read_bytes()
    assert pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF")
    assert CONFIG["xai"]["examples_per_country"] == {
        "true_alerts": 3,
        "false_alarms": 3,
        "misses": 3,
    }


def test_approved_copy_and_registration_files_match_guide():
    import hashlib

    guide = (ROOT / "docs/OSF_REGISTRATION.md").read_text(encoding="utf-8")
    for filename in ("PROTOCOL.pdf", "forecast_origins.csv"):
        payload = (ROOT / "docs" / filename).read_bytes()
        assert hashlib.sha256(payload).hexdigest() in guide
    assert CONFIG["paper_title"] in guide
    assert "fitted and tested models only on synthetic data" in guide
    assert "no 2026 or later case counts" in guide
    assert "No model has been fitted or evaluated." not in guide
    for path in ("docs/DECISIONS.md", "docs/PROGRESS.md"):
        record = (ROOT / path).read_text(encoding="utf-8")
        assert CONFIG["protocol"]["approved_revision"] in record
    for path in (
        "docs/PROTOCOL.md",
        "paper/sections/limitations.md",
        "docs/OSF_REGISTRATION.md",
    ):
        text = (ROOT / path).read_text(encoding="utf-8")
        assert "31 July 2024" in text
        assert "2026" in text and "2027" in text
