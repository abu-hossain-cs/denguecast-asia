# DengueCast Asia

## 1. Study design and questions

**Protocol v1 · 21 December 2026 · Author review pending**

Probabilistic climate-informed dengue early warning in tropical Asia. This version fixes an analysis plan before access to the proposed test outcomes. It grants no permission to fit models, open the test set or issue warnings. The [country review](DATA_FEASIBILITY.md) and [decision rules](DECISION_RULES.md) govern feasibility.

### What will be estimated?

The primary comparison is the ratio of mean weighted interval score (WIS) for the fixed quantile ensemble to mean WIS for seasonal naive on the same Malaysian state-week targets. We report each lead separately and give the four leads equal weight in a single prespecified summary. Ratios below one favour the ensemble. No positive result is assumed.

| Question | Prespecified comparison |
| --- | --- |
| RQ1 · Forecast skill | How accurate and calibrated are the count forecasts at each lead? Compare the ensemble, individual models and simple baselines. Measure the additional value of weather against a matched case-history model. |
| RQ2 · Transfer | On compatible monthly observations, how much skill is retained in each direction without destination fitting, after local recalibration and after local retraining? |
| RQ3 · Warnings | Do probabilities of exceeding a historical threshold agree with event frequencies? How many episodes are detected, missed or preceded by false alarms, and with what lead? |
| RQ4 · Interpretation | Which groups of lagged weather features are associated with forecasts? How stable are these patterns across locations, seasons and alert outcomes? This analysis is secondary. |

### Eligible surveillance outcomes

**Malaysia.** Retain all documented states and federal-territory groupings with stable, verified reporting boundaries. Predict newly reported all-dengue counts by epidemiological week. Require a comparable panel spanning at least five seasons, a verified week crosswalk and permission for the intended use. Do not add overlapping dengue and haemorrhagic fever counts.

**Bangladesh.** Retain divisions by calendar month only after DGHS verification of coverage, reporting dates, boundaries and outcome. If the source records admissions, label that endpoint explicitly. Admissions cannot stand in for all notifications. No disaggregation of monthly counts to artificial weeks is permitted.

**Current status.** Neither country is cleared for modelling. Both reported counts and admissions can be affected by reporting practice. They do not measure all infections. Use population rates per 100,000 only for maps and the common transfer representation, with verified population vintages. Keep scores on the count scale.

## 2. Forecast dates and frozen splits

**The [forecast calendar](forecast_origins.csv) is part of this protocol.** It lists all 1,152 planned combinations of country, resolution, horizon, issue date, target bounds and fitting cap. No outcomes or area counts were used. Reproduce it with `uv run --locked python -m denguecast.origins`. Calendar rows are scheduled evaluations, not observed samples.

### When is a forecast issued?

Issue at 23:59:59 local time on the last day of period t. Malaysia uses Asia/Kuala_Lumpur and Bangladesh uses Asia/Dhaka. For cross-country runs use the earlier of the two UTC cutoffs. The targets are subsequent complete periods. Assign the season and split by the target end date, even if issuance falls in an earlier year.

- **Malaysia weekly.** Sunday through Saturday, subject to confirmation by the provider. Leads 1, 2, 4 and 8 weeks. Subtract 7 times the lead in days from the target Saturday to get the issue date. Retain the official week number, including week 53.
- **Monthly comparison.** Both countries at leads 1 and 2 calendar months. Issue at month end. January follows December, and February uses its actual length. This secondary schedule is conditional on approval and data compatibility.

| Target period | Use and fitting cutoff | Weekly / monthly targets per area and lead |
| --- | --- | --- |
| Jan–Dec 2023 | Validation fold 1. Fit through 30 Sep 2022. | 52 / 12 |
| Jan–Dec 2024 | Validation fold 2. Fit through 30 Sep 2023. | 52 / 12 |
| Jan–Sep 2025 | Validation fold 3. Fit through 30 Sep 2024. | 39 / 9 |
| Jan–Sep 2026 | Recalibration only. Fit through 30 Sep 2025. | 39 / 9 |
| Jan–Dec 2027 | Locked test. Use the same fitted models as in calibration. | 52 / 12 |

### What is frozen between folds?

Expand training from the earliest eligible common history. Fit parameters once per fold using outcomes through its cap released by 31 October of that cap year. Tune only with validation labels available by 31 October 2025. Freeze the final base models before the 2026 calibration origins. Estimate any adjustments from calibration labels available by 31 October 2026. Neither calibration nor test labels enter fitting or tuning.

