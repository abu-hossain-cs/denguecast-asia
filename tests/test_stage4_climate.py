"""Offline weather checks. Network replies are mocked. Published grid summaries are QC only."""

import csv
import hashlib
import json
from calendar import isleap
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest.mock import MagicMock, Mock
from urllib.parse import parse_qs, urlsplit

import pyarrow.parquet as pq
import pytest

from denguecast.ingest import era5 as e
from denguecast.origins import DAY
from denguecast.process import climate as c

PILOT_DIR = Path(__file__).resolve().parents[1] / "data/climate_pilot"


def hourly(year):
    first = datetime(year - 1, 12, 31)
    length = 24 * (366 + isleap(year))
    return {
        "time": [
            (first + timedelta(hours=i)).isoformat(timespec="minutes") for i in range(length)
        ],
        "temperature_2m": [25.0] * length,
        "dew_point_2m": [20.0] * length,
        "precipitation": [0.0] * length,
    }


@pytest.mark.parametrize("country,offset,year", [("MY", 8, 2020), ("BD", 6, 2025)])
def test_local_day_and_accumulation_bounds(country, offset, year):
    h = hourly(year)
    j = 24 - offset
    h["temperature_2m"][j - 1 : j + 1] = [38, 23]
    h["temperature_2m"][j + 23 : j + 25] = [27, 35]
    for hour, value in [(0, 22), (1, 2), (24, 3), (25, 7)]:
        h["precipitation"][j + hour] = value
    h["precipitation"][j + 24 * (365 + isleap(year))] = 4
    days = dict(c.hourly_days(h, year, country))
    assert len(days) == 365 + isleap(year)
    first = days[date(year, 1, 1)]
    assert (first.tmin_c, first.tmax_c, first.tmean_c) == (23, 27, 25)
    assert first.precipitation_mm == 5
    assert days[date(year, 1, 2)].precipitation_mm == 7
    assert days[date(year, 12, 31)].precipitation_mm == 4
    assert sum(obs.precipitation_mm for obs in days.values()) == 16


@pytest.mark.parametrize(
    "field,bad",
    [
        ("time", "2022-12-31T01:00"),
        ("temperature_2m", None),
        ("temperature_2m", float("nan")),
        ("precipitation", -0.1),
        ("dew_point_2m", 25.2),
        ("dew_point_2m", False),
    ],
)
def test_no_interpolation_or_implicit_unit_conversion(field, bad):
    h = hourly(2023)
    h[field][0] = bad
    with pytest.raises(ValueError):
        next(c.hourly_days(h, 2023, "MY"))


def test_humidity_and_incomplete_series():
    assert c.humidity(25, 20) == pytest.approx(73.81, abs=0.03)
    assert c.humidity(15.5, 15.6) == c.humidity(20, 20) == 100
    with pytest.raises(ValueError):
        c.humidity(15.5, 15.7)
    h = hourly(2020)
    h["time"].pop()
    with pytest.raises(ValueError):
        next(c.hourly_days(h, 2020, "BD"))


def test_population_coverage_release_and_periods():
    day = date(2023, 12, 31)
    cells = {"a": c.Weather(20, 19, 21, 2, 80), "b": c.Weather(24, 23, 25, 6, 60)}
    obs = c.weighted_daily(day, cells, {"a": 1, "b": 3}, day)
    assert obs == c.Weather(23, 22, 24, 5, 65)
    for weights in ({"a": 1}, {"a": 0, "b": 0}, {"a": -1, "b": 4}, {"a": True, "b": 3}):
        with pytest.raises(ValueError):
            c.weighted_daily(day, cells, weights, day)
    with pytest.raises(ValueError):
        c.weighted_daily(day, cells, {"a": 1, "b": 1}, day + DAY)
    assert list(c.periods(day - DAY, day + 7 * DAY, "week")) == [(day, day + 6 * DAY)]
    assert list(c.periods(day, date(2024, 3, 12), "month")) == [
        (date(2024, 1, 1), date(2024, 1, 31)),
        (date(2024, 2, 1), date(2024, 2, 29)),
    ]
    days = {day + i * DAY: obs for i in range(7)}
    assert c.summarize(days, day, day + 6 * DAY) == c.Weather(23, 22, 24, 35, 65)
    del days[day + DAY]
    with pytest.raises(ValueError):
        c.summarize(days, day, day + 6 * DAY)


def reply():
    return [
        {
            "latitude": lat,
            "longitude": lon,
            "utc_offset_seconds": 0,
            "hourly_units": e.UNITS.copy(),
            "hourly": hourly(2023),
        }
        for lat, lon in e.cells("BD")
    ]


