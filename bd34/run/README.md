# Bangladesh v3.4 · development only

These programs read the exact bounded district and weather deposit from 2022 through 2025 and the two private review records. They make no web requests. Keep this directory in the research branch. Keep the inputs, row predictions, fitted models and review records outside the repository.

## Verify or resume

Start from the research revision named in the private handover. Use Python 3.12 with the repository lock. Set W to a private directory outside the checkout containing District-review-Author-20.csv. Set Z to the protected ZIP and A to the original AI record. If restoring the full analysis archive, the run directory goes immediately inside W. Use the following Bash commands from the repository root, substituting the actual private directory.

```sh
umask 077
export W=/private/bd34
export Z="$W/Archive_BD_v1_2022_2025.zip"
export A="$W/District-review-AI-check.csv"
uv sync --locked
sha256sum -c bd34/SHA256SUMS
uv run --locked python bd34/run/resume.py
```

The input archive digest is `31e3914437f3fbe56c5049b02863be25a37b7d3f91cf809ec18ac28ff423a2d3`. The filename can change. Its contents cannot. The driver checks both review records, the older district prefix hash, synthetic controls, release registry, ZIP inventory, leading dates, row counts and hashes. The date reader requests 11 bytes through the first comma before requesting the remainder. The complete mixed-year release is outside the input contract.

The driver verifies a complete snapshot and returns. An interrupted run reuses completed forecasts and attribution arrays and rebuilds the tables and integrity checks. Each fit finishes with done.json and array writes use temporary files. Retain the original complete checkpoint if a file is damaged or a script changes. Re-run in a fresh directory from verified inputs. Do not trust an arbitrary third-party checkpoint. This program has no facility to extend the study calendar.

## Analysis path

1. **intake.py and forecast.py** verify the bounded extract, reconstruct Friday features and targets by date, fit lead-specific annual vintages, select the 2024 weather option, then generate 2025 out-of-time development predictions. Each 2024 training and validation comparison uses common rows. Thermal, humidity and rain inputs were complete. Missing admission weeks remain missing. No fitted predictor uses an observation from its own future. Score the prediction only after distribution construction.
2. **stability.py and probability.py** compute the raw median and ensemble event-probability explanations separately. The deterministic tree-path computation is compared to the existing independent TreeExplainer implementation on 12 rows per primary vintage and lead. An inverse-CDF cache for negative binomial quantiles is checked through the reconstruction of the original predictions. Time-varying permutations use complete four-Friday blocks by issue season. Unsupported swaps are omitted. A zero donor effect cannot identify a dominant direction.
3. **metrics.py** computes paired model contrasts, BY adjustments, diagnostic target exclusions, lead breakdowns and calibration. The eight-origin block draws are represented as origin frequencies to allow vectorised resampling. Four-week draws are sensitivity analyses. The 12-week version cannot support five blocks. The fixed holiday mask in holiday_dates.json records the 77 Bangladesh dates used from python-holidays 0.111, for 2022–25 only. It never predicts demand.
4. **reliability.py and sensitivity.py** derive peer rates, forward-only decision masks, episode timing and warning fits using the existing v3.4 gate. Keep actual missing forecasts separate from a decision to withhold. The end-of-year eligibility table has no role in earlier withholding. Sensitivity fits keep the history-only specification and are identified separately. Late observations that missed the simulated maturity date are excluded from estimation. Retrospective descriptive scores may include such targets and show the maturity count.
5. **explanation_report.py and extras.py** summarise the model outputs, including denominators and uncertainty, while retaining per-row files. **validate_run.py** checks the primary priors and time separation, reproduces the old support table, compares the weighted bootstrap against the prior implementation, reconstructs model quantiles, checks additivity, independently derives forward peer and local history and checks the weather choice on each diagnostic clock. It fails on any disagreement.

## Interpretation and scope

These are retrospective hindcasts using final data with simulated information cutoffs. Date-specific receipt histories are unavailable for the complete predictor set. The local timestamps in the availability table are reconstructed. They are not evidence of prior issuance. The event concerns the workload of reporting hospitals. Each district can occur at four leads, so pooled counts refer to decision opportunities. Episode onsets are distinct from repeated alerts. Forecast scores weight leads equally, districts equally within lead, and matched Fridays equally within district. Conditional confusion proportions use their named denominators. Unsupported intervals and comparisons remain empty.

The [decision record](../DECISIONS.md) explains the solver and evidence correction. The manuscript still reserves its later results. Never interpret a model coefficient, an in-sample warning fit or a SHAP attribution as evidence of future accuracy or causation. There is no live forecast.
