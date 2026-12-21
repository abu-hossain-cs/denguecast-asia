# Stage 0 checkpoint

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

## GitHub Actions output

```text
$ uv run --locked ruff check .
All checks passed!
$ uv run --locked ruff format --check .
14 files already formatted
$ uv run --locked pytest -q
8 passed in 0.07s
```

## Local verification

Pre-commit passed all three hooks. Actionlint 1.7.12 accepted the workflow.
The source distribution and wheel built successfully. The software citation
stub passed the CFF 1.2.0 schema check. Quarto 1.11.9 rendered the status page
with its disclaimer. The page was inspected at phone and laptop viewport sizes.

## Next session

Stage 1 will check the availability, time coverage, geography, case definitions,
reporting delays and licensing of possible sources in both countries. The
researcher must approve the spatial units and time steps after reviewing the evidence.

No source has been verified or downloaded for the study. No model has been fitted.
The held-out period is unset and no test observations have been read. The data
access guard and feature leakage tests belong to Stages 3 and 5, respectively.