At each issue update only eligible predictors and historical references. Fourth-quarter gaps in 2025 and 2026 permit delayed labels to arrive. They are excluded from scoring. Test targets are defined by period end. The earliest test issue dates are 7 November 2026 weekly and 30 November 2026 monthly. Earlier issue dates do not make test targets available. Historical reconstruction must be labelled retrospective.

## 3. Information available at issue

### Recording releases and delays

Keep source URL, retrieval time, checksum, licence, area crosswalk, period start and end, first publication and each revision timestamp. At issue t use the latest version released by t. A case observation must also end by t minus its documented reporting delay. Use the stricter limit when both are available. For fitting, the issue snapshot of each training example governs its predictors. Labels must be available by the fold cutoff. If only a publication date is known, admit the record at the start of the following local day.

Do not infer first availability from the date of a later download. If only exact publication histories are verified, use the actual release lag of each record. If neither dates nor defensible delays are known, hold the primary analysis. A reconstruction with a hypothetical delay is eligible only for sensitivity analysis. For scoring, use the documented final count where available, otherwise the version 90 days after period end. Report later revisions separately and never silently substitute them.

### Constructing inputs

- **Cases.** Use four consecutive lags ending at the latest eligible case period, their two- and four-period rolling means, the latest lag’s age and seasonal terms. Preserve missing periods. Do not compress the time axis or treat missing as zero. Use only covariates and labels available at their respective historical origins.
- **Weather.** Temperature mean, minimum and maximum, rainfall totals and relative humidity derived from temperature and dewpoint. Aggregate hourly or daily observations to native periods with dated population weights. ERA5 is the planned primary source, conditional on access and availability histories. A final reanalysis cannot be assumed available in real time.
- **Lag windows.** Lag zero denotes the just-completed period if released. Weekly groups span lags 1–4, 5–8 and 9–12. Monthly groups use months 1, 2 and 3 separately. Sum rainfall and average the other summaries. End each window at its specified lag. If lag zero is unavailable, align the distributed lag basis to the most recent released period and log its age. Apply this shift to all its lags. No future weather or case observations enter any feature.
- **Geography.** Within a country allow training-only area effects. For transfer remove area identifiers and encode season using sine and cosine. Use only variables defined consistently in both countries.

### Eligibility and quality control

Resolve duplicates by documented vintage and geography. Reject negative counts, impossible dates and unexplained boundary breaks. Aggregate to a documented stable parent where possible. For PDF extraction audit a stratified hand sample by year, area and layout. Count failed cells as errors. Above 2% error retain only independently cleared years.

Require continuous feature windows and at least three observed prior matched seasons for the historical comparator and threshold. For week 53 use prior week 53 values only. If support is insufficient mark the affected comparison unavailable. Publish missingness by area, lead and reason. Fit transformations, imputation if later justified by amendment, and hyperparameters without any validation-future information.

## 4. Models and tuning

All models predict 23 nonnegative count quantiles, separately by horizon. Use probabilities 0.01, 0.025, 0.05 through 0.95 at 0.05 intervals, 0.975 and 0.99. Sort crossing quantiles and record their frequency before repair. Use seed 42 and deterministic CPU settings. Print the model specification, input signature, data version and revision in the run log.

### Fixed candidates

| Family | Specification and search grid |
| --- | --- |
| Seasonal naive | The most recent released observation for the same area and target week or month in a prior year. This is the WIS reference. |
| Persistence and historical mean | Use the most recent released count, or the mean of all eligible prior values for that seasonal slot. |
| Negative binomial GLM | Log link, fitted overdispersion, area effects, log(1 + cases) lags and seasonal harmonics. Search 1 or 2 harmonic pairs and 2 or 4 case lags. Compare with and without climate summaries. |
| Distributed lag nonlinear model | Negative binomial GAM with temperature and rain cross-bases. Weekly lags 0–12 or monthly lags 0–3, restricted to available values. Natural cubic exposure basis with 3 or 4 degrees of freedom and lag basis with 2 or 3. Fit smoothing by REML within training using dlnm and mgcv. |
| Pooled LightGBM | Direct quantile loss for each horizon and level. Search leaves 7 or 15, learning rate 0.03 or 0.07, trees 150 or 300 and minimum leaf size 20 or 50. Full rows and columns. L2 penalty 1. Identical grid without weather. |
| Fixed ensemble | Arithmetic mean of the weather GLM, distributed lag model and weather LightGBM at each quantile. Equal thirds. All members must be available. No replacement based on test performance. |

