# Methods

## Design and primary question

We will evaluate whether a fixed ensemble can improve on a seasonal forecast of newly reported dengue counts in Malaysian states and federal territories. The primary analysis will replay the forecasts due for targets ending in 2026. The estimand is the ratio of mean weighted interval scores on identical state-weeks, calculated separately for each horizon. We will give each of the four horizon ratios equal weight in a single summary. The primary ensemble will use its original intervals. Separate comparisons will assess weather inputs, warnings and, where feasible, international transfer.

The [approved protocol](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) assigns a period to the year of its final day. The weekly schedule uses Sunday through Saturday, subject to confirmation of the reporting calendar. Leads of one and two weeks test near-term updates, while four and eight weeks test how much warning survives a longer planning interval. The monthly analysis uses one and two complete calendar months to retain the reporting resolution common to both settings. No horizon implies a proven time requirement for control measures.

## Separation of fitting, selection and evaluation

| Target year | Analysis role | Latest training target | Fit label cutoff |
| :--- | :--- | :--- | :--- |
| 2023 | Validation | 31 July 2022 | 31 October 2022 |
| 2024 | Validation | 31 July 2023 | 31 October 2023 |
| 2025 | Recalibration | 31 July 2024 | 31 October 2024 |
| 2026 | Locked retrospective test | Reuse 2025 fits | No refitting |
| 2027 | Conditional prospective study | Reuse 2025 fits | No refitting |

Each row covers January through December. Expanding training windows preserve time order. For scoring, a label will be the latest verified version released by the end of the 90th day after the period closes. We will exclude labels without an eligible version. Training labels must also have matured by the stated cutoff. Each historical training row will use inputs reconstructed at its own issue time.

The earliest 2025 issue preceded maturity of the last 2024 validation label. We will therefore store all candidate predictions at each 2025 origin independently of selection, then retrieve the selected series only after 31 March 2025. Recalibration labels cannot influence that choice. This design separates historical reconstruction from evidence that a forecast was actually issued.

> **Registration disclosure.** 2026 outcomes already existed at registration, but the project had neither assembled nor scored them. The dated repository record documents the design. External registration remains pending.

## Surveillance eligibility and issue dates

The intended sources are Malaysia’s Ministry of Health and the Directorate General of Health Services in Bangladesh. Each participating country must supply evidence of provenance, case definition, publication delay and permitted reuse. We will check version history, event versus reporting date, assignment of geography, deduplication and changes to classification. We require at least five comparable seasons in Malaysia. We will retain stable units and document any aggregation to a common parent. Overlapping case categories will never be added together.

Bangladesh requires verified division-month totals. We will distinguish admissions from notifications. Comparisons require three distinct earlier, released observations for the same division and calendar month. Continuous history from January 2020 could supply three matching observations for a 2023 target. However, the seasonal baseline also needs 30 historical forecast errors per lead. No training month through July 2022 could meet the three-season requirement with a 2020 start. We will seek comparable earlier records and check both requirements separately. With eight divisions and complete history from 2019, at most 56 such errors would be available for the first fold. We will keep unsupported analyses exploratory. Unusable data will trigger the Malaysia-only alternative. Every comparison retains the three-season requirement, including week 53, for which only earlier week 53 observations qualify.

We will preserve missing periods and reject negative counts, unresolved duplicates and invalid dates. A stratified manual audit will cover extracted reports by year, area and layout. Failed cells count as errors. If the error rate exceeds 2%, we will keep only independently cleared years. We will report exclusions by reason, area and lead.

## Inputs available at issue

Issue time is the final second of the local week or month, using Kuala Lumpur or Dhaka time. Cross-country comparisons use the earlier UTC instant in both arms. A date-only publication enters the next local day. A report must pass both its verified delay and actual publication test. We will retain the latest eligible revision, four consecutive counts, their two- and four-period means, the age of the latest count and seasonal terms. A gap will invalidate the affected window.

