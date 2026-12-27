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
