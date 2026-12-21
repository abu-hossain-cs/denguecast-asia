# Stage 1 · Data feasibility

**21 December 2026 · CONDITIONAL GO for further source verification**

Both units received conditional researcher approval on 21 December 2026.
Malaysia remains state–week. Bangladesh uses division–month for verification.
The detailed [country decisions](DATA_FEASIBILITY.md) distinguish the planned
study units from the observations actually available.

| Stage 1 checkpoint | Status | Evidence |
| --- | --- | --- |
| Every source has a file, checksum or access record | PASS | [Manifest](../data/raw/manifest.csv) covers 17 country-specific candidates including failures and prerequisite checks. |
| Written decisions for both countries | PASS | Both are conditional. See [data feasibility](DATA_FEASIBILITY.md) and [field definitions](DATA_DICTIONARY.md). |
| Researcher approved both spatial units and time steps | PASS with conditions | Recorded for verification in [Malaysia](../config/malaysia.yaml) and [Bangladesh](../config/bangladesh.yaml). Approval does not extend to fitting models or changing the title. |

## Open checks

| Check | Outcome | Next action |
| --- | --- | --- |
| Authenticated ERA5 sample | FAIL · blocked before submission | No CDS key available. See the [two requests](evidence/cds_requests.json) and [retry instructions](evidence/README.md). |
| Malaysia case panel | UNVERIFIED | Seek aggregate release histories for at least five comparable seasons. Confirm terms and audit any PDF extraction. |
| Bangladesh case panel | UNVERIFIED | Reconcile the monthly workbook with DGHS admissions and resolve the source discrepancies. |
| Reporting delays and denominator vintages | UNVERIFIED | Confirm when each observation first became available, population boundaries and changes over time. |

[Request templates](DATA_REQUESTS.md) are prepared. No messages were sent.
No study outcomes were modelled or scored. No held-out period was selected
or opened. The experiment log remains empty. Leakage checks belong to the
later feature stage. The repository's one-stage-per-session rule still applies.

## Local verification

```text
$ uv run --locked ruff check .
All checks passed!
$ uv run --locked pytest -q
...........................                                              [100%]
27 passed in 0.17s
$ uv run --locked --group probe python -m denguecast.ingest.probe --recheck 20261221
Rechecked local files. Recorded access outcomes: {'HTTP_ERROR': 9, 'OK': 50, 'BLOCKED_NO_CDS_KEY': 2}
```

The offline recheck verified the digests and sizes of all successfully
downloaded files. See the [reviewed structural inventory](evidence/structure.json)
and [reproduction notes](evidence/README.md). The [Tests workflow](https://github.com/abu-hossain-cs/denguecast-asia/actions/workflows/tests.yml)
runs the code checks without fetching research data.

---

## Prior checkpoint · Stage 0

**PASS · 21 December 2026**

The research repository is ready for a separate data feasibility review. The
first [GitHub Actions run](https://github.com/abu-hossain-cs/denguecast-asia/actions/runs/50717905222)
validated [setup commit 0768543](https://github.com/abu-hossain-cs/denguecast-asia/commit/0768543006114458b1091bca86c50e3606797635)
on `main`.

| Required check | Status | Evidence |
| --- | --- | --- |
| Project setup and locked dependency installation | PASS | Python 3.12.16. Both `uv sync` and `uv sync --locked` succeeded locally. GitHub installed the locked environment. |
| Ruff | PASS | Lint and format checks succeeded locally and on GitHub. |
| pytest | PASS | 8 tests passed in both environments. They cover imports, study settings, country placeholders and the research disclaimer. |
| GitHub Actions on push | PASS | [Tests, run 1](https://github.com/abu-hossain-cs/denguecast-asia/actions/runs/50717905222/job/156503203032) completed successfully. |

### GitHub Actions output

```text
$ uv run --locked ruff check .
All checks passed!
$ uv run --locked ruff format --check .
14 files already formatted
$ uv run --locked pytest -q
8 passed in 0.07s
```

### Local verification

Pre-commit passed all three hooks. Actionlint 1.7.12 accepted the workflow.
The source distribution and wheel built successfully. The software citation
stub passed the CFF 1.2.0 schema check. Quarto 1.11.9 rendered the status page
with its disclaimer. The page was inspected at phone and laptop viewport sizes.
