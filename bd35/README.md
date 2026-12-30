# Bangladesh district alert reliability · protocol v3.5

**Unregistered. Reserved evaluation sealed. No live forecast.** See the [protocol](PROTOCOL-v3.5.md), [changes](CHANGES.md), [development results](DEVELOPMENT.md), [simulation](SIMULATION.md), [manuscript](Manuscript.md), [reserved result shells](Results_shells.md), [OSF text](OSF.md), [author items](AUTHOR_ONLY.md) and [progress](PROGRESS.md).

## Reproduce the checks

Run from the tagged repository root. Use the locked dependencies and a private path outside the checkout. The examples below use /private/bd35. Restrict that directory to its owner. Unpack the protected BD34_analysis_checkpoint.zip so the directory contains run/complete.json and run/development_2024.parquet and run/development_2025.parquet. Put the v3.5 review package’s derived directory alongside run. The review ZIP intentionally omits the large input checkpoint. No original source file is needed for a replay.

```sh
uv sync --locked
sha256sum -c bd35/SHA256SUMS
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
uv run --locked python bd35/evaluate.py --mode dry-run --root /private/bd35
```

Dry mode reads only named files under the bounded checkpoint and derived results. It uses the actual 2024 history and substitutes 2025 as the evaluation year, with the stored predictions. It verifies the frozen warning file, 140 score rows and the separate rank, withholding, alert and monthly tables. Outputs go to a fresh dry-run directory. No forecast is fitted. Warning discrimination, later Brier and the four-way Holm calculation are exercised separately using synthetic fixtures. Applying 2025-fitted error models to their own outcomes would be invalid as later evidence.

For independent replication only, use new destinations. These steps fit warning regressions and synthetic controls only. Use a single BLAS thread for numerical reproducibility. The synthetic plan and full results are in [CONTROL_PLAN.md](CONTROL_PLAN.md) and [evidence/seasonal.csv](evidence/seasonal.csv).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
uv run --locked python bd35/synthetic.py /private/bd35/replication.csv
uv run --locked python bd35/development.py /private/bd35/run /private/bd35/replicated
uv run --locked python bd35/reconcile.py /private/bd35
```

The last command cross-checks the supplied derived folder using a second implementation. The code and lockfile are covered by the [checksums](SHA256SUMS). The expected SHA-256 of run/complete.json is 50b30a48d4bcc549c18f260efb47d945e79e7386af168f3e8861ee7637093459. That of derived/frozen_warnings.json is 546205e66188fe4db2ab1640b8dc013669dae9a035ef0ea14b05b18776d801d1. Each derived file is covered by derived/receipt.json.

## Single later command, sealed

```sh
uv run --locked python bd35/evaluate.py --mode reserved --root /private/bd35
```

Do not create permission records from this document. The offline guard checks for two separate small JSON records in the private root. The first, registration.json, must contain protocol set to protocol-v3.5, the tagged 40-character revision, registration_url pointing to the actual permanent HTTPS OSF registration, registered_at with time zone, registration_verified and independent_review_complete both true. A reviewer must check the registration and review evidence. The separate author_release.json must bind the same protocol, revision and registration_url, contain the exact full author message specified in §3 and a strictly subsequent author_message_at with time zone. Store the exact words under author_message. The clock cannot be in the future. The gate checks local evidence, ordering, revision and clean analysis paths. It cannot authenticate the sender or independently verify a web page.

After both requirements and only after explicit release, the command expects the exact pinned original dengue_district_daily.csv in that same private directory. It has no downloader. It validates the pinned hash, the development prefix and the calendar, performs the scheduled annual refresh for the reserved period using only the training prefix, applies the frozen warning and withholding rules and writes private reserved-analysis outputs and a completion manifest. It refuses to overwrite an existing run. Preserve an incomplete directory for audit. No website or submission action exists in this command. The original release is incomplete. Unsupported comparisons remain missing, and the workflow must never extend the study period or silently substitute a source. The reviewed historical division exceptions do not certify later audit coverage.
