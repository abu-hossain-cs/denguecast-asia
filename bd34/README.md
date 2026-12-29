# Bangladesh • Protocol v3.4

**Approved 30 December 2026.** [Protocol](PROTOCOL-v3.4.md) · [Decision and correction](DECISIONS.md) · [Progress](PROGRESS.md) · [OSF text](OSF.md) · [Methods and limitations](Manuscript.md) · [Reporting shells](Results_shells.md)

| Requirement | v3.3 | v3.4 |
|---|---|---|
| Review evidence | Personal inspection required for every sampled row | [Claude’s visual check](evidence/ai_check.json) of 100 and a [separate personal check](evidence/author_check.json) of 20 purposive rows listed by Claude after the AI check |
| Stop rule | Two or more confirmed disagreements | Unchanged. Stop on two or more distinct confirmed disagreements. Hold unresolved or malformed records. |
| Analysis | Frozen v3.3 plan | Unchanged, including all release conditions |

This is a correction of reviewer attribution and a gate amendment. The 20 personal checks overlap the original 100. The subset was nonrandom. These checks do not establish a population error rate.

Run from the repository root using Python 3.12 and the locked environment. Keep both original records private.

```sh
uv sync --locked
uv run --locked python bd34/review_status.py /private/District-review-AI-check.csv /private/District-review-Author-20.csv
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
sha256sum -c bd34/SHA256SUMS
```

The [v3.3 synthetic checks](../bd33/SIMULATION.md) stay in force. Their results cannot stand in for observed-data development.

## Development completed before registration

On 30 December 2026 the author clarified that Claude listed the 20 rows for personal checking. The dated erratum preserves the original tag. The supplied 2022–25 ZIP passed the intake checks. The 2024 development comparison selected history alone. The 2025 out-of-time forecasts, reliability summaries, withholding diagnostics, explanations and warning fits have been saved privately. The [run guide](run/README.md) documents the numerical implementation and resume command. No live forecast is available. The reserved period remains sealed.
