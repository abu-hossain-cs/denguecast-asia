# Empty reporting tables and figures • protocol-v3.5

Populate only from authorised future result files. Keep the reserved retrospective window and the proposed prospective stream separate. No simulation or design audit is a forecast result. Report unavailable estimates with a reason. All calendar and weighting rules refer to [protocol-v3.5](PROTOCOL-v3.5.md).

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

Give sensitivity, false alarm fraction, false positive rate and decision error separately. Show missing or sparse support explicitly. Keep all 64 districts in the coverage denominator.

| Lead | Event definition | Busy-week or sensitivity event Brier | Calibration bin | Observed fraction | TP | FP | FN | TN | Episodes missed | Advance time |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |

| 2025 development block | Lead | First issue cutoff | Scheduled | Missing or immature decision | No matched history | Missing M0 covariate | Entering rows | Wrong decisions | Correct decisions |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Retain eleven four-Friday blocks by lead, including gaps. These are reporting strata only. Use full 2024 history for every 2025 fit row and full 2025 history for the later comparison. Document the old within-year version separately.

| Later period | Lead | Common rows | M0 Brier | MH Brier | MH minus M0 and paired 95% interval | Holm p |
|---|---|---|---|---|---|---|
| | | | | | | |

| Later period | Lead | Common rows | M0 Brier | Raw-r addition Brier | Sensitivity difference and paired 95% interval |
|---|---|---|---|---|---|
| | | | | | |

| Later period | Lead | Common rows | Pooled r Brier | Peer m Brier | Secondary r minus m and paired 95% interval |
|---|---|---|---|---|---|
| | | | | | |

All three contrasts concern wrong decisions before withholding. Use only the first for the RQ2 member of the Holm family. M0 uses implied error, lead, volume and training event fraction. MH adds H = logit(c(r)) − logit(c(m)), clipping the same-cutoff rates separately to [0.001, 0.999]. Both rates come from the previous complete issue year. Freeze them for the entire next year. The raw-r addition is a sensitivity only. Keep the direct r versus m comparison descriptive. No later-performance cells are filled with development fits.

| Policy | Group | Pairs | Retained | Districts losing any / all | Withheld events | Error | Log-scale / raw WIS | Sensitivity with withheld events as misses |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## RQ3 • stability and incremental error prediction

| Output | Decision class | Season | Refits | Rows | Rank correlation | Top-two overlap | Sign stability | Permutation loss |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

Use M0 with the same predictors, matched to the 2025 MI fitting set. MI adds only instability. Report later pairs before withholding.

| M0 or MI | Exclusions | Wrong-decision Brier | MI minus M0 and 95% interval | ROC area | Average precision | Calibration |
|---|---|---|---|---|---|---|
| | | | | | | |

**Figure plan.** Show paired log-scale WIS differences by lead alongside raw WIS. Then plot prior partially pooled error against later observed error, and conditional error against retained fraction with district losses. For explanations, plot same-output stability versus decision class with the common-row change in error Brier. Keep Dhaka and volume strata visible. Leave every panel empty until analysis.


## Additional reserved outputs

Leave all cells below blank until authorised. The sole primary comparison remains ensemble minus persistence log WIS.

| Holm member | Paired n | Effect | Calendar 95% interval | Valid draws | Raw p | Holm p |
|---|---|---|---|---|---|---|
| Ensemble − seasonal log WIS | | | | | | |
| Ensemble − four-week mean log WIS | | | | | | |
| LightGBM − persistence log WIS | | | | | | |
| MH − matched M0 wrong-decision Brier | | | | | | |

| Year pair | Lead | Raw or pooled | Districts | Spearman ρ | 95% interval | Valid draws |
|---|---|---|---|---|---|---|
| 2025 → 2026 | | | | | | |

| Model | Target-end month | Issue month | Rows | Alerts | Busy weeks | Hits | False alarms | Misses | Sensitivity | False fraction | Brier | Mean probability gap | Mean signed error of median |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ensemble | | | | | | | | | | | | | |
| Persistence | | | | | | | | | | | | | |

| Policy source | Policy | Retained | All coverage lost | Retained error | Withheld events | Effective sensitivity |
|---|---|---|---|---|---|---|
| Prior-year support and rates | | | | | | |

| Sensitivity | Matched n | Earlier M0 Brier | Earlier MH Brier | Difference | Interval |
|---|---|---|---|---|---|
| v3.4 same-year fitting, 2025 rates frozen for later use | | | | | |

Plot lead-specific raw rank correlations with block intervals. Keep the two years on separate axes when showing district scatterplots. Use the prior-year policy for the main coverage curve. Display the old within-year result only as a labelled development comparison.
