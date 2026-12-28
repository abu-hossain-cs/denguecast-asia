# DengueCast Asia

## 1. Study design and comparisons

**Protocol v2.1 · Authorised amendment · 28 December 2026**

The 2026 evaluation will reconstruct Malaysian dengue predictions retrospectively. Only forecasts issued and archived on time can enter the separate 2027 evaluation. Both streams remain closed. The author authorised this amendment before OSF registration and before any case data were opened.

### Registration disclosure

**2026 outcomes already existed at registration, but the project had neither assembled nor scored them.** Earlier feasibility work inspected source structures, reporting dates and geographic keys. No case outcomes were opened during this revision. The existence of reports does not establish complete or final annual coverage.

Registration here means the dated repository record. OSF submission by the author is pending. Both prior tags are preserved. The [change table](reviews/PROTOCOL_V2_1.md) and Section 11 document this amendment.

### What will be estimated?

**Primary comparison.** Estimate the ratio of mean weighted interval score (WIS) for the fixed quantile ensemble to mean WIS for seasonal naive on the same Malaysian state-week targets. We report each lead separately and give the four leads equal weight in a single prespecified summary. Ratios below one favour the ensemble. Use the unadjusted ensemble.

**Key secondary comparison.** Divide mean WIS of the same unadjusted weather ensemble by mean WIS of an equal-weight ensemble of matched no-weather models. Use the same Malaysian state-weeks at all four leads. Average the four ratios equally and use paired block intervals. Values below one favour weather. See Sections 6–8.

**Required description.** Label every analysis using either historical fallback, including mixed sources, as “retrospective hindcasts using final data with simulated information cutoffs”. Include this wording in tables, figures, exports and summaries.

| Question | Prespecified comparison |
| --- | --- |
| RQ1 · Forecast skill | How accurate and calibrated are the count forecasts at each lead? Compare the ensemble, individual models and simple baselines. Assess the incremental value of weather with the matched ensemble. |
| RQ2 · Transfer | On compatible monthly observations, how much skill is retained in each direction without destination fitting, after local recalibration and after local retraining? |
| RQ3 · Warnings | Do probabilities of exceeding a historical threshold agree with event frequencies? How many episodes are detected, missed or preceded by false alarms, and with what lead? |
| RQ4 · Interpretation | Which groups of lagged weather features are associated with forecasts? How stable are these patterns across locations, seasons and alert outcomes? This analysis is secondary. |

### Data access

Stage 4 permits acquisition, verification and pipeline code. Model tests use only fictional inputs. The [agency requests](DATA_REQUESTS.md) remain unsent. Neither real-data gate is open. The public demonstration has no live forecasting job.

## 2. Target years and forecast calendar

**The [calendar](forecast_origins.csv) contains all 1,280 planned combinations of country, time unit, horizon and target.** It is a schedule. It contains no cases, forecasts or measured sample sizes. Regenerate it with `uv run --locked python -m denguecast.origins`.

### Five full years, four distinct roles

Assign each observation by its target period’s inclusive end date. Use January through December in every year. A 2025 issue date can predict a protected 2026 target. A week crossing New Year belongs to the year of its Saturday.

| Target year | Role and permissible use | Rows |
| --- | --- | --- |
| 2023 | Validation fold 1. Compare candidates on all eligible targets. | 256 |
| 2024 | Validation fold 2. Give both validation years equal weight for selection. | 256 |
| 2025 | Recalibration only. Retain all months for adjustments. Never select a model with these outcomes. | 256 |
| 2026 | Locked retrospective test. Evaluate once under the separate release procedure. | 256 |
| 2027 | Secondary prospective evaluation. Only timely, independently archived forecasts qualify. | 256 |

### Issue convention and horizons

Issue at 23:59:59 local time at the end of period t. Use Asia/Kuala_Lumpur for Malaysia and Asia/Dhaka for Bangladesh. For transfer, use the earlier of the two UTC instants and enforce it for every arm. A date-only release becomes available at the start of the next local day.

- **Weekly.** Malaysia forecasts 1, 2, 4 and 8 weeks ahead. Use Sunday through Saturday, subject to provider confirmation, and subtract seven times the lead in days from the target Saturday. Preserve the official epidemiological week number.
- **Monthly.** The common comparison uses 1 and 2 calendar months in each country. Subtract the lead in calendar months and take the last day of that month. Preserve the actual length of February. The monthly tasks are conditional.

