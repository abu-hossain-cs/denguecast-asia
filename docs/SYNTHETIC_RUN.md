# Synthetic-only integration run

The Part A commands generate fictional observations in memory. They have no surveillance-file argument and no release switch. They must not be used to interpret disease burden. The richer fixture extends to 2010 solely to exercise the three-season comparator and 30-error minimum. It has six invented areas per country. The weekly and monthly fixtures are independent. The earlier Stage 4 miniature fixture tests raw reporting formats separately.

Use Python 3.12 and the locked uv environment. For the distributed lag model put Rscript on PATH with dlnm and mgcv installed. The local integration run used R 4.6.2, dlnm 2.4.10 and mgcv 1.9-4 from conda-forge. Use one BLAS and OpenMP thread per process.

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m denguecast.models.experiment --out .local-review/synthetic --workers 2
uv run --locked python -m denguecast.models.experiment --out .local-review/full --grid --workers 2
```

Use fresh output directories. The first run uses the first registered setting for each family. The second covers all four GLM configurations with and without weather, four distributed lag combinations and sixteen tree settings with and without weather. No root option changes eligibility. Candidate predictions are archived per fold before validation-only selection. Audit logs contain configuration, predictor signature, seed, revision, input checksums, crossings, exclusions, tied-baseline decisions, uncertainty checks and calibrated interval availability. Treat all local outputs as software fixtures.

The GLM uses iterative moment estimation of negative binomial dispersion. The R GAM uses negative binomial REML with cubic natural exposure and lag bases, cyclic seasonality and area effects. The 23 separate LightGBM fits use deterministic CPU quantile loss. Mean ensemble weights are fixed at one third. Sorting and nonnegative clipping precede scores. Conformal checks use only eligible 2025 releases, leaving the median fixed. The live job is absent and the test-year reader is never invoked.

## Transfer, diagnostics and release checks

After the full grid, run these commands from the project root. Keep all paths private and point them only to the synthetic products above. The transfer command regenerates its own monthly fixtures. The report command creates the demonstration JSON independently of the website.

```sh
uv run --locked python -m denguecast.evaluate.checks .local-review/full .local-review/transfer transfer
uv run --locked python -m denguecast.evaluate.checks .local-review/full .local-review/stress stress
uv run --locked python -m denguecast.explain.report .local-review/full .local-review/deep
uv run --locked python -m denguecast.evaluate.receipt .local-review/full .local-review/deep .local-review/stress .local-review/transfer .local-review/deep/latest.json
```

To check the shipped site byte for byte, use `site/demo/latest.json` as the final argument. Library versions and floating point changes can alter hashes. Investigate mismatches before changing any distributed file. This command never writes a site. The [verification record](evidence/part_a.json) retains inventory and checksums only. The first exercise called the two transfer functions separately. The fresh reproduction uses the combined transfer command. Stress checks can be run as each task finishes, then written in task order.

Every candidate and selected array must be finite, ordered and nonnegative with 23 columns. The checker verifies all 24 task-year archives, matched no-weather settings, baselines, input digests, alert additivity, preview consistency and the expected experiment keys. No performance conclusion follows from any of these checks.

- Transfer includes two directions, two horizons, locally trained references and two as-of examples of destination adjustment. The within-country fallback checks one setting at one month across six held-out fictional areas.
- Both validation years contribute to paired resampling. Median TreeSHAP uses a training background. Split ranks preserve native tree decisions during the explanation step. Checks compare native predictions and reject failed additivity. ALE is evaluated on the first temperature and rain groups. Two designated tasks have deeper lag, event, block perturbation and shuffled-label checks. The 2024 perturbation exercise is a diagnostic.
- Fixed-threshold probability attributions use 100 training draws and 128 orderings. Only misses qualified for the two example sets. No other classes were substituted. No model or explanatory pattern has been validated on real data.
- Stress tests use the chosen settings without selection. Delays, event thresholds, an alternative synthetic weather field and excluded years are varied independently. The alternative field exercises code only. It cannot establish agreement with ERA5-Land.
- Use `python -m http.server 8080 --directory site/demo` for the local site. The static export shows September 2024 fictional issue dates. No background process can issue forecasts.

The receipt also repeats model choice from validation predictions and computes the four-lead weekly ratio with one common set of 2,000 paired date draws. It checks all 512 evaluation-calendar cutoffs against synthetic 2025 calibration rows, forcing the widening branch on an isolated 2025 vector. The later years supply dates only. There are no later outcomes or forecasts in this exercise.


## Verifying the selected predictions

After the shape, finiteness and ordering checks, the [bank audit](../src/denguecast/evaluate/bank_audit.py) checks the contents of the predictions. It recomputes the three empirical baselines from each training window and reconstructs the equal-weight ensemble. It checks the climate-free comparators against the matching grid positions and verifies that the selected arrays are exactly those saved in their candidate files. It repeats the grid search from the archived 2023 and 2024 predictions alone. The search rejects any additional year. The retained counts and file digests are for software verification.

Use the [calendar preflight](DATA_FEASIBILITY.md#calendar-feasibility-update--28-december-2026) to understand why the long synthetic fixture cannot establish real feasibility. The shortened fixture tests keep the target-season and training-error checks separate.

## Protocol v2.1 comparison

Use the full synthetic grid above, then run the following command once with a fresh output directory.

```sh
uv run --locked python -m denguecast.evaluate.secondary --bank .local-review/full --out .local-review/secondary --delays
```

The runner checks the original winner selections and paired predictions, refits the no-weather GAM and combines it with matched GLM and LightGBM quantiles. It checks the two validation years and stores 2025 vectors without scoring them. The extra-delay checks refit both arms at unchanged settings. The synthetic outputs test the code only. The primary comparison and its original receipt remain unchanged.

The separate availability fixtures in [test_amendment.py](../tests/test_amendment.py) exercise missing histories, delayed releases, label precedence and prospective refusal. The original bank uses fictional dated records. Any future historical analysis relying on either fallback must carry the text “retrospective hindcasts using final data with simulated information cutoffs”. Trace records belong outside the predictor columns.
