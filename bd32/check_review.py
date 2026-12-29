"""Local preflight only. Uses the private adjudicated export. Never starts a fit."""

import argparse
from pathlib import Path

from denguecast.bd32_gate import require_review

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("export", type=Path)
    selection = Path(__file__).resolve().parents[1] / "bd3/audit/selection.csv"
    try:
        confirmed = require_review(cli.parse_args().export, selection)
    except PermissionError as exc:
        cli.exit(2, f"HOLD · {exc}\n")
    print("Review criterion satisfied for development only", confirmed.disagreements)
