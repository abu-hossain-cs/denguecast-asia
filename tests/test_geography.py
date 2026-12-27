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