We prepared retrospective [ERA5](https://doi.org/10.24381/cds.adbb2d47) summaries from Open-Meteo’s archive. Local daily weather is weighted using [WorldPop](https://doi.org/10.5258/SOTON/WP00839) pixel counts inside [geoBoundaries](https://www.geoboundaries.org/) polygons. We will require verified geographic, population and weather vintages. The period features are mean, minimum and maximum temperature, total precipitation and relative humidity derived from temperature and dew point. Weekly groups use lags 1–4, 5–8 and 9–12. Monthly inputs use three separate monthly lags. We sum rain and average the other summaries across each window.

For the distributed lag model, zero denotes the latest released period. A delay shifts all its lags together. We will log the shift. The proposed operational rule would require both seven days after period end and the day after verified release of all hours. It awaits review. An undated archive cannot establish historical availability.

## Forecast distributions and model selection

Each horizon will have its own model. We will estimate 23 count quantiles at probabilities 0.01, 0.025, 0.05 through 0.95 in steps of 0.05, 0.975 and 0.99. We will record crossings before sorting and clip negative predictions at zero. All transformations, area effects and spline knots will be estimated within the eligible training window. We will fix the random seed at 42.

The seasonal reference uses the most recent eligible value for the same area and seasonal slot in an earlier year. It measures how much skill a model adds to a recurring seasonal pattern. Persistence uses the last available observation. The historical mean averages previous matching seasons. We will add quantiles of signed errors from earlier simulated issues to each baseline, requiring 30 training errors per country, resolution, horizon and baseline.

| Candidate | Model assumptions and settings |
| :--- | :--- |
| Negative binomial regression | A log link and estimated overdispersion allow the variance to exceed the mean. Include area effects, one or two pairs of seasonal harmonics, and two or four log-transformed counts using log(1 + count). Fit with and without weather. |
| Distributed lag nonlinear model | A negative binomial additive model uses temperature and rain cross-bases at lags 0–12 weeks or 0–3 months. Natural cubic bases have 3 or 4 exposure and 2 or 3 lag degrees of freedom. Fit smooth terms by restricted maximum likelihood using dlnm and mgcv [@dlnm2010; @wood2011]. |
| Pooled LightGBM | Fit separate quantile losses with 7 or 15 leaves, learning rates 0.03 or 0.07, 150 or 300 trees and minimum leaf sizes of 20 or 50. Use all rows and features with L2 penalty 1, with and without weather [@lightgbm2017]. |
| Fixed ensemble | Give the three weather models equal weight at each probability. Require every member. The average quantile need not equal a quantile of a mixture of distributions. |

We will select settings by mean relative score across the two validation years, weighting each year equally. Exact ties follow grid order. We will compare matched weather and case-history settings, then independently tuned alternatives. We will report failures and withhold candidates with incomplete predictions.

For potential use at each lead, LightGBM must beat the distributed lag model to qualify separately. Among eligible candidates we favour the lowest score, breaking ties in favour of the distributed lag model and then the ensemble. If none improves on seasonal naive, we retain that reference. This choice does not change the primary statistical comparison.

## Accuracy, uncertainty and warning performance

Weighted interval score (WIS) rewards narrow forecasts while penalising observations outside their intervals [@bracher2021-b8b585; @bracher2022-f409c8]. For a central interval [L, U] with excluded probability α, let *d* be the distance of the observed count *y* from the interval, zero inside it. The interval score is IS = U − L + 2*d*/α. For median *m* and eleven central intervals we calculate

> **WIS = (0.5 × |y − m| + Σ (α/2) × IS) / 11.5.**

We will divide the model mean by the seasonal mean across identical eligible area-target pairs. Values below one favour the model. If the reference mean is zero, we will report the raw scores and paired difference and leave the ratio undefined. We will report the mean absolute error of the forecast median, WIS components, inclusive coverage and mean width at 50% and 90%. Weekly and monthly scores remain separate.

### Adjustment and dependence

Where the validation coverage of a 90% interval pooled across both years falls below 80%, we will assess a widening-only adaptation of conformal quantile calibration [@cqr2019]. For each model, country, frequency and lead, eligible 2025 pairs must have matured and been released by the earlier of the day before issue and 31 March 2026. For each interval we will expand both bounds by the ordered calibration distance at rank ⌈(n + 1)(1 − α)⌉. We preserve the median, enforce nesting outwards and clip lower bounds at zero. Unsupported ranks remain unadjusted. We require 19 pairs for adjusted 90% coverage and will withhold unsupported calibrated alerts. We will show unadjusted and adjusted scores together. Serial dependence limits any coverage guarantee.

We will show both validation years and estimate exploratory 95% percentile intervals with 2,000 paired circular block resamples. Eight-week or two-month blocks preserve nearby dates. We will resample dates jointly across models, areas and leads within each year and contiguous run. We require both validation folds, five non-overlapping blocks per contributing year, distinct paired scores and finite ratios. Other evaluation years will be analysed separately. We will record suppressed intervals and reasons.

### Warnings and episodes

An event exceeds the expanding same-season mean plus two sample standard deviations. We will integrate the mass strictly above the threshold using linear quantile interpolation and constant tails. An alert requires probability ≥0.50. We will report the Brier score, five equal-width reliability bins, sensitivity, false-positive rate and fraction of alerts that are false. Empty denominators stay undefined. Consecutive lead-one events form an episode, broken by missing periods. We will count missed onsets and measure median warning time from the earliest preceding alert targeting each onset. Fewer than ten episodes allow descriptive reporting only.

## Transfer and explanatory analyses

Transfer requires compatible calendar-month totals or complete daily observations that can be summed exactly. We will never split weekly counts between months. Both directions use the same destination targets, deadlines, denominator versions and common predictors. We will examine one- and two-month leads. The model uses log(1 + cases per 100,000), seasonal harmonics, weather and lagged rates, omitting area identifiers. We will report the proportion of values outside each source training range, retain extrapolations and invert predictions to nonnegative destination counts for scoring.

| Comparison | Information permitted |
| :--- | :--- |
| Frozen source | Train and select solely within the source. Apply the unchanged model to destination predictors available at issue. |
| Local recalibration | Fit a destination intercept and nonnegative slope from the frozen median to observed log rates, using at least 20 eligible 2025 pairs and a varying predictor. Apply the map to every quantile. |
| Local retraining | Repeat selection within the destination using the same family, training windows and information deadlines. |

We will compare each arm against the same local seasonal reference and report changes from the frozen source, widths and coverage. A mismatch in endpoint prevents a cross-country claim. If Bangladesh is unusable, the alternative holds out one eligible Malaysian state at a time. A revised title would require author approval.

### What changes a forecast?

For held-out predictions we will group signed TreeSHAP contributions to the fitted median by variable and lag before averaging absolute values. We will use up to 256 training rows as background, examine ensemble components and compare rankings with distributed lag responses [@trees2020]. Accumulated local effects for temperature and rain will use ten quantile bins within training support, combining bins with fewer than ten held-out observations [@ale2020]. We will use paired block bands and flag ties, invariant rankings and limited support.

We will examine Spearman correlations and top-five Jaccard overlap across countries, compare rankings by season and event status, permute feature groups in blocks within area and season 30 times and refit after shuffling training labels. Sensitivities include one and two extra reporting periods, thresholds of one or 1.5 standard deviations, comparable ERA5-Land vintages and exclusion of 2020–21 with affected windows removed. Settings will remain fixed.

For Malaysian four-week and Bangladeshi one-month examples, we will select up to three true alerts and false alarms per class by decreasing probability and misses by increasing probability. Ties follow target date, area and issue date. We will explain the full probability function at a fixed threshold with 100 training draws and 128 permutations, checking additivity. Median effects will be presented separately. These analyses describe model behaviour and cannot identify causal effects.
