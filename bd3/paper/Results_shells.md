# Reporting shells • separate from the manuscript

Only populate from versioned, approved evaluation records. Keep estimation periods separate. No model outcomes are present. Blank cells are deliberate. Use an explicit reason code for every unavailable or suppressed estimate at analysis. No synthetic examples belong here.

## Flow and support

One row per evaluation window and lead. Show overlaps among missingness reasons separately to reconcile scheduled and scored denominators.

| Window | Lead | Scheduled | Missing target | Late input | Missing feature | Ineligible reference | Failed fit | Paired rows | Districts |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

## RQ1 • accuracy

The primary row compares ensemble with persistence. Report equal-lead WIS differences, paired intervals, and denominators first. Add all baseline and local contrasts. Use the validation table to document the weather decision, regardless of direction.

| Window | District | Lead | Candidate | Reference | Pairs | WIS | WIS difference | 95% interval | Ratio | Adjusted p |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

| Model | Matched support | With weather WIS | Without WIS | Ratio interval | Brier difference | Rule outcome |
|---|---|---|---|---|---|---|
| | | | | | | |

## RQ2 • calibration, alerts and abstention

Report A and B separately alongside the unsupported stratum. Give bin-level calibration and interval widths before interpreting warning performance.

| District | Lead | Grade | Eligible | WIS | MAE | 50% coverage | 90% coverage | Mean widths | Brier |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

| Grade | Lead | Probability bin | Pairs | Mean p | Observed fraction | Interval | Suppression |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

| Policy | TP | FP | FN | TN | Sensitivity | False alarm share | False positive rate | Episodes missed | Median advance |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

| Policy | Group | Eligible | Retained | Partial or lost | All coverage lost | Withheld events | Error | Sensitivity including withheld | Interval |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Report grade and fairness differences for Dhaka versus the other reporting districts and above-median versus lower-volume districts. Include standardised WIS, missingness and event denominators. Define the reference group for every difference.

## RQ3 • explanation audit

| Output | District or season | Decision class | Refits | Rows | Rank agreement | Top-two overlap | Sign retention | Permutation loss | Failed checks |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

| Error rule | Window | Eligible | Excluded | Brier | Paired difference | 95% interval | ROC area | Average precision | Calibration |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

## Figure templates

![Unpopulated analysis panels](Figures.svg)

A. Paired skill by lead, with the same panel repeated by district and reference. Show zero difference and block intervals after fitting.

B. Mean estimated alert probability against observed frequency. Add the identity line only as a reference and show the number of observations behind each point.

C. Error versus retained fraction for each withholding rule. Label the number of districts without service. Facet by volume and geography.

D. Rank agreement between matched explanations, grouped by season and decision category. Annotate sparse strata, use separate panels for median and event probability, and distinguish refits from permutations.

## Writing order

1. Reconcile scheduled, observed and matched rows. Identify which predictions require simulated cutoffs.
2. Describe the primary estimate and precision before local comparisons. Include losses. Report weather validation independently.
3. State both alert denominators and the number of excluded districts. Give censored episodes separately.
4. Compare explanation repeatability and additional error-warning value on identical rows. Limit interpretation to the fitted system.
5. Separate retrospective from prospective results. Describe sensitivity to delays, missing reports and multiplicity. Declare departures before interpretation.
