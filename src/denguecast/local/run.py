"""One offline entry point. Only internally generated fictional inputs can be fitted."""

import argparse
import json
import os
import tempfile
import time
from pathlib import Path

from denguecast.eligibility import FittingBlocked, require_fitting_clearance
from denguecast.local.intake import private


def agency(_receipt):
    # Do not stat, resolve, open or parse any delivery before the existing gate.
    require_fitting_clearance()
    raise FittingBlocked("A separately verified agency mapping and release are required")


def rehearse(out):
    from denguecast.models.experiment import TASKS, run
    from denguecast.process.synthetic import LABEL

    start = time.perf_counter()
    out = private(out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="SYNTHETIC-", dir=out) as d:
        root = Path(d)
        for task in TASKS:
            run(task, root, grid=True, areas=2, rehearsal=True)
        (root / "run.json").write_text(json.dumps(dict(dataset=LABEL, grid=True)))
        from denguecast.local.outputs import results

        results(root, out)
    seconds = time.perf_counter() - start
    rec = {
        "watermark": "SYNTHETIC",
        "tasks": len(TASKS),
        "wall_seconds": round(seconds, 2),
        "candidate_settings_per_task": 44,
        "base_fit_years": [2022, 2023, 2024],
        "validation": [2023, 2024],
        "calibration": [2025],
        "surveillance_files": 0,
    }
    (out / "SYNTHETIC-receipt.json").write_text(json.dumps(rec, indent=2) + "\n")
    print("SYNTHETIC rehearsal complete", rec["wall_seconds"], "seconds")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--rehearse", type=Path, metavar="NEW_LOCAL_FOLDER")
    mode.add_argument("--cleared", type=Path, metavar="PRIVATE_RECEIPT")
    args = ap.parse_args()
    if args.cleared is not None:
        try:
            agency(args.cleared)
        except FittingBlocked:
            raise SystemExit("REFUSED. No authorised real-data run. No file opened.") from None
    else:
        rehearse(args.rehearse)


if __name__ == "__main__":
    main()
