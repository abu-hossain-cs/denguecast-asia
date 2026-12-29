"""Bounded development only. A complete local snapshot can be verified without refitting."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def snapshot(d):
    return {
        str(f.relative_to(d)): digest(f)
        for f in sorted(d.rglob("*"))
        if f.is_file() and f.name != "complete.json" and ".tmp" not in f.name
    }


def main():
    os.umask(0o077)
    for var in [
        "OPENBLAS_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "MKL_NUM_THREADS",
        "OMP_NUM_THREADS",
    ]:
        os.environ[var] = "1"
    w = Path(os.environ["W"]).resolve()
    d = w / "run"
    if w.is_relative_to(ROOT) or any(
        Path(os.environ[k]).resolve().is_relative_to(ROOT) for k in ["Z", "A"]
    ):
        raise ValueError("Keep both source checks, ZIP and checkpoint outside Git")
    os.environ["D"] = str(d)
    d.mkdir(mode=0o700, exist_ok=True, parents=True)
    from forecast import SCENARIOS
    from intake import require, validate

    validate(os.environ["Z"], os.environ["A"], w / "District-review-Author-20.csv")
    require(
        digest(Path(os.environ["Z"]))
        == "31e3914437f3fbe56c5049b02863be25a37b7d3f91cf809ec18ac28ff423a2d3",
        "Unrecognised ZIP",
    )
    complete = d / "complete.json"
    if complete.exists():
        require(json.loads(complete.read_text())["files"] == snapshot(d), "Changed checkpoint")
        print("Verified complete development checkpoint. No further processing.")
        return
    holidays = HERE / "holiday_dates.json"
    dates = d / "holidays.json"
    if dates.exists():
        require(
            sorted(json.loads(dates.read_text())) == json.loads(holidays.read_text()),
            "Holiday calendar mismatch",
        )
    else:
        dates.write_bytes(holidays.read_bytes())
    leads = ["1", "2", "3", "4"]
    for script, args in [
        ("forecast", list(SCENARIOS)),
        ("stability", leads),
        ("probability", leads),
        ("metrics", []),
        ("reliability", []),
        ("explanation_report", []),
        ("sensitivity", list(SCENARIOS)),
        ("extras", []),
        ("validate_run", []),
    ]:
        print("Development", script, flush=True)
        subprocess.run([sys.executable, str(HERE / (script + ".py")), *args], check=True)
    tmp = d / "complete.tmp"
    tmp.write_text(
        json.dumps(
            dict(
                stage="development",
                protocol="protocol-v3.4",
                inputs="2022-2025",
                files=snapshot(d),
            ),
            indent=2,
        )
    )
    tmp.replace(complete)
    print("Development complete. Reserved outcomes remain sealed.")


if __name__ == "__main__":
    main()
