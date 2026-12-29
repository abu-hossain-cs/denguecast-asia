"""Reproduce the private static review index. No execution or saved output extraction."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

SHA = "c5c473fa5541f041b4ccac73bec2906bcceca1cfce6966e4cf417e4da7f0ff12"
SEARCH = re.compile(
    r"\bbrier\b|logistic|\balerts?\b|\balarms?\b|abstain|abstention|instability|"
    r"cross.?fit|decision.?error",
    re.I,
)
INSPECTED = {
    "00": "5,7,8,11,14",
    "01": "4,5,7,8,9",
    "02": "6,8,9,10,11,12",
    "03A": "5,8,9",
    "03B": "4,5,6",
    "04A": "7,8,11,12,13,14,15",
    "04B": "7,8,9,10,11,13,14",
    "05": "6,7,8,9,10",
    "06": "6,7,8,9,10,12",
    "07": "5,6,7,8,9",
}


def index(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected software release")
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".ipynb"):
                continue
            raw = archive.read(name)
            cells = json.loads(raw)["cells"]
            code = ["".join(c["source"]) for c in cells if c["cell_type"] == "code"]
            file = Path(name).name
            refs = INSPECTED[file.split("_")[0]]
            assert all(cells[int(i) - 1]["cell_type"] == "code" for i in refs.split(","))
            yield (
                file,
                hashlib.sha256(raw).hexdigest(),
                len(code),
                refs,
                sum(len(SEARCH.findall(c)) for c in code),
            )


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("notebook", "sha256", "code_cells", "review_locators_1_based", "search_hits"))
    out.writerows(index(Path(sys.argv[1])))
