# Synthetic seasonal checks • protocol v3.3

**All 12 controls passed.** This exercise uses generated errors in fictional districts. It provides no estimate of performance on reported hospital admissions.

Each entry gives the mean paired change in wrong-decision Brier score and its 95% Monte Carlo interval over 500 replicates. Change is candidate minus the same M0 on a fresh generated panel. Negative values favour the added predictor. The two candidate models differ only in their history input.

| Amplitude | District signal | M0 Brier | Raw r change [95%] | MH change [95%] | MH wins | Check |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0.1761382 | +0.0000148 [+0.0000105, +0.0000190] | +0.0000134 [+0.0000097, +0.0000171] | 35.8% | PASS |
| 0 | 0.3 | 0.1775912 | -0.0009266 [-0.0009542, -0.0008991] | -0.0009675 [-0.0009946, -0.0009403] | 100.0% | PASS |
| 0 | 1 | 0.1903089 | -0.0239286 [-0.0241739, -0.0236832] | -0.0245545 [-0.0247989, -0.0243101] | 100.0% | PASS |
| 0.25 | 0 | 0.1779006 | +0.0000872 [+0.0000746, +0.0000998] | +0.0000116 [+0.0000079, +0.0000152] | 41.8% | PASS |
| 0.25 | 0.3 | 0.1792924 | -0.0004478 [-0.0004828, -0.0004128] | -0.0008976 [-0.0009242, -0.0008710] | 100.0% | PASS |
| 0.25 | 1 | 0.1915875 | -0.0213558 [-0.0216072, -0.0211045] | -0.0242966 [-0.0245384, -0.0240548] | 100.0% | PASS |
| 0.5 | 0 | 0.1812143 | +0.0009012 [+0.0008479, +0.0009544] | +0.0000220 [+0.0000171, +0.0000270] | 38.0% | PASS |
| 0.5 | 0.3 | 0.1824880 | +0.0013677 [+0.0012930, +0.0014424] | -0.0007823 [-0.0008076, -0.0007571] | 100.0% | PASS |
| 0.5 | 1 | 0.1939544 | -0.0147411 [-0.0150216, -0.0144606] | -0.0235494 [-0.0237861, -0.0233126] | 100.0% | PASS |
| 1 | 0 | 0.1915868 | +0.0103384 [+0.0100608, +0.0106160] | +0.0000736 [+0.0000653, +0.0000819] | 20.4% | PASS |
| 1 | 0.3 | 0.1925474 | +0.0136641 [+0.0133580, +0.0139701] | -0.0004449 [-0.0004639, -0.0004258] | 99.0% | PASS |
| 1 | 1 | 0.2013665 | +0.0108394 [+0.0104185, +0.0112603] | -0.0208705 [-0.0210864, -0.0206547] | 100.0% | PASS |

The 500 streams are shared across the 12 scenarios to support paired comparison. The intervals quantify simulation error in each mean. They do not measure the uncertainty of an observed Bangladesh forecast. MH wins gives the share of runs in which MH beat M0.

* At zero district signal, MH performed slightly worse on average in all four scenarios. Every interval stayed within the fixed tolerance of ±0.0005. There was no systematic gain.
* At nonzero signal, MH improved on M0 in all eight scenarios. Raw r was worse than M0 at amplitude 0.5 with signal 0.3 and at amplitude 1 with either nonzero signal.
* At amplitude 1 and signal 0.3, the raw-r addition raised Brier by 0.0136641. The paired log-odds difference lowered it by 0.0004449. The smaller gain here than under zero seasonality illustrates that centring does not eliminate all seasonal effects.

The [control plan](CONTROL_PLAN.md) describes generation, cutoffs, repeat counts and decision rules. The [full CSV](evidence/seasonal.csv) includes absolute scores, paired differences, intervals and both win fractions. The two original zero-season scenarios reproduced the v3.2 benchmark and raw-r means to their archived precision. Rerunning with four instead of six workers reproduced the full CSV byte for byte. The simulation did not use observed inputs or reserved outcomes.
