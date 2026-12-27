# Protocol v2 · Stage 3 review package

**Historical review copy · Superseded by the [author approval and Stage 4 record](STAGE_4.md) on 28 December 2026.** The 2026 test is sealed. No case outcomes were opened during this revision. No model fitting, evaluation, external registration or email transmission took place.

[Download the 11-page PDF](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/protocol-v2/docs/PROTOCOL.pdf) · [Read online](../PROTOCOL.md) · [Forecast calendar](../forecast_origins.csv) · [Agency emails](../DATA_REQUESTS.md) · [Original v1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v1)

## Changes from v1 to v2

| Decision | Protocol v1 | Protocol v2 for review |
| --- | --- | --- |
| Validation | 2023, 2024 and Jan–Sep 2025 | Full 2023 and 2024 only. Equal fold weights. Selection closes 31 March 2025. |
| Recalibration | Jan–Sep 2026 | Full 2025. Use only mature 2025 pairs at each issue. The last labels mature 31 March 2026. |
| Primary test | 2027 | Full 2026, retrospective and locked. Outcomes already existed at registration but were never assembled or scored. |
| Prospective tracking | No separate stream | 2027 is secondary. Count archived forecasts issued by their deadlines. No backfill. |
| Base fits | September caps through 2025 | July 2022, 2023 and 2024 caps with October label cutoffs. The final candidates stay fixed. |
| Timing | Gaps in two years | All target months retained. Wait 90 days for labels. Store predictions independently of selection. |
| Calendar | 1,152 combinations | 1,280 combinations with issue, fit, selection, adjustment and maturity dates. |
| Bangladesh | History rule stated | Both folds need three prior matching seasons. History starting in 2022 fails both. Keep exploratory or adopt Malaysia-only scope. |
| Data clearance | Conditional country units | Require evidence of source, definition, delay and reuse for every participating country before fitting. No models in Stage 4. |
| Uncertainty | Three-fold season bootstrap | Paired blocks within each year, eight weeks or two months. No season-level inference from two years. |
| Access | 2027 locked | 2026 protected separately. Its release cannot open mixed files or the prospective stream. |
| Agency requests | Drafts with blanks | Two unsent institutional emails request development records through 2025 and metadata only thereafter. |

## Two decisions that affect the study

**Early forecasts.** An eight-week forecast for 3 January 2026 would have been issued on 8 November 2025. Its latest eligible recalibration target is 9 August 2025 under the 90-day rule. All of 2025 remains eligible as the labels mature. The final adjustment cannot be used on earlier forecasts.

**Bangladesh.** With verified consecutive history starting in 2020, the two validation years have three and four earlier matching observations. Starting in 2022 gives only one and two. Both folds then fail. Even with sufficient calendar history, the data and release checks must pass. See the [eligibility table](../PROTOCOL.md#4-country-evidence-and-eligibility).

## Checkpoint

| Requirement | Status | Evidence |
| --- | --- | --- |
| Revised splits and fit cutoffs | PASS · design | All 1,280 combinations reproduce from configuration. Earlier issue dates never release a test target. |
| Three prior seasons | PASS · design | Both history scenarios are tabulated. Actual series verification is pending. |
| Country clearance | BLOCKED by design | Source, case definition, delay and permission remain unverified for each country. Stage 4 cannot fit models even if those fields change. |
| Agency correspondence | READY · unsent | Two requests with routing contacts. Only development data through 2025 are requested. Later counts are explicitly excluded. |
| Local quality checks | PASS | 91 tests passed. Ruff, formatting, calendar regeneration, PDF rendering and document checks passed. |
| Approval and outcome access | PENDING · locked | Author review is outstanding. Prospective scoring cannot use the retrospective release. |

## Changed files

| Purpose | Files |
| --- | --- |
| Plan and schedule | [PROTOCOL.md](../PROTOCOL.md), [PROTOCOL.pdf](../PROTOCOL.pdf), [forecast_origins.csv](../forecast_origins.csv), [project.yaml](../../config/project.yaml), [origins.py](../../src/denguecast/origins.py) |
| Country and access controls | [Malaysia](../../config/malaysia.yaml), [Bangladesh](../../config/bangladesh.yaml), [eligibility](../../src/denguecast/eligibility.py), [holdout](../../src/denguecast/holdout.py), [network](../../src/denguecast/ingest/access.py), [archives](../../src/denguecast/ingest/inventory.py), [probe preflight](../../src/denguecast/ingest/probe.py) |
| Verification | [Protocol tests](../../tests/test_protocol.py), [gate tests](../../tests/test_eligibility.py), [project tests](../../tests/test_project.py), [probe fixtures](../../tests/test_probes.py), [snapshot workflow](../../.github/workflows/tests.yml) |
| Research record | [Decision log](../DECISIONS.md), [rules](../DECISION_RULES.md), [progress](../PROGRESS.md), [emails](../DATA_REQUESTS.md), [historical probe limits](../evidence/README.md), [v1 review](STAGE_3.md), [overview](../../README.md) and this package |

## Open questions and recommendations

| Question | Recommendation |
| --- | --- |
| How can the complete 2025 adjustment year be retained without future information? | Use the per-issue cutoff in Section 3 for interval and transfer adjustments. Retain the unadjusted ensemble as primary. |
| Can Bangladesh support confirmatory validation? | Keep it exploratory unless DGHS verifies adequate matching history for both folds. If unusable, record a Malaysia-only decision. Never substitute 2025 or 2026 for validation. |
| When can the full retrospective test be evaluated? | Only after a separate, explicit release and mature labels. The last 2026 monthly target reaches day 90 on 31 March 2027. |
| What would approval allow next? | Only data acquisition, checks and pipeline development. Keep 2026 counts sealed and do not fit models. |