Each year supplies 208 Malaysian weekly combinations and 24 monthly combinations per country before area expansion. The validation window has 512 combinations. Recalibration, retrospective testing and prospective monitoring each have 256. Missing periods remain in the schedule with reasons recorded separately.

## 3. Fit dates and label availability

### Freeze the candidate models before their first issue

For a period ending on day d, wait until the end of d + 90 local calendar days. Use the latest verified version available by that deadline. Freeze it even if later revisions exist. If no such version exists, a historical analysis may use the agency’s verified final extract. Record the absent history, extract identity and actual retrieval date. Retain d + 90 as the simulated maturity date. An unverified later revision does not qualify. Leave suppressed or unresolved labels missing. For the prospective stream require dated evidence within the window.

| Forecast targets | Last eligible training target | Latest training label cutoff |
| --- | --- | --- |
| 2023 validation | 31 July 2022 | 31 October 2022 |
| 2024 validation | 31 July 2023 | 31 October 2023 |
| 2025 recalibration | 31 July 2024 | 31 October 2024 |
| 2026 and 2027 | Reuse the 2025 candidates | No base refit |

Expand from the earliest eligible history to each cap. Use complete native periods ending on or before it. Apply both caps even to final labels. Keep the label rule separate from predictor eligibility. Reconstruct training predictors at each historical issue. Fit any preprocessing within that training window.

### Selection after validation

The first 2025 issue is 9 November 2024. Generate and seal predictions for every prespecified candidate at each 2025 origin independently of selection. The final 2024 validation labels mature by 31 March 2025. Only then select settings using the two validation folds. Retrieve the selected candidates’ stored predictions without recomputing earlier forecasts. Do not present the selected model as operational in early 2025.

### Recalibration available at a given issue

The entire 2025 target year is reserved for recalibration. At each evaluation issue, use only 2025 target labels eligible under the above rule by the earlier of the preceding day and 31 March 2026. Subtract 90 days from that cutoff and round down to the last closed native period. This rule applies to both interval adjustment and the transfer intercept and slope. Freeze the sequence of adjustments before any 2026 evaluation. No 2026 or 2027 labels enter it.

**Example.** The eight-week forecast for 3 January 2026 was due 8 November 2025. Its cutoff is 7 November, so the last eligible 2025 target Saturday is 9 August. The two-month January forecast was due 30 November, with a last eligible target of 31 August. Never apply December labels retroactively.

### Age of the training data

The base models for 2026 and 2027 will use only targets ending on or before **31 July 2024**. Seasonal patterns, care seeking or reporting practices may have changed since then. Recent predictors and the separate 2025 adjustments do not retrain the base models. Interpret performance as that of a fixed historical model, with a longer gap in 2027.

## 4. Country evidence and eligibility

### The fitting gate is closed

The [Malaysia](../config/malaysia.yaml) and [Bangladesh](../config/bangladesh.yaml) registers require separate dated evidence for each condition. Both countries are unverified. A source link, a checksum or a grant of access alone cannot clear the gate.

| Required evidence | What the custodian or verified source must establish |
| --- | --- |
| Source | Accountable provider, version, coverage, area boundaries, reporting calendar, data quality and a reproducible route to the extract. |
| Case definition | New notifications or new admissions, classification, date assignment, geography, deduplication and changes in rules over time. |
| Reporting delay | Time from period end to usable publication, with verified individual vintages or a documented delay rule. Specify revisions and time zones. |
| Reuse permission | Explicit terms for analysis, attribution, derived results, public display, retention and redistribution. Respect every restriction. |

No real-data fitting, including tuning or recalibration, may occur until all four checks pass in every participating country. The [fitting guard](../src/denguecast/eligibility.py) also requires verified country status, protocol approval, a stage beyond 4 and explicit modelling permission. A documented Malaysia-only decision must precede any removal of Bangladesh from the gate. Malaysia must still pass every check.

### Bangladesh and the three prior seasons

For each division, calendar month and issue date, require three distinct earlier years with that same month and a verified observation eligible under Section 5. The table shows maximum support if history is continuous from the stated starting year. These are calendar scenarios, not verified coverage.

| Target | Verified from 2020 | Only verified from 2022 |
| --- | --- | --- |
| 2023 validation | 2020–22 · 3 · slot only | 2022 · 1 · fails |
| 2024 validation | 2020–23 · 4 · slot only | 2022–23 · 2 · fails |
| 2025 recalibration | 2020–24 · 5 · slot only | 2022–24 · 3 · slot only |
| 2026 retrospective | 2020–25 · 6 · slot only | 2022–25 · 4 · slot only |
| 2027 prospective | 2020–26 · 7 · conditional | 2022–26 · 5 · conditional |

