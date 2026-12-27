"""Synthetic sensitivity runner. No case inputs or model re-selection."""

import argparse
import json
from pathlib import Path

from denguecast.evaluate.stress import sensitivity
from denguecast.evaluate.transfer import TREE, leave_one_out, run_transfer
from denguecast.features.asof import assemble
from denguecast.models.experiment import TASKS, key
from denguecast.process.synthetic import LABEL


def checks(bank, out, mode):
    out.mkdir(exist_ok=False, parents=True)
    if mode == "transfer":
        work = {"directions": run_transfer(grid=True)}
        df, _ = assemble("MY", "month", 1)
        work["fallback"] = dict(leave_one_out(df, TREE[:1]))
    else:
        work = {}
        for task in TASKS:
            work[key(task)] = sensitivity(bank, task, out / key(task))
            print("Synthetic stress checks", key(task), flush=True)
    (out / "checks.json").write_text(
        json.dumps({"dataset": LABEL, **work}, indent=2, allow_nan=False)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("mode", choices=("transfer", "stress"))
    args = parser.parse_args()
    checks(args.bank, args.out, args.mode)
