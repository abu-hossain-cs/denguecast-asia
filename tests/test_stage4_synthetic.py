"""Only fictional records and metadata are permitted here."""

import hashlib
import json
from dataclasses import replace
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import pyarrow.parquet as pq
import pytest

from denguecast.eligibility import FittingBlocked, require_fitting_clearance
from denguecast.holdout import TestPeriodLocked as Locked
from denguecast.origins import DAY
from denguecast.process import synthetic as s

ROOT = Path(__file__).resolve().parents[1]


def test_offline_rehearsal(tmp_path, monkeypatch):
    monkeypatch.setattr("socket.create_connection", Mock(side_effect=AssertionError))
    result = s.build(tmp_path)
    folder = tmp_path / s.LABEL
    recorded = json.loads((ROOT / "docs/evidence/stage4_synthetic.json").read_text())
    assert result == json.loads((folder / "quality.json").read_text())
    assert {k: v for k, v in result.items() if k != "sha256"} == {
        k: v for k, v in recorded.items() if k != "sha256"
    }
    assert (
        result["sha256"]["SYNTHETIC_reports.csv"] == recorded["sha256"]["SYNTHETIC_reports.csv"]
    )
    assert result["eligible_for_modelling"] is False
    for name, digest in result["sha256"].items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest
    cases, weather = (
        pq.read_table(folder / f"SYNTHETIC_{n}.parquet") for n in ("cases", "climate")
    )
    for table in (cases, weather):
        assert table.schema.metadata[b"dataset"] == b"SYNTHETIC_ONLY"
        assert table.schema.metadata[b"eligible_for_modelling"] == b"false"
        assert set(table["dataset"].to_pylist()) == {"SYNTHETIC_ONLY"}
        assert max(table["end"].to_pylist()) == date(2025, 12, 31)
        assert table.num_rows == 914
    fields = list(s.Key.__annotations__)
    assert cases.select(fields).to_pylist() == weather.select(fields).to_pylist()
    assert cases["cases"].null_count == 8
    assert cases["cases"].to_pylist().count(0) == 4
    assert cases["vintage_date"].null_count == 4
    assert all(
        r["vintage_date"] is None or r["vintage_date"] <= r["maturity_date"]
        for r in cases.to_pylist()
    )
    with pytest.raises(FileExistsError):
        s.build(tmp_path)


def test_week_53_and_month_boundaries():
    weekly = [k for k in s.schedule() if k.unit == "week" and k.area_id == "SYN-MY-A"]
    assert len(weekly) == 313
    assert all(k.start.weekday() == 6 and k.end.weekday() == 5 for k in weekly)
    assert sum(k.end.year == 2022 for k in weekly) == 53
    assert weekly[0].start == date(2019, 12, 29)
    assert weekly[0].end == date(2020, 1, 4)
    assert all(k.unit == "month" for k in s.schedule() if k.country == "BD")
    assert any(k.start == date(2024, 2, 1) and k.end == date(2024, 2, 29) for k in s.schedule())


@pytest.mark.parametrize(
    "change",
    [
        {"cases": -1},
        {"cases": True},
        {"cases": 1.0},
        {"cases": None},
        {"reason": "suppressed"},
        {"dataset": "REAL_ERA5_GRID_QC_ONLY"},
        {"released": date(2019, 1, 1)},
    ],
)
def test_reject_invalid_rows(change):
    rows = list(s.fixture())
    rows[0] = replace(rows[0], **change)
    with pytest.raises(ValueError):
        s.validate(rows)


def test_no_invented_dates_regions_or_duplicate_revisions():
    rows = list(s.fixture())
    for bad in (rows[1:], [rows[0], *rows]):
        with pytest.raises(ValueError):
            s.validate(bad)
    for change in (
        {"area_id": "real"},
        {"country": "BD"},
        {"end": date(2026, 1, 3)},
        {"unit": "day"},
    ):
        row = replace(rows[0], key=replace(rows[0].key, **change))
        with pytest.raises(ValueError):
            s.validate([row, *rows[1:]])


def test_delay_and_90_day_freeze_are_distinct():
    versions = [
        v for v in s.fixture() if v.key.area_id == "SYN-BD-A" and v.key.end == date(2024, 2, 29)
    ]
    assert len(versions) == 3
    end = versions[0].key.end
    assert s.snapshot(versions, end + 6 * DAY, delay_days=7).reason == "delay_not_met"
    assert s.snapshot(versions, end + 6 * DAY, delay_days=0).reason == "no_vintage_by_cutoff"
    assert s.snapshot(versions, end + 7 * DAY, delay_days=7) == versions[0]
    assert s.snapshot(versions[::-1], end + 90 * DAY, delay_days=0) == versions[1]
    assert versions[2].cases != versions[1].cases
    with pytest.raises(ValueError):
        s.snapshot(versions, end, delay_days=-1)
    with pytest.raises(ValueError):
        s.snapshot([*versions, next(s.fixture())], end, delay_days=0)


@pytest.mark.parametrize("year", [2026, 2027, 2028])
def test_lock_precedes_generator_even_if_environment_flag_set(monkeypatch, tmp_path, year):
    monkeypatch.setenv("UNLOCK_TEST", "1")
    monkeypatch.setattr(s, "LAST", date(year, 1, 1))
    generator = Mock(side_effect=AssertionError)
    monkeypatch.setattr(s, "fixture", generator)
    with pytest.raises(Locked):
        s.build(tmp_path)
    generator.assert_not_called()
    assert not list(tmp_path.iterdir())
    with pytest.raises(FittingBlocked):
        require_fitting_clearance()
