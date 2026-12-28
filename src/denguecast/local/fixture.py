"""Only this process's own deterministic synthetic fixture can enter the rehearsal."""

import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from denguecast.features.asof import fictional
from denguecast.local.intake import screen


def roundtrip(panel):
    fictional(panel)
    keys = ["area", "end"]
    if panel.duplicated(keys).any():
        raise ValueError("Duplicate fixture")
    raw = panel[[*keys, "y"]].rename(
        columns={"area": "area_id", "end": "period_end", "y": "cases"}
    )
    encoded = raw.sample(frac=1, random_state=42).to_csv(index=False).encode("ascii")
    with TemporaryDirectory(prefix="SYNTHETIC-") as folder:
        path = Path(folder) / "synthetic.csv"
        path.write_bytes(encoded)
        screen(path, fixture=True)
        if hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(encoded).digest():
            raise PermissionError("Changed fixture")
        clean = pd.read_csv(path, dtype={"area_id": str, "cases": "int64"})
    clean.columns = [*keys, "y"]
    clean["end"] = pd.to_datetime(clean.end, format="%Y-%m-%d").dt.date
    if clean.isna().any().any() or clean.duplicated(keys).any() or (clean.y < 0).any():
        raise ValueError("Invalid fixture")
    joined = panel.drop(columns="y").merge(clean, on=keys, how="left", validate="one_to_one")
    joined = joined[panel.columns]
    pd.testing.assert_frame_equal(panel, joined, check_exact=True)
    return joined
