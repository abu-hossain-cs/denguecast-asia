# Empty reporting tables and figures • protocol-v3.1

Populate only from authorised future result files. Keep the reserved retrospective window and the proposed prospective stream separate. No simulation or design audit is a forecast result. Report unavailable estimates with a reason. All calendar and weighting rules refer to [protocol-v3.1](PROTOCOL-v3.1.md).

## Flow and event definitions

| Window | Lead | District | Definition | Scheduled | Absent target | Input gap | Zero flag | Eligible | Events | Non-events |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

Use P75 busy week, P90 and surge in separate panels. Include patient carryover, cumulative inconsistencies and a separate broad-exclusion analysis. Preserve incomplete weeks.

## RQ1 • primary log-scale WIS and secondary raw WIS

| Window | Lead | District | Model | Reference | Pairs | Mean log-scale WIS | Difference and paired 95% interval | Ratio | Adjusted p |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

| Model | Lead | Pairs | Raw WIS | Raw difference and interval | MAE | 50% coverage | 90% coverage | Interval widths |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

| Weather pair | Lead | Matched fraction | Log-scale WIS with | Without | Ratio and upper limit | Busy-week Brier change | Decision |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## RQ2 • decision reliability and lost coverage

| District | Lead | Metric | x | n | Raw rate | Wilson 95% | Peer rate | Partially pooled | Block 95% | Valid draws |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

Give sensitivity, false alarm fraction, false positive rate and decision error separately. Show missing or sparse support explicitly. No district letter grade.

| Lead | Event definition | Busy-week or sensitivity event Brier | Calibration bin | Observed fraction | TP | FP | FN | TN | Episodes missed | Advance time |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

| Lead | Wrong-decision Brier using prior pooled error | Peer-only Brier | Paired difference and 95% interval | Holm p |
|---|---|---|---|---|
| | | | | |

| Policy | Group | Pairs | Retained | Districts losing any / all | Withheld events | Error | Log-scale / raw WIS | Sensitivity with withheld events as misses |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## RQ3 • stability and incremental error prediction

| Output | Decision class | Season | Refits | Rows | Rank correlation | Top-two overlap | Sign stability | Permutation loss |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

| Warning model | Exclusions | Brier | Difference and 95% interval | ROC area | Average precision | Calibration |
|---|---|---|---|---|---|---|
| | | | | | | |

**Figure plan.** Show paired log-scale WIS differences by lead alongside raw WIS. Then plot prior partially pooled error against later observed error, and conditional error against retained fraction with district losses. For explanations, plot same-output stability versus decision class with the common-row change in error Brier. Keep Dhaka and volume strata visible. Leave every panel empty until analysis.
