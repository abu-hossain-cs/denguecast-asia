"""Read only the bounded v1 development ZIP after both source checks. No download API."""

import csv
import hashlib
import io
import json
from datetime import date
from pathlib import Path
from zipfile import ZipFile

from denguecast.bd31_audit import DEV_SHA
from denguecast.bd33_synthetic import verify_grid
from denguecast.bd34_gate import require_reviews

ROOT = Path(__file__).resolve().parents[2]
AUD = ROOT / "bd3/audit"
DOI = "10.17632/xmkrm5mpjt.1"


def require(cond, reason):
    if not cond:
        raise ValueError(reason)


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def bounded_date(stream, name, row):
    # Stop on a bad leading date without requesting the remaining fields.
    prefix = stream.read(11)
    require(
        len(prefix) == 11
        and prefix[10:] == b","
        and b"2022-01-01" <= prefix[:10] <= b"2025-12-31",
        f"{name} record {row} out of bounds",
    )
    stamp = date.fromisoformat(prefix[:10].decode("ascii"))
    require(stamp.isoformat().encode() == prefix[:10], "Noncanonical date")
    return prefix, stamp


def validate(path, ai, author):
    check = require_reviews(ai, author, AUD / "selection.csv")
    for kind, r in zip(["ai", "author"], [check.ai, check.personal], strict=True):
        meta = json.loads((ROOT / f"bd34/evidence/{kind}_check.json").read_text())
        require(r.digest == meta["private_sha256"], "Unrecognised check record")
    verify_grid(csv.DictReader((ROOT / "bd33/evidence/seasonal.csv").read_text().splitlines()))
    registry = {
        r["file"]: r["sha256"]
        for r in csv.DictReader((AUD / "hashes.csv").read_text().splitlines())
        if r["doi"] == DOI and r["file"].endswith(".csv")
    }
    records = []
    with ZipFile(path) as z:
        require(
            sorted(z.namelist()) == sorted([*registry, "EXTRACT_MANIFEST.json"]),
            "Incorrect ZIP inventory",
        )
        require(all(f.file_size < 30000000 for f in z.infolist()), "File size out of bounds")
        m = json.loads(z.read("EXTRACT_MANIFEST.json"))
        require(m["source"] == DOI and set(m["files"]) == set(registry), "Wrong release")
        for name, info in m["files"].items():
            require(info["original_sha256"] == registry[name], f"{name}: release digest")
            require(
                info.get("identical_to_original", True)
                == (info["original_sha256"] == info["extract_sha256"]),
                f"{name}: identity",
            )
            if name == "dengue_district_daily.csv":
                require(info["extract_sha256"] == DEV_SHA, "Earlier independent prefix hash")
            dated = name != "district_coordinates.csv"
            if dated:
                require(
                    "2022-01-01" <= info["first"] <= info["last"] <= "2025-12-31",
                    f"{name}: date bounds",
                )
            sha = hashlib.sha256()
            days = set()
            with z.open(name) as f:
                header = f.readline(4096)
                require(
                    header.startswith(b"date," if dated else b"region,"), "Invalid first column"
                )
                sha.update(header)
                for i in range(info["rows"]):
                    if dated:
                        prefix, stamp = bounded_date(f, name, i + 1)
                        days.add(stamp)
                        sha.update(prefix)
                    line = f.readline(65536)
                    require(
                        bool(line) and len(line) < 65536, f"{name}: incomplete record {i + 1}"
                    )
                    sha.update(line)
                require(f.read(1) == b"", f"{name}: excess rows")
            require(sha.hexdigest() == info["extract_sha256"], f"{name}: extract digest")
            if dated:
                require(
                    str(min(days)) == info["first"] and str(max(days)) == info["last"],
                    f"{name}: time span",
                )
            records.append(
                dict(
                    file=name,
                    **info,
                    unique_dates=len(days),
                    release_match=True,
                    extract_match=True,
                    row_count_match=True,
                    leading_date_check="PASS" if dated else "coordinate lookup",
                )
            )
    return records


def frame(path, name):
    import pandas as pd

    with ZipFile(path) as f:
        return pd.read_csv(io.BytesIO(f.read(name + ".csv")), parse_dates=["date"])
