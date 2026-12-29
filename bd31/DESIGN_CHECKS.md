# Feasibility evidence • 29 December 2026

The data here were used to design the endpoint. They cannot demonstrate forecasting skill. We checked only reported hospital admissions for 2022–25 in the [pinned public release](https://doi.org/10.17632/xmkrm5mpjt.1), attributed to Durjoy Saha and Protiti Sahajee Prachi under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptations include calendar aggregation, combining the city and remaining Dhaka hospitals once, and tabulating support. District means the reporting hospital's district. No real model or baseline was fitted, scored or selected.

## What changed

Among 64 districts, the floor-adjusted P90 for the combined reference exceeded its 2022-only value in 62. The comparison is consistent with the concern about the impact of the 2023 season. It cannot identify the reason for every change. The former P90 rule leaves only three districts with three events and three non-events for each 2025 lead. P75 captures workload relative to the district's own history. The floor prevents thresholds below four. The P75 threshold equals four in 12 districts. Surge measures a different question about abrupt change.

The [1,536-row table](evidence/support.csv) gives one row per district, issue window, lead and event definition. It is paired on target completeness and availability of the four required weekly lags. It does not first drop rows with an unavailable seasonal comparator. Extra columns show common support when that comparator is required. Thresholds are strict for P75 and P90. The surge threshold varies with the issue. A district-week predicted at multiple leads appears in each lead's analysis. Do not sum leads as unique observations.

For 2024 use 43 Friday origins from 5 January to 25 October. For 2025 use 44 from 3 January to 31 October. No missing calendar week is replaced. With the historical timing proxy, matched sizes for the four leads are 35/34/34/34 and 34/33/33/33. Earlier volume support applies to 2025 only. The clock is a reconstruction. A lack of timestamps limits any claim of actual availability.

| Definition | 2024 districts with ≥8 of each, leads 1–4 | 2025 districts with ≥8 of each | Potentially eligible at any / all leads in 2025 |
|---|---|---|---|
| Busy week P75 | 16 / 24 / 31 / 36 | 22 / 20 / 20 / 25 | 26 / 19 |
| P90 | 1 / 2 / 2 / 2 | 2 / 1 / 1 / 1 | 2 / 1 |
| Surge | 9 / 14 / 14 / 17 | 14 / 14 / 18 / 27 | 28 / 9 |

The last column also requires 25 rows and the historical volume screen. See [joint counts](evidence/joint.csv). These are ceilings before alert and performance checks. Fewer than 30 qualify even once under P75. No letter grade is issued. The [sensitivity summary](evidence/summary.csv) also shows the earlier v3 maturity cutoff, which gives 25/22/22/26 for P75, and the broad zero exclusion, which gives 9/9/9/9 when requiring 25 pairs. All three analyses trigger partial pooling.

## Are zeros missing?

[Summary by year](evidence/zero_summary.csv) and [district details](evidence/zero_by_district.csv). Of 12,544 complete district-weeks, 6,029 had no new reported hospital admissions. We found zero increases in cumulative admission totals on available same-year daily comparisons and zero net increases between comparable Friday endpoints. All seven within-year differences were observable for 5,892 zero weeks. The remaining 137 have incomplete comparisons, including calendar resets or gaps. A missing comparison is not evidence of no rise.

Among zero weeks, 696 showed inpatients on at least one day, 333 on Friday and 329 on every day. The positive census was unchanged across seven comparable daily transitions in 249. These subsets overlap. Continued care is consistent with zero new admissions. A repeated report could also be stale. The observed fields cannot distinguish those explanations conclusively. Do not rewrite a zero or assume that a hospital was closed. Treat excluding 696 weeks and their downstream lags as a conservative stress test. Under this exclusion only 10 districts qualify at any lead and eight at all four.

## Synthetic grade simulation

**SYNTHETIC • design diagnostic only.** In each scenario use 33 decisions, either eight or twelve events, and 50,000 repetitions. The three profiles specify sensitivity, false-positive rate and 90% interval coverage as 0.40/0.32/0.80, 0.60/0.16/0.89 and 0.85/0.05/0.92. These are illustrative assumptions. Give an alert probability 0.65 and a non-alert 0.12. Use a constant 0.25 Brier comparator. Generate interval inclusion independently of alert errors. Assume volume support. Use event blocks at positions 5–8 and 17–20, adding 25–28 for the twelve-event scenario. In the stress test, each successive four-week block shares its alert draw and its own separate coverage draw. These are stylised extremes, not an estimated dependence structure.

| Eight events | A, independent | B, independent | A or B, independent | A or B, four-week shared errors |
|---|---:|---:|---:|---:|
| Poor | 0.014% | 3.668% | 3.682% | 17.270% |
| Borderline | 8.402% | 57.114% | 65.516% | 61.500% |
| Good | 82.924% | 16.686% | 99.610% | 93.412% |

[All twelve scenarios](evidence/simulation.csv) report mutually exclusive A and B frequencies, withholding and simulation standard errors. The 600,000 profile repetitions use common random draws within each scenario. The largest possible Monte Carlo standard error for a single probability is 0.224 percentage points. This precision does not address the realism of the profiles. Letter grades are sensitive to dependence and event prevalence. For example, in a hypothetical eight-event sample six hits give sensitivity 75% with a Wilson interval of approximately 41–93%. Two false warnings among eight alerts give 25% with a Wilson interval of approximately 7–59%. Actual intervals require predictions and have not been estimated.

## Reproduction

From repository root run the following with the existing locked environment. Use only the local, previously audited public v1 ZIP for the first command. It reads a hard-bounded, date-checked prefix, validates its SHA-256 and stops after the last development record. It never requests the next record. No external acquisition or outcome inference is required.

```sh
uv run --locked python bd31/describe.py /absolute/path/to/public-v1.zip
uv run --locked python bd31/verify.py /absolute/path/to/public-v1.zip
uv run --locked python bd31/simulate.py
uv run --locked pytest -q
```

The [audit code](../src/denguecast/bd31_audit.py) uses the previous [volume screen](../bd3/audit/support.csv). A separate calendar loop checked the paired event counts in all 1,536 rows and the headline zero indicators. The [scoring helpers](../src/denguecast/bd31.py) and [tests](../tests/test_bd31.py) have no real model-fitting entry point.
