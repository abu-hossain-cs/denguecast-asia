# Synthetic checks of previous-year history

**All 12 checks passed.** These are software and design checks using fictional panels. They provide no evidence of real-world predictive performance.

Each cell used 500 runs with 64 districts and four leads. A full 43-issue panel supplied history for a 44-issue fitting year. That fitting year then supplied history for a separate 44-issue scoring year. District effects persisted across panels. The seasonal effect on the log odds of a wrong decision peaked in August and was lowest in February. See the [plan](CONTROL_PLAN.md) and [full precision results](evidence/seasonal.csv).

The table shows change in mean wrong-decision Brier score versus M0, **multiplied by 1,000** for readability. Negative favours adding the feature. Brackets give paired Monte Carlo 95% intervals for the simulated mean. The raw rate is a sensitivity analysis.

| Season amplitude | District signal | Raw r change [95%] | Prior H change [95%] | H wins | Check |
|---:|---:|---:|---:|---:|---|
| 0 | 0 | +0.0216 [+0.0175, +0.0256] | +0.0185 [+0.0151, +0.0219] | 33.4% | Pass |
| 0 | 0.3 | −1.0852 [−1.1186, −1.0518] | −1.1943 [−1.2265, −1.1621] | 100.0% | Pass |
| 0 | 1 | −24.3471 [−24.6046, −24.0895] | −25.0302 [−25.2845, −24.7759] | 100.0% | Pass |
| 0.25 | 0 | +0.0233 [+0.0186, +0.0279] | +0.0197 [+0.0155, +0.0239] | 33.4% | Pass |
| 0.25 | 0.3 | −1.0798 [−1.1133, −1.0462] | −1.1882 [−1.2205, −1.1558] | 100.0% | Pass |
| 0.25 | 1 | −24.3473 [−24.6023, −24.0923] | −25.0185 [−25.2699, −24.7671] | 100.0% | Pass |
| 0.5 | 0 | +0.0214 [+0.0170, +0.0259] | +0.0175 [+0.0139, +0.0212] | 36.0% | Pass |
| 0.5 | 0.3 | −1.0684 [−1.1017, −1.0351] | −1.1731 [−1.2050, −1.1413] | 100.0% | Pass |
| 0.5 | 1 | −23.9543 [−24.2018, −23.7068] | −24.6049 [−24.8493, −24.3605] | 100.0% | Pass |
| 1 | 0 | +0.0192 [+0.0148, +0.0237] | +0.0165 [+0.0127, +0.0202] | 39.2% | Pass |
| 1 | 0.3 | −0.9586 [−0.9889, −0.9283] | −1.0625 [−1.0915, −1.0335] | 100.0% | Pass |
| 1 | 1 | −22.0833 [−22.3071, −21.8595] | −22.6688 [−22.8917, −22.4460] | 100.0% | Pass |

At zero signal the added term incurred a small penalty, with no systematic improvement. Every null interval stayed above −0.5 and had an upper bound from 0 to below 0.5 on this scale. In all eight informative scenarios the entire interval was below zero, including the strongest seasonality. The repeated samples share random streams across scenarios. The 6,000 runs should not be treated as 6,000 independent estimates of one common effect.

The generator holds the district signal constant across years. Changes in reporting, hospital use and the annual model vintage can weaken transfer in practice. The weak observed rank correlations make this distinction important.
