import hashlib
import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from denguecast.ingest.geography import DEST
from denguecast.process.regional import matrix


@pytest.mark.parametrize("iso,n,year,rows", [("MYS", 16, 2014, 12304), ("BGD", 8, 2020, 576)])
def test_regional_qc(iso, n, year, rows):
    weights = pd.read_parquet(DEST / "weights.parquet")
    for j in range(year, 2026):
        ids, a = matrix(
            weights[(weights.iso == iso) & (weights.year == j)].to_dict("records"), iso
        )
        assert len(ids) == n and np.allclose(a.sum(1), 1)
    q = json.loads((DEST / "quality.json").read_bytes())[iso]
    path = DEST / f"{iso}_climate.parquet"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == q["sha256"]
    df = pd.read_parquet(path)
    assert len(df) == rows and df.shape_id.nunique() == n and df.available_at_issue.isna().all()
    assert df.end.max() == date(2025, 12, 31) and df.use.eq("RETROSPECTIVE_QC_ONLY").all()
    assert not df.duplicated(["shape_id", "unit", "end"]).any()
    assert df.rh_pct.between(0, 100).all() and (df.precipitation_mm >= 0).all()
    receipt = pd.read_csv(DEST / "archive.csv")
    assert receipt.object.nunique() == 237
    for _, g in receipt[receipt.iso == iso].groupby("variable"):
        assert (g.hours.sum() - 24) * a.shape[1] == q["grid_hours"]


def test_comparison():
    pairs = pd.read_csv(DEST / "comparison.csv")
    assert pairs.groupby("variable").size().eq(96).all()
    assert np.allclose(pairs.open_meteo - pairs.arco_era5, pairs.difference)


def test_regional_hourly_pair_inventory():
    from denguecast.ingest.bulk import BOX, VARS
    from denguecast.ingest.bulk_check import load_csv, plan
    from denguecast.ingest.compare import STAMP

    frame = pd.read_csv(DEST / "bulk_comparison.csv")
    assert set(frame[["iso", "variable", "utc"]].itertuples(index=False, name=None)) == {
        (iso, var, t.isoformat() + "Z") for iso in BOX for var in VARS for t in STAMP
    }
    assert len(frame) == 72 and len(plan(load_csv("archive.csv"))) == 54
    assert frame.grid_cells.sum() == 95760 and frame.areas.sum() == 864
    for iso, (s, n, w, e) in BOX.items():
        subset = frame[frame.iso == iso]
        assert subset.grid_cells.eq((n - s) * (e - w)).all()
        assert subset.areas.eq({"MYS": 16, "BGD": 8}[iso]).all()
    for prefix in ("grid", "area"):
        mae = frame[f"{prefix}_mae"]
        peak = frame[f"{prefix}_max_abs"]
        assert np.isfinite(peak).all() and mae.le(peak).all()
        assert frame[f"{prefix}_bias"].abs().le(mae + 1e-8).all()
    assert (frame.area_max_abs <= frame.grid_max_abs + 1e-8).all()


def test_bulk_alignment_wraps_longitude_and_reverses_latitude():
    from denguecast.ingest.bulk_check import align, summary

    field = np.arange(721 * 1440).reshape(721, 1440)
    np.testing.assert_array_equal(
        align(field, (360, 362, 719, 721)),
        [[field[360, 1439], field[360, 0]], [field[359, 1439], field[359, 0]]],
    )
    assert summary(np.array([-1.0, 3.0])) == [2, 1.0, 2.0, 3.0]
    with pytest.raises(ValueError, match="grid"):
        align(field.T, (0, 1, 0, 1))
    with pytest.raises(ValueError, match="paired"):
        summary(np.array([np.nan]))


def test_reject_ambiguous_slab_and_shifted_pilot():
    from denguecast.ingest.bulk_check import compare_points, load_csv, plan

    manifest = load_csv("archive.csv")
    row = next(r for r in manifest if "year_2020" in r["object"])
    with pytest.raises(ValueError, match="overlapping"):
        plan([*manifest, row])
    with pytest.raises(ValueError, match="Missing"):
        plan([r for r in manifest if r != row])
    points = [dict(lat=lat, lon=lon, arco_era5=0) for lat in [0, 0.25] for lon in [0, 0.25]]
    a = np.zeros((2, 2))
    compare_points(a, (360, 362, 720, 722), points)
    a[0, 1] = 1
    with pytest.raises(ValueError, match="disagree"):
        compare_points(a, (360, 362, 720, 722), points)


def test_bulk_integrity_check_before_comparison(monkeypatch, tmp_path):
    from denguecast.ingest import bulk_check

    monkeypatch.setattr(bulk_check, "ROOT", tmp_path)
    arr = np.arange(12, dtype="float32").reshape(2, 2, 3)
    row = dict(
        object="f.om",
        iso="MYS",
        utc_start="2020-01-01",
        hours=3,
        etag="abc",
        float32_sha256=hashlib.sha256(np.moveaxis(arr, -1, 0).tobytes()).hexdigest(),
    )
    np.savez(
        tmp_path / "f_temperature_2m.npz", url="f.om", MYS=arr, etag="abc", first="2020-01-01"
    )
    np.testing.assert_array_equal(bulk_check.slab(row, "temperature_2m"), arr)
    with pytest.raises(ValueError, match="receipt"):
        bulk_check.slab(dict(row, float32_sha256="wrong"), "temperature_2m")
    with pytest.raises(ValueError, match="version"):
        bulk_check.slab(dict(row, etag="other"), "temperature_2m")
