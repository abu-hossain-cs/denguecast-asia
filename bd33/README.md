# Bangladesh • Protocol v3.3

**Conditional approval recorded on 30 December 2026.** The [protocol](PROTOCOL-v3.3.md) is unregistered. Read the [approval record](DECISIONS.md) and [development status](PROGRESS.md) separately. A successful simulation cannot validate a source file.

## Change from [v3.2](../bd32/PROTOCOL-v3.2.md)

| Component | v3.2 | v3.3 |
|---|---|---|
| The one scientific amendment | MH adds the raw partially pooled local wrong-decision rate r to M0. | MH adds H = logit(c(r)) − logit(c(m)). Here c clips each rate separately to [0.001, 0.999]. The peer rate m excludes the focal district. Pair the rates at the same cutoff and use the corresponding frozen pair later. |
| Reporting | Raw-r addition is the RQ2 contrast. | Report the raw-r addition as a sensitivity only. Keep the direct comparison of r to m secondary. The new MH minus M0 comparison occupies the same Holm slot. |
| Implementation checks | Original synthetic null and strong district signal | Cross four seasonal amplitudes with three district signal levels. Report all contrasts, including the raw sensitivity. Reconcile entering rows and wrong decisions by block and lead. |
| Interpretation | One year for developing the error predictors | Early blocks have no usable history. One development year cannot fully separate district effects from seasonal effects. |

M0, four-Friday blocks, maturity, shrinkage, estimation, weights, RQ1, RQ3, time splits, weather rule, event definitions, inference, withholding and the Holm family are preserved. No new primary analysis is added. The full [Methods](Manuscript.md), [registration fields](OSF.md) and [empty reporting tables](Results_shells.md) use the amended term.

## Reproduce the checks

Use the locked environment from the repository root. These commands use generated examples and the issue calendar.

```sh
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
sha256sum -c bd33/SHA256SUMS
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run --locked python bd33/simulate.py --workers 4 > seasonal-rerun.csv
uv run --locked python bd33/block_calendar.py > calendar-rerun.csv
```

See the [fixed simulation plan](CONTROL_PLAN.md), [paired results](SIMULATION.md), [machine-readable checks](evidence/seasonal.csv) and [calendar bounds](evidence/block_calendar.csv). The 44 calendar records have empty observed fields. The [history implementation](../src/denguecast/bd33.py) calls the frozen v3.2 estimation code. The [controls](../src/denguecast/bd33_synthetic.py) use fictional draws only. The [regression checks](../tests/test_bd33.py) cover the transformation, frozen application, the schedule, the source gate and matched controls.

Run `uv run --locked python bd33/review_status.py /private/path/District-review.csv` only on the author's actual export outside this repository. No private source file is part of the snapshot.