For the simple baselines, add empirical training-only quantiles of signed errors to the point predictor. Generate these errors at historical pseudo-origins using the same availability rule, pooled by country, resolution, lead and baseline. Require 30 errors. Count models use the fitted negative binomial predictive distribution. Learn spline knots at evenly spaced empirical training quantiles.

### Choosing settings and the deployment candidate

Minimise the equally weighted mean of fold-specific relative WIS for each model and lead on shared targets. Break exact ties by the listed grid order. For weather ablation refit the same selected settings without weather, reporting separately the independently tuned version. If a model fails to fit or misses a required forecast, report the failure and withhold its deployment. If source data invalidate a date for all models, record the common gap. Report failures.

Choose the lowest validation score per lead among the distributed lag model, LightGBM and ensemble. If LightGBM does not beat the distributed lag model, exclude it as a standalone choice. Break ties in favour of the distributed lag model, then the ensemble. If no candidate beats seasonal naive, retain it as the reference and withhold a superiority claim.

## 5. Scoring, calibration and warnings

### Primary and secondary measures

For a central interval with lower and upper quantiles L and U and excluded probability a, interval score is its width plus 2/a times the distance of the observed count y outside the interval. This distance is zero inside. With median m and eleven central intervals, compute WIS as (0.5 × |y − m| + sum of a/2 times each interval score) / 11.5. Use the [scoring paper](https://doi.org/10.1371/journal.pcbi.1008618) and its [correction](https://doi.org/10.1371/journal.pcbi.1010592).

For each task and lead divide the model’s mean WIS by the reference mean WIS on identical area-target pairs. Weight eligible pairs equally. Do not average pointwise ratios. If the denominator is zero, show raw scores and the paired difference, and leave the ratio undefined. Do not pool weekly and monthly scores. Show median MAE, dispersion, underprediction, overprediction, inclusive coverage and mean width at 50% and 90%.

### When to recalibrate

If pooled validation coverage of a nominal 90% interval falls below 80%, add split conformal adjustment for that model, country, frequency and lead. For each central interval use the nonnegative excess beyond its nearest bound. Widen both bounds by the calibration order statistic at rank ceil((n + 1)(1 − a)). Keep the median fixed and enforce nesting by expanding outer bounds. Clip the lower tail at zero.

If the required rank exceeds n, leave that pair unadjusted and flag it. With fewer than 19 calibration pairs do not claim adjusted 90% calibration. Report pre- and post-adjustment scores. Report nominal and empirical coverage together. The fixed unadjusted ensemble remains primary. If correction is required but unsupported, withhold calibrated warnings. Serial dependence precludes assuming exact exchangeable coverage. Keep this local interval correction separate from the transfer experiment.

### Events and decisions

An event is a count strictly above the expanding prior-season mean plus two sample standard deviations for the same area and seasonal slot. Compute the threshold with the issue snapshot. Exclude the target season. Translate the count quantiles to an exceedance probability by piecewise linear interpolation of the quantile function with constant outer tails. Measure the fraction of probability mass strictly above the threshold, retaining ties on the non-event side. Alert at probability at least 0.50.

Report Brier score, reliability by five equal-width probability bins, event sensitivity and false-positive rate among non-events. Also report false alarms divided by issued alerts. Empty denominators remain undefined. For episode analysis use the event sequence at lead one, joining adjacent events in the same area. Missing dates break an episode. Among all leads targeting that onset use the earliest pre-onset alert. Count missed onsets and report median advance time to the start of the onset period among detected episodes. Keep alerts descriptive with fewer than ten episodes in a country.

## 6. Transfer and statistical precision

### Same target, same information deadline

Evaluate Malaysia to Bangladesh and Bangladesh to Malaysia separately. Use verified calendar-month totals or sums of complete daily records with the same surveillance definition. Never apportion a reporting week across calendar months. Compare the same target months, forecast dates, population denominator vintage and eligible divisions or states within each destination. Align calendar inputs to their common support.

The transfer model is pooled LightGBM using log(1 + cases per 100,000), harmonised weather, seasonal features and lagged rates. Transform predicted quantiles back to destination counts using known population before scoring. Only destination predictor history available at issue may enter the frozen source model. Report the share outside source training ranges for each feature. Do not silently discard extrapolations.

| Arm | Information allowed |
| --- | --- |
| Zero-shot | Train and tune on source folds only. Freeze preprocessing, parameters and the quantile grid. Apply to the destination without fitting to its outcomes. |
| Locally recalibrated | Freeze the same source predictions. For each direction and lead fit an intercept and nonnegative slope by least squares from predicted median to observed log rate on January–September 2026 destination pairs only. Apply the affine map to every quantile. Require 20 pairs and variation in the predictor. |
| Locally retrained | Train a fresh copy of the same model family on destination history through September 2025. Tune with destination validation folds only. No calibration or test labels enter base training. |

Truncate negative predicted rates at zero. Report each arm relative to the same local seasonal reference, differences from zero-shot, interval widths and coverage. If the countries cannot supply the same monthly outcome, do not rank them or claim international transfer. If Bangladesh is unusable apply the Malaysia-only fallback, leaving one eligible state out in turn, with the same separation of training, local adaptation and test. Document a title change for author approval.

### Sample size and uncertainty

Use all eligible areas. The calendar allows 143 validation weeks, 39 calibration weeks and 52 test weeks per Malaysian area at each weekly lead. Monthly maxima are 33, 9 and 12 per area and lead in each country. Actual denominators, revisions, area counts and outbreak counts are unknown. Multiple leads for one target are correlated. No retrospective power claim is planned.

Resample whole target seasons jointly across models and areas with replacement for 2,000 paired draws, seed 42. Report percentile 95% intervals for validation score differences and ratios when all three folds are evaluable. Flag the partial third fold and limited number of seasons. A single test year cannot support a season bootstrap. Report test point estimates and exploratory circular blocks of eight weeks or two months, keeping areas and models together. Suppress intervals when fewer than five non-overlapping blocks or two distinct scores are available.

## 7. Explanations, safeguards and reporting

Use held-out forecasts only. Use up to 256 training rows sampled with seed 42 as the TreeSHAP background. Explain the LightGBM median component on its fitted scale and show how each ensemble member contributes. A median contribution does not explain a threshold probability. All interpretation is predictive.

| Question | Prespecified analysis |
| --- | --- |
| XQ1 · Lag structure | Sum signed TreeSHAP values within variable and lag window, then average absolute group values. Compare ranks with distributed lag curves. Report case-history and weather shares of total grouped importance. |
| XQ2 · Shape | Use accumulated local effects for temperature and rain over training-supported ranges. Use ten quantile bins, merge bins with fewer than ten held-out observations and show paired block bands. Compare with distributed lag response curves. |
| XQ3 · Country stability | For common monthly features compute Spearman rank correlation and top-five Jaccard overlap with paired block intervals. Flag ties, constant ranks and low support. |
| XQ4 · Season stability | Repeat rankings across validation seasons and event strata. Permute complete feature groups within held-out area and season in 30 block permutations. Report increases in WIS. Refit with shuffled training targets as a diagnostic. Investigate persistent importance before interpretation. |
| XQ5 · Alert examples | Use the validation-selected model in each country, Malaysia at four weeks and Bangladesh at one month. Rank true alerts and false alarms by descending probability, misses by ascending probability. Take the top three of each class. Break ties by earlier target, area ID and issue date. Show all if fewer than three. |

For XQ5, use grouped probability contributions from a permutation Shapley explanation of the complete alert function, holding the historical threshold fixed. Use 100 training-background draws with 128 permutations and seed 42. Check additivity within Monte Carlo error. Show the median TreeSHAP waterfall separately. Report the selected forecast, outcome, threshold and dates. Do not substitute more favourable examples.

### Sensitivity and release

Repeat comparisons with one and two extra native periods of case delay, thresholds of one and 1.5 standard deviations, ERA5-Land where comparable vintages exist, and exclusion of 2020–21 from training and historical reference calculations. Remove any lag windows crossing excluded periods. Keep the main target set fixed where possible and report losses. No sensitivity run selects the final model.

Lock all outcomes from 1 January through 31 December 2027. Use date-bounded partitions. No routine analysis or public job may read locked outcomes. A single logged evaluation requires verified sources, protocol approval, passing leakage checks, frozen model and code, the author’s explicit test release and the separate environment guard. Within that run, only earlier released observations may update predictors. No test-driven changes or second evaluation. Report null findings, failures, deviations and release history following [EPIFORGE](https://doi.org/10.1371/journal.pmed.1003793). Time-stamp the approved version on OSF.
