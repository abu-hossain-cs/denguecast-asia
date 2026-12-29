"""Run privately. No source rows, values or free-text notes are printed."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from denguecast.bd34_gate import Hold, require_reviews

SAMPLE = Path(__file__).resolve().parents[1] / "bd3/audit/selection.csv"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ai", type=Path)
    parser.add_argument("author", type=Path)
    args = parser.parse_args()
    try:
        decision = require_reviews(args.ai, args.author, SAMPLE)
    except Hold as exc:
        raise SystemExit(f"HOLD · {exc}") from None
    print("PASS · distinct district-days 100")
    print(json.dumps(asdict(decision.ai)))
    print(json.dumps(asdict(decision.personal)))
    print("Distinct disagreements", len(decision.affected), decision.affected)
