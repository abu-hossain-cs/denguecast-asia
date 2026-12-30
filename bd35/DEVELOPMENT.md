# Bangladesh · Development results, 2024–25

**Protocol v3.5 · 30 December 2026.** We reused the v3.4 history-only predictions for 64 reporting hospital districts. All figures below describe retrospective hindcasts using final data with simulated information cutoffs. A district is the reporting hospital’s location. All counts of alerts and busy weeks refer to paired district–issue–lead decisions. Different leads can target the same week.

## Data, weather and forecast scores

The bounded v1 extract had 436,484 dated records plus 65 coordinates. All ten manifest source fingerprints matched the registry, all extract fingerprints and row counts matched, and the district-series fingerprint matched its earlier independent record. In the fixed source audit Claude visually checked 100 sampled rows and then listed a purposive subset of 20. The author personally checked those 20. The separate records had zero confirmed disagreements. The selected subset and shared source images limit what that result establishes.

Two initial 2024 lead-one GLM solver attempts failed. The original development team reran all final negative binomial fits using damped Newton iterations in a QR basis, with unchanged likelihood and dispersion updates. This amendment reuses those predictions.

The 2024 rule compared 8,768 matched decisions. Weather raised ensemble log WIS from 0.3324 to 0.3577. The ratio was 1.0762 [1.0092, 1.1558]. Busy-week Brier rose by 0.0031 [−0.0036, 0.0159]. The option failed the fixed rule despite complete matched weather support. History alone was retained. All 8,768 observed labels met the 29-day simulated cutoff. The last target was 22 November and matured on 21 December 2024, before 3 January 2025 at 07:00 in Bangladesh. Of 11,008 scheduled rows, 1,536 lacked inputs and 704 more lacked complete outcomes. Missing outcomes supplied no errors. This is a clock check. There is no independent timestamp-confirmed series.

In 2025, 2,048 of 11,264 scheduled rows lacked inputs. Of 9,216 forecasts, 704 lacked complete outcomes and 8,512 were scored. The seasonal reference reduced matched support to 7,808. The ensemble **did not demonstrate an improvement** over persistence. Differences below are candidate minus reference, with paired eight-Friday 95% intervals. Negative favours the candidate.

| Development comparison | Pairs | Candidate | Reference | Difference | 95% interval |
|---|---:|---:|---:|---:|---:|
| Ensemble vs persistence, log WIS | 8,512 | 0.3764 | 0.3739 | +0.0025 | −0.0943 to +0.1087 |
| Ensemble vs seasonal, log WIS | 7,808 | 0.3602 | 0.5683 | −0.2080 | −0.2623 to −0.1548 |
| Ensemble vs four-week mean, log WIS | 8,512 | 0.3764 | 0.4322 | −0.0558 | −0.2473 to +0.1050 |
| LightGBM vs persistence, log WIS | 8,512 | 0.3407 | 0.3739 | −0.0332 | −0.1003 to +0.0309 |
| Ensemble vs persistence, raw WIS | 8,512 | 14.019 | 8.380 | +5.639 | −1.494 to +14.903 |
| Ensemble vs persistence, Brier | 8,512 | 0.0913 | 0.0698 | +0.0215 | −0.0091 to +0.0643 |

The other log WIS estimates were 0.3882 for the negative binomial GLM and 0.4619 for the GAM. LightGBM had the lowest observed score and was named as a secondary comparison after these results became known. The ensemble remained primary. No local model beat all three references after BY correction. Nominal 90% ensemble coverage was 82.6% [77.3%, 87.1%], against 92.2% for persistence. Higher-volume districts had larger ensemble log WIS by 0.1579 [0.0886, 0.2215]. Dhaka minus the others was +0.0537 [−0.0327, 0.1383]. Neither extra delay, the longer label clock, zero exclusions, the common target mask nor removing Dhaka resolved uncertainty against persistence.

## Alerts and monthly over-forecasting

| Rule | Alerts | TP | FP | FN | TN | Sensitivity [95%] | False alarm fraction [95%] | Brier |
|---|---:|---:|---:|---:|---:|---|---|---:|
| Ensemble | 2,367 | 1,338 | 1,029 | 139 | 6,006 | 90.6% [72.9, 94.3] | 43.5% [13.9, 55.1] | 0.0913 |
| Persistence | 1,126 | 926 | 200 | 551 | 6,835 | 62.7% [48.1, 76.7] | 17.8% [9.8, 24.7] | 0.0698 |

With the same 1,477 busy-week decisions, the ensemble caught 412 more and produced 829 more false alarms. Brier is equally weighted by district within lead, then by lead. Confusion ratios use pooled counts. The highest ensemble bin averaged 92.0% predicted and 72.2% observed. Of 56 onsets with complete support, 52 had an alert. Four were missed, 79 potential starts were censored and 54 lacked complete lead coverage.

| 2025 target-end month | Paired | Events | Ensemble alerts | Persistence alerts | Ensemble mean p | Observed | Mean signed median error, ensemble / persistence |
|---|---:|---:|---:|---:|---:|---:|---:|
| July | 640 | 158 | 272 | 95 | 43.2% | 24.7% | +19.58 / −5.49 |
| August | 1,280 | 436 | 930 | 347 | 67.2% | 34.1% | +65.61 / +1.64 |
| September | 768 | 372 | 618 | 276 | 72.4% | 48.4% | +55.61 / −13.02 |

