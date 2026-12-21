# Stage 0 checkpoint

**Snapshot dated 21 December 2026.** Local checks passed. The hosted checkpoint
remains open because a GitHub Actions run has not been observed.

| Required check | Status | Evidence |
| --- | --- | --- |
| Project setup and locked dependency installation | PASS | Python 3.12.16 and uv 0.13.15. Both `uv sync` and `uv sync --locked` succeeded. |
| Ruff | PASS | Lint and format checks succeeded. |
| pytest | PASS | 8 tests passed. These cover imports, design settings, country placeholders and the disclaimer. |
| Green GitHub Actions run for this revision | FAIL | Awaiting the first successful hosted run for the project setup. |

The last row records a missing confirmation. It does not describe a failed test on a GitHub runner.

## Local evidence

```text
$ uv run --locked ruff check .
All checks passed!
$ uv run --locked ruff format --check .
14 files already formatted
$ uv run --locked pytest -q
........                                                                 [100%]
8 passed in 0.04s
```

Pre-commit ran the three local hooks successfully. Actionlint 1.7.12 accepted
the workflow. The source distribution and wheel built successfully. The citation
stub passed the CFF 1.2.0 schema check. Quarto 1.11.9 rendered the status page
with the required disclaimer. Local checks covered phone and laptop viewport sizes. None of these checks requires real surveillance data.

## What remains

1. Check the [Tests workflow](https://github.com/abu-hossain-cs/denguecast-asia/actions/workflows/tests.yml) for the setup commit.
2. Match the Tests run to the push using the head commit SHA and confirm success.
   Save the run URL, SHA and date in the next progress entry. The [README](../README.md)
   explains how to look up the local commit.
3. After this checkpoint passes, start Stage 1 in a new session. Verify sources for
   each country and obtain the researcher's decision on the units of analysis.

No sources have been probed or downloaded. No model has been fitted. The held-out
period is unset and no test observations have been read. The access guard and
feature leakage tests belong to Stages 3 and 5, respectively.
