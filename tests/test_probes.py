"""Check data-source evidence offline. No real outcome series or account is needed in CI."""

import csv
import hashlib
import json
import re
import zipfile
from datetime import date, datetime, timedelta
from io import BytesIO
from pathlib import Path

import pytest
import yaml

from denguecast.ingest import access, probe
from denguecast.ingest.indexes import catalogue, release_audit, selangor
from denguecast.ingest.inventory import checked
from denguecast.ingest.structure import calendar, daily_csv, spatial, workbook_keys

ROOT = Path(__file__).resolve().parents[1]


def test_reviewed_manifest_covers_every_candidate(monkeypatch):
    monkeypatch.chdir(ROOT)
    registry, sources = probe.registry()
    with Path("data/raw/manifest.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for key, spec in registry.items():
        matches = [r for r in rows if r["resource_id"] == key]
        assert {(r["source_id"], r["country"]) for r in matches} == set(sources[key])
        assert all(r["source_url"] == access.public_url(spec["url"]) for r in matches)
        if expected := spec.get("expected_sha256"):
            assert matches[-1]["sha256"] == expected
    for row in rows:
        assert datetime.fromisoformat(row["accessed_at_utc"]).utcoffset() == timedelta(0)
        assert row["licence"] and row["redistribution_status"] == "LOCAL_ONLY"
        if row["final_url"]:
            assert access.public_url(row["final_url"]) == row["final_url"]
        if row["status"] == "OK":
            assert row["http_status"] == "200" and int(row["size_bytes"]) > 0
            assert re.fullmatch("[a-f0-9]{64}", row["sha256"])
        else:
            assert row["http_status"] or row["status"] == "BLOCKED_NO_CDS_KEY"
    latest = {r["resource_id"]: r["status"] for r in rows}
    summary = json.loads(Path("docs/evidence/structure.json").read_text(encoding="utf-8"))
    assert not summary["parsing_errors"]
    assert len(latest) == summary["unique_resources"]
    assert summary["status"] == {
        s: list(latest.values()).count(s) for s in set(latest.values())
    }


def test_conditional_approval_preserves_unknown_delay_and_test_lock():
    for country, unit in [("malaysia", "state_week"), ("bangladesh", "division_month")]:
        data = yaml.safe_load((ROOT / f"config/{country}.yaml").read_text(encoding="utf-8"))
        decision = data["unit_decision"]
        if decision["status"] == "CONDITIONAL":
            assert data["approved_unit"] == unit
            assert not decision["modelling_authorised"]
            assert data["reporting_delay_days"] is None
            assert data["proposed_time_step"] == decision["time_step"]
    lock = yaml.safe_load((ROOT / "config/project.yaml").read_text())["locked_test"]
    assert lock["status"] == "locked"


def test_signed_url_and_userinfo_do_not_enter_log():
    raw = "https://user:example@host.test/file?q=denggi&signature=private&token=hidden#details"
    assert access.public_url(raw) == "https://host.test/file?q=denggi"
    with pytest.raises(ValueError):
        access.public_url("http://host.test/file")


@pytest.mark.parametrize("fmt", ["csv", "xlsx", "pdf", "zip", "grib", "json"])
def test_html_error_is_not_a_dataset(fmt):
    with pytest.raises(ValueError):
        access.validate_format(b"<html>Unavailable, retry</html>", fmt)


def test_pinned_checksum_mismatch_is_blocked_and_never_overwritten(tmp_path, monkeypatch):
    class Example(BytesIO):
        status = 200
        url = "https://host.test/data?signature=private"

    monkeypatch.setattr(access, "urlopen", lambda *_a, **_k: Example(b"date,label\n"))
    spec = {
        "format": "csv",
        "url": "https://host.test/test",
        "expected_sha256": "0" * 64,
        "observation_start": "2021-01-01",
        "observation_end": "2021-12-31",
    }
    result = access.fetch("sample", spec, tmp_path)
    assert result["status"] == "CHECKSUM_MISMATCH"
    assert result["sha256"] == hashlib.sha256(b"date,label\n").hexdigest()
    assert "private" not in str(result)
    with pytest.raises(FileExistsError):
        access.fetch("sample", spec, tmp_path)


def test_edited_local_download_fails_recheck(tmp_path):
    (tmp_path / "x.csv").write_bytes(b"modified")
    (tmp_path / "manifest.csv").write_text(
        "resource_id,status,format,sha256,size_bytes,accessed_at_utc\n"
        "x,OK,csv,0,8,2025-12-21T00:00:00+00:00\n"
    )
    with pytest.raises(ValueError, match="no longer matches"):
        checked(tmp_path)


def test_cds_missing_key_records_no_request(tmp_path, monkeypatch):
    monkeypatch.delenv("CDSAPI_KEY", raising=False)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    def forbid(*_a, **_k):
        pytest.fail("A blocked CDS request must not connect")

    monkeypatch.setattr(access, "urlopen", forbid)
    for country in ["MY", "BD"]:
        rec = access.cds_sample(country, tmp_path)
        assert rec["status"] == "BLOCKED_NO_CDS_KEY" and not rec["http_status"]
        assert not rec["sha256"]
        req = access.tiny_request(country)
        assert req["time"] == ["00:00"] and len(req["area"]) == 4


def test_calendar_distinguishes_a_missing_leap_day_from_a_duplicate():
    days = [date(2024, 1, 1) + timedelta(i) for i in range(366)]
    assert calendar(days)["complete_calendar_years"] == [2024]
    days[59] = days[58]
    data = calendar(days)
    assert data["duplicates"] == 1 and data["complete_calendar_years"] == []
    assert data["unlisted_first_30"] == ["2024-02-29"]


def test_catalogue_checks_metadata_and_detects_page_change():
    page = (
        '<script id="__NEXT_DATA__">'
        + json.dumps(
            {
                "props": {
                    "pageProps": {
                        "collection": {
                            "health": {
                                "x": [{"id": "test", "title": "Kes Denggi"}, {"id": "other"}]
                            }
                        }
                    }
                }
            }
        )
        + "</script>"
    )
    assert catalogue(page) == {"distinct_ids": 2, "matches": ["test"]}
    with pytest.raises(ValueError):
        catalogue("Loading...")


def test_week_label_without_anchor_is_not_counted():
    html = '<a href="/images/2026/denggi/ME1_26.pdf"></a>ME2'
    html += '<a href="/images/2026/denggi/ME3_26%20NEW.pdf"></a>'
    assert selangor(html)["2026"]["missing_inside"] == [2]


def test_bangla_release_date_is_separate_from_publication_and_detail_deduplicates():
    old = '<a href="/vpr/20260902_dengue_all.pdf">old</a>'
    recent = (
        '<tr class="table-tr"><td data-column="title">ডেঙ্গু (০৪/০৯/২০২৬)</td>'
        '<a href="x.pdf"></a><td data-column="publish_date"><span>০৬-০৯-২০২৬</span></td></tr>'
    )
    detail = '<h2>ডেঙ্গু (০৪/০৯/২০২৬)</h2>প্রকাশের তারিখ: ০৬-০৯-২০২৬<a href="x.pdf"></a>'
    r = release_audit(old, recent, [detail])
    assert r["publication_minus_report_days"] == {2: 1}
    assert r["all_modern_links_after_deduplication"]["unlisted_first_30"] == ["2026-09-03"]
    with pytest.raises(ValueError, match="Conflicting"):
        release_audit(old, recent, [detail.replace("০৬-০৯", "০৫-০৯")])


def test_daily_keys_are_independent_of_outcomes(tmp_path):
    path = tmp_path / "days.csv"
    template = "Date,example\n01-01-22,{}\n03-01-22,{}\n"
    path.write_text(template.format("a", "b"))
    r = daily_csv(path)
    path.write_text(template.format("changed", ""))
    assert daily_csv(path) == r and r["unlisted_count"] == 1


def test_expand_only_documented_merges(tmp_path):
    path = tmp_path / "x.xlsx"
    strings = ["Division", "Year", "Month", "Area ", "January", "February"]
    ss = "<sst>" + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>"
    sheet = (
        '<sheet><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c>'
        '<c r="C1" t="s"><v>2</v></c></row><row r="2"><c r="A2" t="s"><v>3</v></c>'
        '<c r="B2"><v>2020</v></c><c r="C2" t="s"><v>4</v></c></row>'
        '<row r="3"><c r="C3" t="s"><v>5</v></c></row>'
        '<mergeCell ref="A2:A3"/><mergeCell ref="B2:B3"/></sheet>'
    )
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/sharedStrings.xml", ss)
        z.writestr("xl/worksheets/sheet1.xml", sheet)
    r = workbook_keys(path, "BD")
    assert r["distinct"] == 2 and r["area_labels"] == ["Area"] and r["missing"] == 10


def test_national_week_plus_state_year_does_not_imply_state_week(tmp_path):
    register = tmp_path / "source.csv"
    register.write_text(
        "UUID,source_cat,case_definition_original,country\ns1,source,DHF,Indonesia\n"
    )
    path = tmp_path / "spatial.zip"
    header = ",".join(
        ["key"] * 11
        + ["dengue_total", "case_definition_standardised", "S_res", "T_res", "UUID"]
    )
    records = [
        f'x,"A, B",x,x,"MYS",x,x,x,2020-01-01,2020-01-07,2020,hidden,Total,{s},{t},s1'
        for s, t in [("Admin0", "Week"), ("Admin1", "Year")]
    ]
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("Spatial_extract_V1_4.csv", "\n".join([header, *records]))
    result = spatial(path, register)
    assert set(result) == {"MYS / Admin0 / Week / Total", "MYS / Admin1 / Year / Total"}
    state_year = result["MYS / Admin1 / Year / Total"]
    assert state_year["rows_linking_to_dhf_label"] == 1
    assert state_year["conflicting_register_countries"] == {"s1": "Indonesia"}
    assert "hidden" not in str(result)
