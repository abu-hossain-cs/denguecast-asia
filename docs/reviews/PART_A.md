# DengueCast Asia · Part A review

**28 December 2026 · Synthetic software checks passed · Both official data gates closed**

[Private dashboard preview](https://denguecast-asia-lab.hello-gpt-student.chatgpt.site) · [Manuscript.pdf](../../paper/Manuscript.pdf) · [Editable draft](../../paper/sections/) · [EPIFORGE.md](../../paper/EPIFORGE.md) · [Verification record](../evidence/part_a.json)

The project has tested the forecasting workflow on fictional observations through 2025. The real weather archive is separate. No real cases were used for modelling. No 2026 or later case counts were acquired, opened or scored. No operational forecasts, DOI, submission or external registration were issued. The clinical and scientific value of the models is unknown.

## What was built

| Stage | Deliverable and changed files | Checkpoint |
| --- | --- | --- |
| 4 | [Boundaries, annual weights, regional ERA5 and source audit](../../data/geography/README.md), [ingestion](../../src/denguecast/ingest) and [aggregation](../../src/denguecast/process/regional.py) | Both historical weather panels complete. Issue-time availability unverified. |
| 5 | [As-of features](../../src/denguecast/features/asof.py) and [leakage tests](../../tests/test_asof.py) | Tested publication dates, lag windows, revisions, population dates and matched seasons. |
| 6 | [Scores and resampling](../../src/denguecast/evaluate/scores.py), [rolling windows and three baselines](../../src/denguecast/evaluate/rolling.py) | WIS, coverage, widths, Brier score, reliability, alerts, episodes and paired uncertainty tested. |
| 7 | [Model implementations, full grid and calibration](../../src/denguecast/models) | Negative binomial GLM, R distributed lag GAM, LightGBM, matched no-weather models, equal-weight ensemble and interval correction exercised. |
| 8 | [Static dashboard](../../site/demo) and [export checks](../../tests/test_demo.py) | Five views verified in a browser. All share the DEMO - SYNTHETIC DATA banner. The weekly job is disabled. |
| 10 | [Transfer](../../src/denguecast/evaluate/transfer.py) | Both directions at one and two months, local training, as-of local adaptation and a six-area fallback exercise. |
| 11 | [Interpretation](../../src/denguecast/explain), [sensitivity](../../src/denguecast/evaluate/stress.py) and [run audit](../../src/denguecast/evaluate/receipt.py) | Synthetic checks only. No release or replay of the locked year. |
| 12 | [Draft and build instructions](../../paper/README.md) | 12 pages with 26 references and a 19-item checklist. Abstract, Results, Discussion and Conclusion are explicitly blank. |

## Verification

**157 local tests passed.** Ruff lint, formatting and all pre-commit hooks passed. The [GitHub checks](https://github.com/abu-hossain-cs/denguecast-asia/actions/workflows/tests.yml) run on each push. The slower R and Python grid, transfer, attribution and sensitivity runs were executed separately from the hosted unit suite. [Reproduction instructions](../SYNTHETIC_RUN.md) describe both.

- The separate ingestion fixture reproduced all 914 fictional area-periods. The full development run covered eight tasks, two validation years and one recalibration year. It generated 44 candidate configurations per task-year. All 1,056 candidate arrays and 264 selected or reference arrays had 23 finite, ordered, nonnegative quantiles per row.
- The [bank audit](../../src/denguecast/evaluate/bank_audit.py) recomputes 72 baselines, 40 family selections, 48 matched weather ablations and 24 ensembles. The final check repeats all eight deployment choices on 2023–24 only and tests 2,000 paired date resamples for the joint weekly comparison. All 512 planned adjustment dates agreed with the calendar using only synthetic 2025 vectors. Later years supplied dates only.
- The stress runner completed 96 task-year checks. The diagnostics covered TreeSHAP for the median, accumulated local effects, lag rankings, cross-country and seasonal stability, block perturbations, shuffled labels and six fixed-threshold probability explanations. Additivity checks passed. Only missed events met the example selection rule in the two designated panels. True alerts and false alarms were not substituted.
- The static dashboard export matched the independently checked JSON byte for byte. It uses twelve fictional areas and fixed September 2024 issue dates. Try changing country, time unit and lead, then choose an area and inspect Drivers and Track record. The site carries no surveillance feed.

A clean rerun reproduced all eight task audit digests, the transfer, sensitivity and explanation digests and the website data digest from the [earlier verification record](https://github.com/abu-hossain-cs/denguecast-asia/blob/5baf44d96bbf449c8a254d76fa8c2b455079384a/docs/evidence/part_a.json). The new record updates the run revision and adds the reconstruction counts. These are software checks. They provide no evidence of forecast skill or public health benefit.

## Climate evidence and remaining limitations

| Archive | Coverage through December 2025 | Complete summaries |
| --- | --- | ---: |
| Malaysia | 16 first-level units from 2014 | 10,000 weekly and 2,304 monthly |
| Bangladesh | 8 divisions from 2020 | 576 monthly |

The [repeated GitHub configuration check](https://github.com/abu-hossain-cs/denguecast-asia/actions/runs/52146125540/job/161781764334) found no CDS credential. The authorised Open-Meteo fallback used 237 ERA5 objects. A fresh download using the saved weights reproduced all 456 regional archive records, both climate panels and the quality report byte for byte. That confirms reproducibility for these source versions.

The [288 pilot API comparisons](../../data/geography/comparison.csv) and [bulk archive comparison](../../data/geography/bulk_comparison.csv) cover temperature, dew point and rain against the public Google ARCO replica of CDS-origin ERA5. The latter matched 95,760 grid values and 864 population-weighted area values over the same 12 UTC hours in 2020, 2023 and 2025. These are checks of two delivery methods for the same underlying reanalysis. No direct authenticated CDS download or independent ground validation is claimed. The comparison sample cannot certify equivalence over the entire archive. No key is required to use this fallback.

The maps remain provisional until official reporting areas can be reconciled. The annual population outside the masks ranged from 0.102% to 0.515% in Malaysia and 1.862% to 1.871% in Bangladesh. The 2014 population product differs. Small dew-point excesses affected 9,586 grid hours across the two rectangles. Only derived humidity was capped. The sensitivity run used a fictional alternative weather field. It does not validate ERA5-Land.

**Recommended availability rule, pending review.** Require an immutable record of each version and use the later of seven local days after period end and the day after verified release of the last required hour. Withhold any window without dated evidence. The final weather archive cannot establish what was available at a historical issue. No new scientific rule has been adopted.

## Bangladesh history affects the first validation fold

**A complete January 2020 start alone is insufficient for the 2023 seasonal baseline.** Although a 2023 target can have three earlier matching months, the training period ends in July 2022. With records only from 2020, no earlier training target can have three prior matching months. The approved method needs 30 training errors per lead. A complete 2019 start across eight divisions would provide at most 56 for the first fold. Gaps or late reports could reduce that number. These are [calendar scenarios](../DATA_FEASIBILITY.md#calendar-feasibility-update--28-december-2026), without official coverage evidence.

The DGHS email now requests earlier history where available. No protocol amendment, reduced minimum or automatic country exclusion was made. If the supplied history fails, retain unsupported work as exploratory and proceed with the authorised Malaysia-only main analysis once Malaysia clears its own checks.

## Decisions, protections and next action

The [decision log](../DECISIONS.md) and [resume record](../PROGRESS.md) record routine choices. A tree split rounding issue was addressed by checking predictions on recoded split ranks. The selection tie order now favours the distributed lag model, then the ensemble. All saved choices remained unchanged. Only one setting at one month was used for the within-Malaysia fallback smoke test. The international exercise used the full tree grid.

The original [v1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v1) and [v2](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) tags are unchanged. The real-data configuration remains at Stage 4. Both countries have zero of four verified evidence fields. As each delivery arrives, check it separately. If Bangladesh fails the required history or data checks, document the authorised Malaysia-only fallback without relaxing the three-season rule. No country exclusion has been inferred from missing records alone.

Once the participating country gates and issue-time checks pass, proceed with real cleaning, EDA, full 2023–24 validation, selection, full 2025 recalibration and a separate freeze. The 31 July 2024 base training ceiling remains fixed. Opening the retrospective test still requires the exact instruction **UNLOCK TEST**, verified mature releases and the remaining protocol safeguards. No prospective issue or publication is authorised.

## What the author needs to supply or do

1. Use the [two prepared agency emails](../DATA_REQUESTS.md) to obtain aggregate Malaysian state-week records for 2014–25 if available, with the official week and territory keys, and DGHS division-month records for 2020–25 plus 2019 and earlier comparable months where available. Request matching native monthly Malaysian counts or complete daily records for transfer. Keep 2026 and later counts entirely separate. Provide only private, dated extracts ending in 2025 or earlier.
2. Include each custodian’s written evidence of the source and version, case definition and geography, reporting delay and revisions, and reuse conditions. Include any institutional requirements. No raw delivery belongs in this public repository.
3. Submit OSF personally using the [registration guide](../OSF_REGISTRATION.md). The manuscript marks unconfirmed declarations and pending author verification explicitly.

No key should be sent in chat. No additional stage approval is required to continue the authorised work once the evidence is available.
