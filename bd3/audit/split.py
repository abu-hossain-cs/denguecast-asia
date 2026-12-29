"""Split public source CSVs on their leading ISO date before decoding any other fields."""

import hashlib
import json
import os
import re
import sys
import zipfile
from datetime import date
from pathlib import Path


def split(source, folder):
    os.umask(0o077)
    if any((p / ".git").exists() for p in [folder.resolve(), *folder.resolve().parents]):
        raise ValueError("Outside any repository only")
    folder.mkdir(exist_ok=False, parents=True, mode=0o700)
    late = folder / "sealed"
    late.mkdir(mode=0o700)
    info = {}
    with zipfile.ZipFile(source) as z:
        for member in z.namelist():
            nm = Path(member).name
            if not nm.endswith(".csv") or nm == "district_coordinates.csv":
                continue
            sha = hashlib.sha256()
            dates = set()
            with (
                (folder / nm).open("xb") as a,
                (late / nm).open("xb") as b,
                z.open(member) as f,
            ):
                head = f.readline()
                if not head.decode("utf-8-sig").startswith("date,"):
                    raise ValueError("Require leading date")
                for out in (a, b):
                    out.write(head)
                sha.update(head)
                for line in f:
                    sha.update(line)
                    if not re.match(rb"20[0-9]{2}-[01][0-9]-[0-3][0-9],", line):
                        raise ValueError("Invalid date structure")
                    stamp = date.fromisoformat(line[:10].decode("ascii"))
                    dates.add(stamp)
                    (a if stamp.year < 2026 else b).write(line)
            os.chmod(late / nm, 0)
            info[nm] = {
                "sha256": sha.hexdigest(),
                "first": str(min(dates)),
                "last": str(max(dates)),
            }
    os.chmod(late, 0)
    (folder / "manifest.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    split(*map(Path, sys.argv[1:]))