While 2026 is sealed, the 2027 maxima fall to six and four. Missing or late releases reduce support. These counts assess seasonal slots only.

**Separate error requirement.** Each baseline needs 30 eligible training errors per country, resolution and lead. Each historical origin also needs three prior matched seasons. With history starting in 2020, zero training months through July 2022 meet that rule. A complete 2019 start with eight divisions gives at most 56 errors for the first fold. Check observed support separately.

If either rule fails in either validation fold, Bangladesh stays exploratory. Later years cannot replace validation. If unusable, document the Malaysia-only fallback.

## 5. Data and forecast-time inputs

### Eligible surveillance outcomes

**Malaysia.** Retain all documented states and federal-territory groupings with stable, verified reporting boundaries. Predict newly reported all-dengue counts by epidemiological week. Require a comparable panel spanning at least five seasons, a verified week crosswalk and permission for the intended use. Do not add overlapping dengue and haemorrhagic fever counts.

**Bangladesh.** Retain divisions by calendar month only after DGHS verification of coverage, reporting dates, boundaries and outcome. If the source records admissions, label that endpoint explicitly. Admissions cannot stand in for all notifications. No disaggregation of monthly counts to artificial weeks is permitted.

Both reported counts and admissions can be affected by reporting practice. They do not measure all infections. Use population rates per 100,000 only for maps and the common transfer representation, with verified population vintages. Keep scores on the count scale.

### Reconstruct the issue snapshot

Record source, retrieval date, checksum, licence, crosswalk, period, zone, actual publication, revisions and effective dates. Use the latest dated vintage eligible by issue. Enforce the later of release and the applicable delay. A late release is evidence of a delay. Never replace it with an earlier simulated release.

Only for retrospective periods with **no dated vintage history**, record the reason, final source, delay evidence and simulated cutoff. Admit weather seven local calendar days after the complete period ends. Admit cases only after the agency’s documented delay. Never shorten either delay. Honour longer known delays. Withhold unsupported cells. Keep population and geography dated. The 2027 stream requires dated evidence even for issues scheduled in 2026.

### Constructing inputs

- **Cases.** Use the four consecutive counts ending at the latest eligible period, their two- and four-period means, the latest count’s age and seasonal terms. Preserve gaps. Never substitute zero or use the scoring label as a predictor.
- **Weather.** Aggregate ERA5 mean, minimum and maximum temperature, total rain and relative humidity derived from temperature and dewpoint to native periods using dated population weights. Apply the rule above to every required hour.
- **Lag windows.** Anchor lag zero at the latest eligible complete period. Shift all lags together and log age. Weekly groups cover lags 1–4, 5–8 and 9–12. Keep monthly lags 1, 2 and 3 separate. Sum rainfall and average other measures.
- **Geography.** Within a country allow training-only area effects. For transfer remove area identifiers and encode season using sine and cosine. Use only variables defined consistently in both countries.

### Eligibility and quality control

Resolve duplicates by documented vintage and geography. Reject negative counts, impossible dates and unexplained boundary breaks. Aggregate to a documented stable parent where possible. For PDF extraction audit a stratified hand sample by year, area and layout. Count failed cells as errors. Above 2% error retain only independently cleared years.

Require continuous feature windows and at least three observed prior matched seasons for the historical comparator and threshold. For week 53 use prior week 53 values only. If support is insufficient mark the affected comparison unavailable. Publish missingness by area, lead and reason. The same rule applies in every sensitivity analysis. No interpolation of missing outcomes is permitted.

## 6. Models and validation choices

All models predict 23 nonnegative count quantiles, separately by horizon. Use probabilities 0.01, 0.025, 0.05 through 0.95 at 0.05 intervals, 0.975 and 0.99. Sort crossing quantiles and record their frequency before repair. Use seed 42 and deterministic CPU settings. Print the model specification, input signature, data version and revision in the run log.

### Fixed candidates

