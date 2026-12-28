# DengueCast Asia · Protocol v2.1 review package

**Authorised 28 December 2026 · Prepared 29 December 2026 · Pre-registration amendment**

[Study protocol](../PROTOCOL.pdf) · [OSF guide](../OSF_REGISTRATION.md) · [Calendar](../forecast_origins.csv) · [Manuscript](../../paper/Manuscript.pdf) · [GitHub Pages demo](https://abu-hossain-cs.github.io/denguecast-asia/) · [File fingerprints](../FINGERPRINTS.sha256)

The primary comparison remains the fixed, unadjusted weather ensemble against seasonal naive. The key secondary comparison asks how much skill weather adds after matching the models, training rows and target state-weeks. No real case data were opened. No performance finding is reported.

## From v2 to v2.1

| Decision | Protocol v2 | Protocol v2.1 |
| --- | --- | --- |
| Historical predictors | Require actual availability. Delay assumptions are sensitivity checks. | Prefer dated records. Only if absent, use documented final data with seven local days for weather or the agency delay for cases. Enforce longer known delays. |
| Labels | Missing without a version available by day 90. | Use the agency’s final extract only if no in-window version exists. Keep day 90 and every fit and adjustment cutoff. |
| Interpretation | Retrospective replay. | Use “retrospective hindcasts using final data with simulated information cutoffs” wherever a fallback contributes. |
| Limitations | Model age and eligibility. | Also discuss revision bias and final ERA5 versus preliminary ERA5T. Retain one and two extra periods of case delay. |
| Primary comparison | Unadjusted ensemble versus seasonal naive. | Unchanged, with equal weights on the four Malaysian weekly leads. |
| Key secondary | Matched weather checks by model. | Compare the weather and matched no-weather ensembles by relative WIS on common state-weeks. Equal thirds within ensembles, equal leads and paired date blocks. |
| Distributed lag comparator | No explicit matched member. | Refit the same negative binomial GAM without either weather cross-basis. Keep area, case lags and cyclic seasonality. |
| History | Three earlier matched seasons and 30 training errors. | Both remain binding. Check both folds. Bangladesh stays exploratory if either fails. |
| Evaluation | 2026 locked, 2027 prospective. | Same dates and locks. Dated evidence remains mandatory for 2027. No backfill. |

## Reading the two ratios

For each lead, divide the weather ensemble’s mean weighted interval score (WIS) by the comparator’s mean WIS. In the primary comparison the comparator is seasonal naive. In the key secondary comparison the comparator averages the three matched no-weather models at each quantile, with a third of the weight on each. A ratio below one favours the weather ensemble. A zero reference mean leaves the ratio undefined.

For the secondary analysis, intersect the eligible Malaysian state-weeks across weeks 1, 2, 4 and 8. Weight the four ratios equally. In each of 2,000 paired draws resample eight-week blocks jointly across all states, models and leads within each contiguous run and year. Use seed 42 and the 2.5th and 97.5th percentiles. Report losses and reasons for any suppressed intervals. Apply the original fold and block support rules.

Only the matched no-weather distributed lag member changes form. Remove both temperature and rain cross-bases, then refit the log-link negative binomial additive model on the same rows. Keep the same area effects, four log-transformed count lags and cyclic seasonal smooth with basis size eight. Re-estimate smoothing and dispersion by restricted maximum likelihood. Retain the weather-selected GLM and LightGBM settings and remove all weather terms, including weather age.

## Verification

| Check | Evidence |
| --- | --- |
| Calendar and cutoffs | The regenerated calendar matches all 1,280 original rows byte for byte. The 2026 and 2027 base models remain capped at 31 July 2024. |
| Availability and maturity | [Tests](../../tests/test_amendment.py) cover local delay floors, known late releases, absent evidence, suppressed values, day 90, delayed revisions and 2027 targets with earlier issue dates. |
| Fitting and access | Both country gates remain closed. The 2026 test requires a separate release. The 2027 prospective stream is closed. No issue may be backfilled. |
| Synthetic integration | Four archived weekly panels regenerated exactly. All 12 weather-model refits matched their archived predictions. The matched GAM was invariant to a weather perturbation. Both validation years and both extra delays ran with paired intervals. The 2025 vectors were stored without scoring. |
| Tests and documents | 177 tests passed locally. The [protocol](../PROTOCOL.md) renders to 11 pages, with the change table on page 11. The manuscript has 12 pages including the [EPIFORGE checklist](../../paper/EPIFORGE.md). Abstract, Results, Discussion and Conclusion remain placeholders. |
| Website | The [published revision](https://github.com/abu-hossain-cs/denguecast-asia/commit/046eeede98524bca02e2c32965e8911a30ff58b6) contains only the demo and a Pages configuration file. The four public assets matched their local copies. All five views showed **DEMO - SYNTHETIC DATA** at 320, 360, 390 and 1,366 pixels. The weekly job is disabled. |

The [synthetic reproduction instructions](../SYNTHETIC_RUN.md) cover the original bank and the new comparison. The [availability rules](../../src/denguecast/vintages.py), [feature construction](../../src/denguecast/features/asof.py), [matched model](../../src/denguecast/models/dlnm.R) and [paired analysis](../../src/denguecast/evaluate/secondary.py) implement the amendment. See the [decision log](../DECISIONS.md) and [current checkpoint](../PROGRESS.md).

## Registration and outstanding evidence

1. The author submits [PROTOCOL.pdf](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/protocol-v2.1/docs/PROTOCOL.pdf) and [forecast_origins.csv](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/protocol-v2.1/docs/forecast_origins.csv) using the [OSF guide](../OSF_REGISTRATION.md). Verify the personal foreknowledge disclosure at submission. **2026 outcomes already existed at registration, but the project had neither assembled nor scored them.** OSF submission remains pending.
2. For future development work, the required evidence is the official extract through December 2025, source, case definition, reporting delay and reuse permission for each participating country. Keep later counts separate and sealed. Verify geography, dated population and any fallback documentation. A Bangladesh series starting in 2020 alone cannot provide 30 eligible historical errors for the first validation fold. Seek earlier verified history or keep Bangladesh exploratory.

No further design decision is pending. No real model fitting, test access, prospective release or paper submission has occurred.

## Version record

[Protocol v2.1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2.1) preserves this package. [Protocol v1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v1) stays at `a31623165cec6c39c82fdaa0edb54c8bc440a18c` and [protocol v2](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) stays at `6b22315ba9a4fdd79d1dd6ddc2627ec884fe91a7`. Run `sha256sum --check docs/FINGERPRINTS.sha256` from the tagged project root to verify the review files.
