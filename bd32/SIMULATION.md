# Synthetic diagnostic for the decision-error benchmark

**Only simulated decisions.** The purpose is to detect a misleading contrast before using any observed forecast performance. Here, lower Brier is better. The reported change is the augmented model minus M0, or r minus m for the secondary diagnostic. Both models for an incremental comparison see the same training rows. The score uses a separate, fresh generated panel with no real dates or district identifiers.

| Scenario | Comparison | Reference Brier | Candidate Brier | Mean change | 95% Monte Carlo interval for the mean | Share favouring candidate |
|---|---|---:|---:|---:|---|---:|
| No extra information | MH vs M0 | 0.176138 | 0.176153 | +0.000015 | +0.000011 to +0.000019 | 38.2% |
| No extra information | r vs m | 0.195218 | 0.184599 | −0.010619 | −0.010740 to −0.010498 | 100% |
| Persistent hidden variation | MH vs M0 | 0.190309 | 0.166380 | −0.023929 | −0.024174 to −0.023683 | 100% |
| Persistent hidden variation | r vs m | 0.207422 | 0.170124 | −0.037298 | −0.037618 to −0.036978 | 100% |

Under the null, pooled history can recover known district differences the peer-only reference omits. It wins every replication against that reference. Once M0 accounts for those differences, history incurs a small average cost. Under the positive control it carries information about an omitted, persistent source of error. The two added variables in the study are evaluated separately. This simulation checks the history contrast only. No empirical claim follows about the value of SHAP or the reliability of real warnings.

## Reproduction and scope

* Use 500 independently seeded replications per scenario, seed 32042 and common draws across the two scenarios. Each replication has 64 fictional districts, four leads and 44 synthetic training issues using the same day offsets as 2025, followed by a fresh 44-issue evaluation panel. Recompute estimates and logistic fits in every replication. The panel is balanced, so the mean is also the equal-lead mean of equal-district averages.
* Generate a volume V uniformly between 1 and 51 for each district. Generate a frozen fraction F uniformly between 0.04 and 0.58 and a standard normal hidden effect U for each district-lead. These are synthetic predictors, never calculated from the evaluation panel. On each issue draw u uniformly between 0.03 and 0.49. Use p = 1−u with probability F and p = u otherwise. Draw a binary wrong decision W with logistic linear predictor −2.1 + 3u + 0.12(h−1) + 0.018(V−26) + 3.8(F−0.31) + sU. Set the event to the forecast decision if correct and its opposite otherwise.
* With s = 0 the entire conditional error mechanism lies in M0. Given M0 inputs, past outcomes carry no new information. With s = 1 the hidden effect persists into the next panel. Forecast probabilities need not be calibrated. The exercise checks incremental information about W, not realism of reported hospital admissions.
* Compute r for training in four-Friday expanding blocks from earlier mature labels only. At the end use the full mature training history for the independent panel. No post-fit outcome enters a predictor. No hyperparameter choices were made using the result. The software check requires the null Monte Carlo interval within ±0.0005 and the positive upper limit below zero. These checks set no threshold for study findings.
* The 95% Monte Carlo intervals use mean ±1.96 times the sample standard deviation of replicate changes divided by √500. The [CSV](evidence/simulation.csv) also reports the empirical 2.5th and 97.5th percentiles of individual changes. These intervals describe simulation precision only. Real-data analyses require the calendar block procedure in §8. The generated panels have complete coverage and simple dependence. Other mechanisms may behave differently.

From the repository root run `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run --locked python bd32/simulate.py`. Compare standard output with the linked CSV. The [generator](../src/denguecast/bd32_synthetic.py) calls the same [warning functions](../src/denguecast/bd32.py) as the gated development adapter.