def test_weather_only_queries_and_immutable_archives(tmp_path, monkeypatch):
    assert len(list(e.tasks())) == 18
    for country, year in e.tasks():
        endpoint = urlsplit(e.query(country, year))
        params = parse_qs(endpoint.query)
        assert endpoint.hostname == "archive-api.open-meteo.com"
        assert params["models"] == ["era5"] and params["timezone"] == ["GMT"]
        assert params["end_date"] == [f"{year}-12-31"]
        assert params["hourly"] == ["temperature_2m,dew_point_2m,precipitation"]
    for invalid in [("BD", 2019), ("MY", 2026), ("BD", 2027), ("XX", 2024)]:
        with pytest.raises(ValueError):
            e.query(*invalid)
    raw = json.dumps(reply()).encode()
    stamp = "2026-12-27T22:00:00+00:00"
    e.archive(tmp_path, "BD", 2023, raw, stamp)
    with pytest.raises(FileExistsError):
        e.archive(tmp_path, "BD", 2023, raw, stamp)
    monkeypatch.setattr(e, "urlopen", Mock(side_effect=AssertionError))
    monkeypatch.setattr(e, "tasks", lambda: [("BD", 2023)])
    e.acquire(tmp_path)
    e.urlopen.assert_not_called()
    folder = tmp_path / "BD_2023"
    receipt = folder / "receipt.json"
    original = receipt.read_bytes()
    receipt.write_text(json.dumps({**json.loads(original), "release_vintage": "known"}))
    with pytest.raises(ValueError):
        e.checked(tmp_path, "BD", 2023)
    receipt.write_bytes(original)
    (folder / "response.json").write_bytes(raw + b" ")
    with pytest.raises(ValueError):
        e.checked(tmp_path, "BD", 2023)


def test_invalid_provider_headers():
    data = reply()
    for change in [
        {"latitude": 0},
        {"utc_offset_seconds": 3600},
        {"hourly_units": {"temperature_2m": "K"}},
    ]:
        with pytest.raises(ValueError):
            e.parse(json.dumps([{**data[0], **change}, *data[1:]]).encode(), "BD")
    with pytest.raises(ValueError):
        e.parse(b"[]", "BD")


def test_published_grid_evidence_is_separate_and_reproducible():
    report = json.loads((PILOT_DIR / "quality.json").read_bytes())
    with (PILOT_DIR / "manifest.csv").open(encoding="utf-8", newline="") as stream:
        receipts = list(csv.DictReader(stream))
    assert len(receipts) == report["receipts_verified"] == 18
    for r, (country, year) in zip(receipts, e.tasks(), strict=True):
        assert r["url"] == e.query(country, year)
        assert r["use"] == "CLIMATE_QC_ONLY" and r["release_vintage"] == "UNKNOWN"
    assert report["local_hours_over_cells"] == 631200
    assert report["MY_week_edge_days_omitted"] == 32
    assert len(report["flags"]) == 1
    assert not any(
        report[k] for k in ("case_join", "eligible_for_modelling", "population_weighted")
    )
    path = PILOT_DIR / "era5_periods.parquet"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == report["parquet_sha256"]
    table = pq.read_table(path)
    assert table.schema.metadata[b"dataset"] == c.PILOT.encode()
    assert set(table["dataset"].to_pylist()) == {c.PILOT}
    assert "cases" not in table.column_names and "area_id" not in table.column_names
    assert table["available_at_issue"].null_count == table.num_rows == 3364
    assert max(table["end"].to_pylist()) == date(2025, 12, 31)
    keys = {(r["latitude"], r["longitude"], r["unit"], r["end"]) for r in table.to_pylist()}
    assert len(keys) == table.num_rows


def test_rehearse_network_to_parquet_without_live_service(tmp_path, monkeypatch):
    """Use one stub year and a marked exception to exercise the QC report."""
    data = reply()
    data[0]["hourly"]["dew_point_2m"][18] = 25.1
    body = json.dumps(data).encode("utf-8")

    response = MagicMock()
    response.__enter__.return_value = response
    response.status = 200
    response.headers.get_content_type.return_value = "application/json"
    response.read.return_value = body
    monkeypatch.setattr(e, "urlopen", Mock(return_value=response))
    monkeypatch.setattr(e, "tasks", lambda: [("BD", 2023)])
    monkeypatch.setattr(c, "tasks", e.tasks)
    monkeypatch.setattr(c, "START_YEAR", {"BD": 2023})
    monkeypatch.setattr(c, "LAST_YEAR", 2023)
    cache = tmp_path / "cache"
    e.acquire(cache)
    assert e.urlopen.call_args.args[0].full_url == e.query("BD", 2023)
    summary = c.build(cache, tmp_path / "pilot")
    assert summary["flags"][0]["utc"] == "2022-12-31T18:00Z"
    assert summary["period_rows"] == 48
    assert summary["BD_grid_days"] == 1460
    assert summary["receipts_verified"] == 1
    with pytest.raises(FileExistsError):
        c.build(cache, tmp_path / "pilot")


def test_reject_mixed_markers_before_writing(tmp_path):
    path = tmp_path / "invalid.parquet"
    with pytest.raises(ValueError):
        c.write_table(
            path, [{"dataset": "SYNTHETIC_ONLY"}, {"dataset": c.PILOT}], c.PILOT, c.CREDIT
        )
    assert not path.exists()
