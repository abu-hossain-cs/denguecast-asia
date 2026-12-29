"""Run with single-threaded BLAS to reproduce the synthetic operating checks."""

import csv
import sys

from denguecast.bd32_synthetic import experiment

if __name__ == "__main__":
    rows = experiment()
    out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    for row in rows:
        out.writerow({k: f"{v:.10f}" if isinstance(v, float) else v for k, v in row.items()})
    # Synthetic implementation checks, never used for selecting a real specification.
    null, _, signal, _ = rows
    assert null["mc_low"] > -0.0005 and null["mc_high"] < 0.0005
    assert signal["mc_high"] < 0