| Family | Specification and search grid |
| --- | --- |
| Seasonal naive | The most recent eligible observation for the same area and target week or month in a prior year. This is the WIS reference. |
| Persistence and historical mean | Use the most recent eligible count, or the mean of all eligible prior values for that seasonal slot. |
| Negative binomial GLM | Log link, fitted overdispersion, area effects, log(1 + cases) lags and seasonal harmonics. Search 1 or 2 harmonic pairs and 2 or 4 case lags. Compare with and without climate summaries. |
| Distributed lag nonlinear model | Negative binomial GAM with temperature and rain cross-bases. Weekly lags 0–12 or monthly lags 0–3, restricted to available values. Natural cubic exposure basis with 3 or 4 degrees of freedom and lag basis with 2 or 3. Fit smoothing by REML within training using dlnm and mgcv. |
| Pooled LightGBM | Direct quantile loss for each horizon and level. Search leaves 7 or 15, learning rate 0.03 or 0.07, trees 150 or 300 and minimum leaf size 20 or 50. Full rows and columns. L2 penalty 1. Identical grid without weather. |
| Fixed ensemble | Arithmetic mean of the weather GLM, distributed lag model and weather LightGBM at each quantile. Equal thirds. All members must be available. No replacement based on test performance. |

For the simple baselines, add empirical training-only quantiles of signed errors to the point predictor. Generate these errors at historical pseudo-origins using the same availability rule, pooled by country, resolution, lead and baseline. Require 30 errors. Count models use the fitted negative binomial predictive distribution. Learn spline knots at evenly spaced empirical training quantiles.

### Matched no-weather ensemble

Refit on exactly the same rows and dates. Keep the weather-selected GLM and LightGBM settings and drop every weather field, including weather age. For the distributed lag member remove both temperature and rain cross-bases. Refit the log-link negative binomial GAM with area effects, four log(1 + count) lags and the same cyclic seasonal smooth (basis size 8). Re-estimate dispersion and smoothing by REML. No lag basis remains to tune. Average the three matched quantiles equally. Require all members.

### Choosing settings

Use only the 2023 and 2024 validation folds. Minimise their equally weighted mean relative WIS for each model and lead on shared targets. Break exact ties by the listed grid order. Separately report independently tuned GLM and tree ablations as exploratory checks. If a model fails to fit or misses a required forecast, report the failure and withhold its deployment. If source data invalidate a date for all models, record the common gap.

Choose the lowest validation score per lead among the distributed lag model, LightGBM and ensemble. If LightGBM does not beat the distributed lag model, exclude it as a standalone choice. Break ties in favour of the distributed lag model, then the ensemble. If no candidate beats seasonal naive, retain it as the reference and withhold a superiority claim.

## 7. Scoring, recalibration and warnings

### Primary and secondary measures

