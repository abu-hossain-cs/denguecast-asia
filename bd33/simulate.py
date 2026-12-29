"""Generate all 12 controls. Write every row before evaluating the stop rule."""

import argparse
import csv
import sys

from denguecast.bd33_synthetic import experiment, verify_grid

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    rows = experiment(workers=parser.parse_args().workers)
    out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    for row in rows:
        out.writerow({k: f"{v:.12f}" if isinstance(v, float) else v for k, v in row.items()})
    sys.stdout.flush()
    verify_grid(rows)
