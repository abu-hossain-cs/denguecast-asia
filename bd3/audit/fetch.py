"""Explicit local acquisition of the two pinned public releases. Never run in CI."""

import json
import os
import sys
from pathlib import Path
from urllib.request import Request, urlopen

from quality import verify
from split import split


def retrieve(root):
    root = root.resolve()
    if any((p / ".git").exists() for p in [root, *root.parents]):
        raise PermissionError("Use a new private directory outside Git")
    os.umask(0o077)
    root.mkdir(exist_ok=False)
    raw = root / "raw"
    raw.mkdir()

    def get(name, link):
        if not link.startswith("https://data.mendeley.com/"):
            raise ValueError("Unexpected host")
        request = Request(
            link,
            headers={"Accept": "application/vnd.mendeley-public-dataset.1+json"}
            if "/public-api/datasets" in link
            else {},
        )
        with urlopen(request, timeout=120) as stream:
            (raw / name).write_bytes(stream.read())

    base = "https://data.mendeley.com/public-api/"
    ds = base + "datasets/xmkrm5mpjt/"
    get("folders1", ds + "folders/1")
    get("m00", ds + "files?folder_id=root&version=1")
    for i, row in enumerate(json.loads((raw / "folders1").read_text())):
        get("mfold" + str(i), ds + "files?folder_id=" + row["id"] + "&version=1")
    get("m10", base + "datasets/z5mvwrfgsz/files?folder_id=root&version=1")
    for i, row in enumerate(json.loads((raw / "m10").read_text())):
        if row["filename"].lower().endswith(".csv"):
            get("division" + str(i), row["content_details"]["download_url"])
    get("archive", base + "zip/xmkrm5mpjt/download/1")
    hashes = verify(raw)
    import pandas as pd

    if not hashes.equals(pd.read_csv(Path(__file__).with_name("hashes.csv"))):
        raise ValueError("Dataset changed, stop")
    split(raw / "archive", root / "dev")
    (root / "development").write_text(str(root / "dev"))
    for d in ["pdf", "work"]:
        (root / d).mkdir()
    import holidays

    (root / "holidays").write_text(
        json.dumps(
            {
                str(k): v
                for k, v in holidays.country_holidays("BD", years=range(2022, 2026)).items()
            }
        )
    )
    picks = []
    for i, row in pd.read_csv(Path(__file__).with_name("weather_check.csv")).iterrows():
        assert row.source.startswith("https://archive-api.open-meteo.com/v1/archive?")
        with urlopen(row.source, timeout=40) as f:
            (raw / ("era" + str(i))).write_bytes(f.read())
        picks.append([i, row.division, row.region, row.date, row.source])
    (root / "picks").write_text(json.dumps(picks))


if __name__ == "__main__":
    retrieve(Path(sys.argv[1]))
