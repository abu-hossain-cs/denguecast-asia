# Stage 3 review · Forecast protocol

**Decision requested · Approve the design or send corrections.** The protocol snapshot fixes the proposed analysis, subject to author review. Approval would permit work on the data pipeline. It would grant no permission to fit an unverified series or open the final test.

[Open the seven-page PDF](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/main/docs/PROTOCOL.pdf) · [Read the protocol online](../PROTOCOL.md) · [Inspect every forecast date](../forecast_origins.csv)

## What changed

The primary comparison uses the ensemble’s mean weighted interval score relative to seasonal naive over matching Malaysian state-week forecasts. Weather is also compared with case history alone. The proposed international comparison uses verified calendar-month counts in both directions. Dates and definitions must match. An earlier case report cannot be counted as available until it was released.

| Checkpoint | Status | Evidence |
| --- | --- | --- |
| Protocol and analysis plan | PASS · technical | Four research questions, five explanation questions, outcome and reporting rules, grids, ensemble, calibration, transfer, sensitivities and fixed example selection. |
| Forecast calendar | PASS | 704 validation, 192 calibration and 256 locked combinations. These are design limits before multiplying by eligible areas. No observed sample size is claimed. |
| Locked test | PASS · locked | Target end dates from 1 January to 31 December 2027. A pre-2027 issue date cannot release a 2027 label. Fitting and tuning end before calibration. |
| Guard and local quality checks | PASS | 62 tests passed with Ruff and formatting checks. Synthetic callbacks verify that protected partitions are blocked before the loader runs. The actual release flag was never enabled. |
| Version record | Verify on GitHub | [protocol-v1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v1) identifies the submitted plan after the [Tests workflow](https://github.com/abu-hossain-cs/denguecast-asia/actions/workflows/tests.yml) succeeds. The tag conveys no author endorsement. |
| Author sign-off | PENDING | The protocol remains unapproved. The release guard stays closed. Any scientific amendment must be dated, explained and versioned before outcome access. |

## Decisions for review

| Open question | Recommended answer and consequence |
| --- | --- |
| Which test year is defensible? | Reserve 2027 because the source review inspected material through 2026. This protects an unseen outcome period. Full-year evaluation must wait for complete and sufficiently mature reports. Some early forecast issue dates have already passed, so historical replay must be identified. |
| How should the countries be compared? | Keep Malaysia at 1, 2, 4 and 8 weeks. Use 1 and 2 calendar months only for compatible monthly tasks. Require DGHS verification. Do not split weekly totals, pool admission and notification targets or relabel the paper yet. |
| What if release histories or earlier seasons are missing? | Report the unevaluable folds. Treat assumed delays as sensitivity analyses only. If the planned primary comparison is unsupported, revise the design before opening the test. |
| Should the protocol or the test be released now? | Approve the protocol for data engineering if the proposed choices are acceptable. Keep the test locked. Upload the approved PDF and calendar to [OSF](https://osf.io/) to time-stamp the plan and record the registration link. No registration has been claimed. |

## File guide

| Role | Changed files |
| --- | --- |
| Design | [PROTOCOL.md](../PROTOCOL.md), [PROTOCOL.pdf](../PROTOCOL.pdf), [forecast_origins.csv](../forecast_origins.csv), [project.yaml](../../config/project.yaml) |
| Calendar and access controls | [origins.py](../../src/denguecast/origins.py), [holdout.py](../../src/denguecast/holdout.py), [access.py](../../src/denguecast/ingest/access.py), [inventory.py](../../src/denguecast/ingest/inventory.py), [structure.py](../../src/denguecast/ingest/structure.py) |
| Verification | [Protocol tests](../../tests/test_protocol.py), [settings tests](../../tests/test_project.py), [source tests](../../tests/test_probes.py), [one-time snapshot after checks](../../.github/workflows/tests.yml) |
| Project record | [Overview](../../README.md), [progress](../PROGRESS.md), [decisions](../DECISIONS.md) and this review |

## What remains outside this checkpoint

The [country approvals](../DATA_FEASIBILITY.md) cover verification only. Malaysia still needs a comparable state-week series and Bangladesh needs DGHS confirmation. ERA5 access was not verified. No agency was contacted, no outcome data were fitted or scored and no warnings were published. The guard applies to project readers, not arbitrary filesystem access. The future evaluation runner must enforce one logged run and the later leakage tests before any release.
