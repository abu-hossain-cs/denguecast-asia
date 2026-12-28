"""No surveillance inputs. Every file in these tests is produced in tmp_path."""

import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from denguecast.eligibility import FittingBlocked
from denguecast.features.asof import assemble
from denguecast.local import intake as gate
from denguecast.local.fixture import roundtrip
from denguecast.local.outputs import render
from denguecast.local.run import agency

HEADER = "area_id,period_end,cases"
GOOD = "MY-01,2022-03-05,0"


def exercise(root, payload, name="aggregate.csv"):
    p = root / name
    if isinstance(payload, str):
        p.write_text(payload)
    else:
        p.write_bytes(payload)
    receipt = gate.intake(p, root / "vault")
    assert receipt["authorises_fitting"] is False
    return receipt["status"]


def book(tmp_path, rows, tab="Sheet1", hidden=False, formula=False, shared=False):
    with ZipFile(tmp_path / "build.zip", "w") as z:
        state = "hidden" if hidden else "visible"
        z.writestr(
            "xl/workbook.xml",
            f'<workbook><sheets><sheet name="{tab}" state="{state}"/></sheets></workbook>',
        )
        table = []
        strings = []
        for i, row in enumerate(rows, 1):
            cells = []
            for col, value in enumerate(row.split(",")):
                ref = f"{chr(65 + col)}{i}"
                if formula and ref == "C2":
                    cell = f'<c r="{ref}"><f>SUM(0)</f><v>0</v></c>'
                elif shared:
                    strings.append(f"<si><t>{value}</t></si>")
                    cell = f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>'
                else:
                    cell = f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
                cells.append(cell)
            table.append(f'<row r="{i}">' + "".join(cells) + "</row>")
        z.writestr(
            "xl/worksheets/sheet1.xml",
            "<worksheet><sheetData>" + "".join(table) + "</sheetData></worksheet>",
        )
        if shared:
            z.writestr("xl/sharedStrings.xml", "<sst>" + "".join(strings) + "</sst>")
    return (tmp_path / "build.zip").read_bytes()


@pytest.mark.parametrize("shared", [True, False])
def test_native_dates_formats_and_no_output(tmp_path, shared, capsys):
    rows = [HEADER, GOOD]
    assert exercise(tmp_path, "\n".join(rows)) == "METADATA_SCREENED_ONLY"
    assert (
        exercise(tmp_path, book(tmp_path, rows, shared=shared), "weekly.xlsx") == "QUARANTINED"
    )
    assert (
        exercise(tmp_path, book(tmp_path, rows, shared=shared), "agency.xlsx")
        == "METADATA_SCREENED_ONLY"
    )
    assert not any(capsys.readouterr())


@pytest.mark.parametrize(
    "bad",
    [
        "2026-01-01",
        "2027-01-01",
        "01/02/25",
        "2024-02-30",
        "",
        "45800",
        "2025-02-01T00",
        "2025-01-01,secret",
        "=NOW()",
    ],
)
def test_dates_checked_before_payload(tmp_path, bad, monkeypatch):
    original = gate.review
    phases = []

    def trace(row, meta, fixture):
        phases.append(meta)
        assert "cases" not in row
        original(row, meta, fixture)

    monkeypatch.setattr(gate, "review", trace)
    rows = [HEADER, GOOD, f"MY-01,{bad},NA"]
    for source, name in [
        ("\n".join(rows), "moh.csv"),
        (book(tmp_path, rows), "moh.xlsx"),
        (book(tmp_path, rows, shared=True), "dghs.xlsx"),
    ]:
        assert exercise(tmp_path, source, name) == "QUARANTINED"
    assert phases and all(phases)


@pytest.mark.parametrize(
    "field",
    [
        "patient_id",
        "name",
        "phone",
        "address",
        "passport",
        "notes",
        "national_id",
        "cases",
        "unknown",
        "lat",
    ],
)
def test_extra_columns_rejected(tmp_path, field):
    rows = [HEADER + "," + field, GOOD + ",withheld"]
    for payload, name in [
        ("\n".join(rows), "agency.csv"),
        (book(tmp_path, rows), "agency.xlsx"),
    ]:
        assert exercise(tmp_path, payload, name) == "QUARANTINED"


def test_hidden_text_and_hazards(tmp_path, capsys):
    for value in [
        "MY-01,2023-01-01,user@example.invalid",
        "MY-99,2022-01-01,NA",
        "MY-01,2022-01-01,1234567890",
        "MY-01,2022-01-01,-1",
    ]:
        assert exercise(tmp_path, HEADER + "\n" + value) == "QUARANTINED"
    rows = [HEADER, GOOD]
    for extra in [
        dict(hidden=True),
        dict(formula=True),
        dict(tab="patients"),
        dict(tab="MY 2026"),
    ]:
        assert exercise(tmp_path, book(tmp_path, rows, **extra), "data.xlsx") == "QUARANTINED"
    assert exercise(tmp_path, "\n".join(rows), "personal-2026.csv") == "QUARANTINED"
    assert exercise(tmp_path, b"unsupported binary", "moh.xls") == "QUARANTINED"
    assert not any(capsys.readouterr())
    for path in (tmp_path / "vault").glob("*/receipt.json"):
        assert set(json.loads(path.read_text())) == {"status", "authorises_fitting"}


def test_gate_precedes_any_path_access(tmp_path):
    class Bomb:
        def __getattribute__(self, name):
            raise AssertionError(name)

    with pytest.raises(FittingBlocked):
        agency(Bomb())
    with pytest.raises(gate.Unsafe):
        gate.private(Path.cwd() / "only-a-test")
    assert not list(tmp_path.iterdir())


def test_synthetic_join_and_restricted_export(tmp_path):
    df, _ = assemble("MY", "month", 1, areas=2)
    assert roundtrip(df).equals(df)
    with pytest.raises(PermissionError):
        roundtrip(df.assign(dataset="external"))
    (tmp_path / "SYNTHETIC-results.json").write_text('{"dataset":"unknown"}')
    with pytest.raises(PermissionError):
        render(tmp_path)


def test_all_date_columns_and_persistent_quarantine(tmp_path):
    for dates in ["2026-01-01", "2025-02-29", "2022-03-04"]:
        body = HEADER + ",release_date\n" + GOOD + "," + dates
        assert exercise(tmp_path, body) == "QUARANTINED"
    assert len(list((tmp_path / "vault").glob("sealed-*/aggregate.csv"))) == 3


@pytest.mark.parametrize(
    "part", ["OneDrive - Campus", "iCloud Drive", "Google Drive", "CloudStorage"]
)
def test_synced_paths(tmp_path, part):
    with pytest.raises(gate.Unsafe):
        gate.private(tmp_path / part / "aggregate.csv")


def test_overlong_header(tmp_path):
    assert exercise(tmp_path, HEADER + " " * 290 + "\n" + GOOD) == "QUARANTINED"