For a central interval with lower and upper quantiles L and U and excluded probability a, interval score is its width plus 2/a times the distance of the observed count y outside the interval. This distance is zero inside. With median m and eleven central intervals, compute WIS as (0.5 × |y − m| + sum of a/2 times each interval score) / 11.5. Use the [scoring paper](https://doi.org/10.1371/journal.pcbi.1008618) and its [correction](https://doi.org/10.1371/journal.pcbi.1010592).

For each task and lead divide the model’s mean WIS by the reference mean WIS on identical area-target pairs. Weight eligible pairs equally. Do not average pointwise ratios. If the denominator is zero, show raw scores and the paired difference, and leave the ratio undefined. Do not pool weekly and monthly scores. Show median MAE, dispersion, underprediction, overprediction, inclusive coverage and mean width at 50% and 90%.

For the key secondary ratio, intersect paired state-weeks across leads 1, 2, 4 and 8. Record losses. Compute each ratio of means before averaging the four ratios. Apply the same weights inside every paired draw (Section 8). Give validation years equal weight. This contrast cannot change primary selection.

### When to recalibrate

Use only the 2025 residuals eligible under Section 3. Compute adjustments before reviewing test outcomes. If pooled validation coverage of a nominal 90% interval falls below 80%, add split conformal adjustment for that model, country, frequency and lead. For each central interval use the nonnegative excess beyond its nearest bound. Widen both bounds by the calibration order statistic at rank ceil((n + 1)(1 − a)). Keep the median fixed and enforce nesting by expanding outer bounds. Clip the lower tail at zero.

If the required rank exceeds n, leave that pair unadjusted and flag it. With fewer than 19 calibration pairs do not claim adjusted 90% calibration. Report pre- and post-adjustment scores. Report nominal and empirical coverage together. The fixed unadjusted ensemble remains primary. If correction is required but unsupported, withhold calibrated warnings. Serial dependence precludes assuming exact exchangeable coverage. Keep this local interval correction separate from the transfer experiment.

### Events and decisions

An event is a count strictly above the expanding prior-season mean plus two sample standard deviations for the same area and seasonal slot. Compute the threshold with the issue snapshot. Exclude the target season. Translate the count quantiles to an exceedance probability by piecewise linear interpolation of the quantile function with constant outer tails. Measure the fraction of probability mass strictly above the threshold, retaining ties on the non-event side. Alert at probability at least 0.50.

Report Brier score, reliability by five equal-width probability bins, event sensitivity and false-positive rate among non-events. Also report false alarms divided by issued alerts. Empty denominators remain undefined. For episode analysis use the event sequence at lead one, joining adjacent events in the same area. Missing dates break an episode. Among all leads targeting that onset use the earliest pre-onset alert. Count missed onsets and report median advance time to the start of the onset period among detected episodes. Keep alerts descriptive with fewer than ten episodes in a country.

### Reporting discipline

Show denominators, failures and comparisons with and without adjustment. Use the same eligible targets for each paired contrast. A change in calibration changes the secondary analysis only. The primary 2026 comparison always uses the unadjusted ensemble and the prespecified seasonal reference. Do not combine prospective and retrospective results.

## 8. Transfer and uncertainty

### Same target, same information deadline

Evaluate Malaysia to Bangladesh and Bangladesh to Malaysia separately. Use verified calendar-month totals or sums of complete daily records with the same surveillance definition. Never apportion a reporting week across calendar months. Compare the same target months, forecast dates, population denominator vintage and eligible divisions or states within each destination. Align calendar inputs to their common support.

The transfer model is pooled LightGBM using log(1 + cases per 100,000), harmonised weather, seasonal features and lagged rates. Transform predicted quantiles back to destination counts using known population before scoring. Only destination predictor history available at issue may enter the frozen source model. Report the share outside source training ranges for each feature. Do not silently discard extrapolations.

| Arm | Information allowed |
| --- | --- |
| Zero-shot | Train and tune on source folds only. Freeze preprocessing, parameters and the quantile grid. Apply to the destination without fitting to its outcomes. |
| Locally recalibrated | Freeze the same source predictions. For each direction and lead fit an intercept and nonnegative slope by least squares from predicted median to observed log rate on the eligible 2025 destination pairs in Section 3. Apply the affine map to every quantile. Require 20 pairs and variation in the predictor. |
| Locally retrained | Train a fresh copy of the same model family on destination history through 31 July 2024 using labels available by 31 October 2024. Select on the two destination validation folds. No calibration or test labels enter base training. |

Truncate negative predicted rates at zero. Report each arm relative to the same local seasonal reference, differences from zero-shot, interval widths and coverage. If the countries cannot supply the same monthly outcome, do not rank them or claim international transfer. If Bangladesh is unusable, document and apply the Malaysia-only fallback, leaving one eligible state out in turn, with the same separation of training, local adaptation and test. Document a title change for author approval.

### Sample size and paired uncertainty

Use all eligible areas. Per area and lead, the maxima are 104 weekly or 24 monthly validation targets and 52 weekly or 12 monthly targets in each subsequent year. Actual counts are unknown. Report missing forecasts, area coverage and event totals. Repeated leads on a target are dependent. No power claim is implied.

Two validation years cannot support a reliable season-level bootstrap. Show each fold and its equal-weight summary. For exploratory 95% percentile intervals, draw 2,000 paired circular block samples with seed 42. Resample dates within each year using eight weeks or two months per block. Retain the same dates across models, areas and leads. Preserve each year’s length and recompute ratios and paired differences within each draw.

Never join across missing periods or years. Wrap only within a contiguous run. Require five non-overlapping blocks per contributing year, at least two distinct paired scores and finite denominators. Suppress unstable intervals and show the reason. Require both folds for validation intervals. Use separate within-year resamples for 2026 and eligible 2027 forecasts. Never bootstrap the 2025 adjustment set as an independent evaluation.

## 9. Explanations and sensitivity checks

Use held-out forecasts only. Apply Section 8 to uncertainty bands. Suppress transfer and local model explanations when validation is infeasible. Use up to 256 training rows sampled with seed 42 as the TreeSHAP background. Explain the LightGBM median component on its fitted scale and show how each ensemble member contributes. A median contribution does not explain a threshold probability. All interpretation is predictive.

| Question | Prespecified analysis |
| --- | --- |
| XQ1 · Lag structure | Sum signed TreeSHAP values within variable and lag window, then average absolute group values. Compare ranks with distributed lag curves. Report case-history and weather shares of total grouped importance. |
| XQ2 · Shape | Use accumulated local effects for temperature and rain over training-supported ranges. Use ten quantile bins, merge bins with fewer than ten held-out observations and show paired block bands. Compare with distributed lag response curves. |
| XQ3 · Country stability | For common monthly features compute Spearman rank correlation and top-five Jaccard overlap with paired block intervals. Flag ties, constant ranks and low support. |
| XQ4 · Season stability | Repeat rankings across validation seasons and event strata. Permute complete feature groups within held-out area and season in 30 block permutations. Report increases in WIS. Refit with shuffled training targets as a diagnostic. Investigate persistent importance before interpretation. |
| XQ5 · Alert examples | Use the validation-selected model in each country, Malaysia at four weeks and Bangladesh at one month. Rank true alerts and false alarms by descending probability, misses by ascending probability. Take the top three of each class. Break ties by earlier target, area ID and issue date. Show all if fewer than three. |

For XQ5, use grouped probability contributions from a permutation Shapley explanation of the complete alert function, holding the historical threshold fixed. Use 100 training-background draws with 128 permutations and seed 42. Check additivity within Monte Carlo error. Show the median TreeSHAP waterfall separately. Report the selected forecast, outcome, threshold and dates. Do not substitute more favourable examples.

### Sensitivity analyses

Repeat comparisons with one and two extra native periods of case delay, thresholds of one and 1.5 standard deviations, ERA5-Land where comparable vintages exist, and exclusion of 2020–21 from training and historical reference calculations. Remove any lag windows crossing excluded periods. Keep the main target set fixed where possible and report losses. If excluding 2020–21 removes Bangladesh’s validation support, label that comparison unavailable. Do not select a model from a sensitivity run.

## 10. Release, archiving and reporting

### Retrospective test · 1 January–31 December 2026

The [guard](../src/denguecast/holdout.py) checks inclusive observation dates before opening an outcome partition. Reject missing, reversed, mixed or out-of-study bounds. A download timestamp is insufficient evidence of coverage. Keep protected deliveries sealed and physically separate from development material. Never load a complete file and filter afterwards.

A single Stage 11 replay requires author approval, verified evidence, frozen code and models, passing leakage tests, a recorded release and the author’s explicit **UNLOCK TEST** instruction. The environment flag `UNLOCK_TEST=1` alone grants no access. The evaluation runner must reserve its one run before reading, log the release, and prevent repeat scoring. This revision supplies the access guard only.

The last monthly 2026 label matures on 31 March 2027. Wait for complete, verified releases before running the full-year comparison. During the authorised replay, process issues in order. Earlier periods may update predictors only when eligible under Section 5. They cannot update fitted models, tune settings or change adjustments. Report every excluded pair and any deviation.

### Prospective evaluation · 1 January–31 December 2027

The retrospective release cannot open the 2027 stream. Require separate prospective authorisation, a verified pipeline, dated input and label evidence and an immutable issue archive. Neither fallback applies. Store the issue time, forecast quantiles and alert probabilities, inputs and version hashes before the target begins. Verify eligibility before outcome linkage. Do not replace a forecast after its deadline.

The earliest scheduled 2027 issues were 7 November 2026 weekly and 30 November 2026 monthly. Count expired or unissued origins as missed opportunities. Never backfill them. Skip any issue requiring access to still-sealed 2026 inputs. Report actual start date, scheduled and issued counts, missing reasons and the share eligible for prospective analysis. If no forecasts qualify, report the evaluation as unavailable.

### Revision bias

Final surveillance counts can include late reports, corrections or reclassifications. Simulating delays cannot reconstruct the earlier values. Final ERA5 can differ from [preliminary ERA5T](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview). Either revision can change apparent skill in either direction. Report the fractions of dated and simulated inputs and final labels by source and fold. The extra-delay checks address timing only.

### Reproducibility and permissions

Log the source versions, code revision, environment, seeds, parameters and run identifiers. Retain all results, including null findings. Report according to [EPIFORGE](https://doi.org/10.1371/journal.pmed.1003793). Record any scientific amendment before outcome access. The author will submit the protocol and calendar with the registration disclosure. No OSF submission is claimed here.

## 11. Changes from v2 to v2.1

The author authorised this amendment on 28 December 2026, before OSF submission and before any case outcomes were opened. The original [v1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v1) and [v2](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) records remain fixed.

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

### What remains fixed

The calendar still contains 1,280 design rows. Validation uses 2023 and 2024, recalibration uses 2025 and the base training cap remains 31 July 2024. Nothing in this amendment releases case data or authorises a live issue. See the [decision record](DECISIONS.md) and the [previous change table](reviews/STAGE_3_V2.md).
