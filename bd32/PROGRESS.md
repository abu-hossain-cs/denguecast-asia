# Protocol-v3.2 • 29 December 2026

The author’s [conditional approval](DECISIONS.md) covers the limited amendment in [protocol-v3.2](PROTOCOL-v3.2.md) with all checks passing. This supersedes the earlier working draft without changing it. The protocol is unregistered. The health prototype remains private. The full Haque article is still unread. [The notebook evidence](HAQUE.md) narrows the proposed contribution.

## Development is waiting for the author’s 100-row check

The unfilled copy exported exactly 100 matching keys and 100 pending decisions. No completed author export was supplied. The earlier automated comparison is insufficient. A pending review conveys no disagreement rate. Do not load observed inputs for development until this is resolved. Run the private preflight from the repository root with `uv run --locked python bd32/check_review.py /private/path/District-review.csv`. Keep the file outside the repository. The tool checks the frozen manifest, IDs, district, date and decisions. It cannot authenticate the reviewer, so verify that the completed export came from the author. Unclear or pending decisions require resolution. Treat final Disagree as a confirmed disagreement. Stop at two or more. For zero or one, document any resolution and proceed subject to the unchanged source checks.

| Stage | State | Estimate and interval |
|---|---|---|
| 2024 development | Weather rule waiting for the independent check | Unavailable |
| 2025 development | Out-of-time base predictions, all references, reliability, withholding and explanations waiting | Unavailable |
| 2025 development | Error-warning fits and freeze waiting | Unavailable |
| Later comparison | Sealed. No access or inference | Unavailable |

On resumption verify the exact input manifests and use only the 2022–25 partition. Apply §§2–8. Report matched and lost support, failures, negative results and supported confidence intervals. Do not score the 2025 warning models on their own fits as a later evaluation. The production of real estimates is a separate gated run. No real model was fitted in this amendment. No deviation from the amended scientific plan was identified. The remaining limits include incomplete release histories, unresolved zero-week validity and a short calendar.

The only new numerical analysis is the [synthetic control experiment](SIMULATION.md). The private website checks and build identifiers are [recorded separately](PRIVATE_SITE.md). Run `uv sync --locked`, `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, `uv run --locked pytest -q`, `sha256sum -c docs/FINGERPRINTS.sha256` and `sha256sum -c bd32/SHA256SUMS`. The version-specific manifest excludes itself. Confirm the exact revision and tag before sharing references. No OSF registration, website publication, submission or later-window access occurred. Registration alone cannot release reserved outcomes.