Each monthly mean weights paired decisions equally. Signed median error is the average forecast median less observed weekly reported hospital admissions. The ensemble over-forecast in all three months. By **issue month**, separately, July, August and September had 674, 878 and 493 alerts versus 319, 442 and 389 events. The ensemble probability gaps by issue month were +29.8, +31.7 and +10.7 percentage points. These descriptive checks were prompted by the 2025 results. No recalibration was applied.

## Previous-year decision error

All 8,512 paired rows entered both M0 and MH. There were 1,168 errors and 7,344 correct decisions. The 2024 history comprised 589 errors in 8,768 paired rows. The 2025 history frozen for later use contains all 8,512 paired rows. All observed labels matured by 20 December 2025. These are simulated cutoffs. The work was actually performed on 30 December 2026.

| Diagnostic | Independent reviewer, approximate | Reproduced | Interpretation |
|---|---:|---:|---|
| v3.4 within-year H | −0.564 | −0.563889 | 6,208 paired fit rows, 1,165 errors |
| After subtracting block-by-lead H means | −0.10 | −0.104755 | Same earlier eligible rows |
| Previous-year H | +0.056 | +0.055632 | Difference −0.000368 |
| Fixed 2024, resampled 2025 | −0.18 to +0.13 | −0.14755 to +0.13655 | Endpoints differ by +0.03245 and +0.00655 |
| Independently resampled years | — | −0.18964 to +0.17779 | Uncertainty in both history and fit |

The attenuation is consistent with substantial calendar variation. It cannot identify a unique seasonal cause. Both bootstrap versions used 4,996 of 5,000 draws. Four had only 24, 25, 25 or 29 errors. We retained the 30-per-class rule. We refit the training scaler and penalised warning model in each valid draw. The reviewer’s exact resampling implementation was unavailable, so the interval discrepancy remains unexplained. A second calculation with direct penalised likelihood agreed on all three point estimates to within 0.000001. Raw prior-year r gave +0.0269 and strengths 4 and 16 gave H coefficients +0.0603 and +0.0502. These are standardised coefficients. Neither coefficient size nor sign establishes later performance.

| Lead | 2024 paired / errors | 2025 paired / errors | District Spearman ρ | 95% interval | Valid draws |
|---|---:|---:|---:|---:|---:|
| 1 | 2,240 / 115 | 2,176 / 236 | 0.1227 | −0.2096 to 0.2688 | 4,997 |
| 2 | 2,176 / 133 | 2,112 / 286 | 0.0409 | −0.2496 to 0.2038 | 4,999 |
| 3 | 2,176 / 157 | 2,112 / 311 | 0.1237 | −0.1586 to 0.2715 | 5,000 |
| 4 | 2,176 / 184 | 2,112 / 335 | 0.0286 | −0.1796 to 0.1659 | 5,000 |

All 64 districts contributed at each lead. The observed range rounds to the reviewer’s 0.03–0.12. All intervals included zero. The pooled rates produced the same ranking here. The same comparison for the next pair of years remains sealed.

## Withholding

| Version | Retained | Errors / kept | Districts losing any / all | Withheld busy decisions | Effective sensitivity |
|---|---:|---:|---:|---:|---:|
| No withholding | 8,512 (100%) | 1,168 / 8,512 (13.72%) | 0 / 0 | 0 | 90.59% |
| Prior-year standard | 3,547 (41.67%) | 446 / 3,547 (12.57%) | 49 / 27 | 653 | 51.93% |
| Prior-year strict | 3,316 (38.96%) | 415 / 3,316 (12.52%) | 49 / 32 | 703 | 48.61% |
| Strict plus 0.10 margin | 3,165 (37.18%) | 341 / 3,165 (10.77%) | 63 / 32 | 728 | 47.60% |
| Strict plus 0.20 margin | 3,010 (35.36%) | 254 / 3,010 (8.44%) | 63 / 32 | 772 | 45.36% |
| v3.4 within-year standard | 48 (0.56%) | 2 / 48 (4.17%) | 64 / 53 | 1,431 | 3.11% |

The prior-year standard policy retained decisions in 37 districts and counted withheld events as missed. Retained error had a wide interval [1.82%, 27.46%] conditional on the 2024 decisions. The unfiltered error interval was [1.66%, 29.52%]. Retained log WIS was 0.4080, raw WIS 13.7643 and Brier 0.0825. Different retained populations preclude a claim of improved safety. The within-year diagnostic has insufficient retained support for an interval.

## Explanation reliability and boundaries

Each raw LightGBM median explanation had 20 development refits. Mean instability was 0.216 for hits, 0.241 for false alarms, 0.132 for misses and 0.102 for correct negatives. Grouped importance versus permutation ranks for the ensemble probability were 0.5, −0.5, −1 and −1 across the four leads. There were only three groups. The MI coefficient was +0.416 in 2025. No in-sample warning score is offered as later evidence. SHAP describes model output and cannot establish causality.

The 2024 option and endpoint were selected with prior data inspection as disclosed in the protocol. The 2025 result prompted this amendment. Differences across annual model versions, unobserved reporting revisions, missing weeks, referral patterns, one development transition, few independent calendar blocks and weak rank persistence limit transfer. All later error Brier contrasts and the four-member Holm family remain unevaluated.
