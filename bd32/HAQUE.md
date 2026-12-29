# What the Haque code already covers

[Haque et al., software deposit](https://doi.org/10.5281/zenodo.23928401) · [Zenodo files and licence](https://zenodo.org/records/23928401) · version 1.0.0 · published 4 November 2026 · reviewed 29 December 2026

**Full article still unread.** The [article](https://doi.org/10.1186/s12889-026-30204-3) is open access. We used its abstract and a separate static review of the authors’ code. We inspected the deposit README, the notebook sequence and selected implementation cells in all ten notebooks. We also searched the code sources across all 128 code cells. We neither executed these notebooks nor reviewed saved outputs as study results. The deposit documents the inputs but omits the processed analysis tables. No external code, model or data entered the study pipeline.

## Evidence by notebook

Numbers are **one-based positions in the notebook JSON**, including markdown cells. Some internal cell banners have different numbers. The [index](evidence/haque_index.csv) gives filenames, checksums, code-cell counts and source locators. The initial analysis is superseded. Stages 04A and 04B govern the final comparison according to the deposit README.

| Notebook | Positions | Evidence from implementation | Implication for the gap |
|---|---|---|---|
| 00 | 5, 7–8, 11, 14 | Builds a weekly panel and compares bottom-up and national methods. Includes SHAP and a two-week sensitivity that moves the forecast week by 14 days. | Do not describe multiple horizons or Bangladesh attribution as wholly new. Do not treat this superseded sensitivity as a final primary analysis. |
| 01 | 4–5, 7–9 | Monday–Sunday reporting weeks, one-week national targets, negative binomial additive fits with smoothed terms and 2024 selection. | A simple count-model comparison has precedent. Our clock and reporting unit must be explicit. |
| 02 | 6, 8–12 | Equal-budget LightGBM tuning, a 2024 parameter lock, a 13-origin expanding-window performance check and frozen 2025 forecasts. | Assessing model performance across origins differs from asking whether changing attributions predict future errors. |
| 03A | 5, 8–9 | Common-window additive refit, circular block intervals for paired wMAPE differences and HAC inference for absolute-error differences. | Dependence-aware comparisons are established. The question here concerns the outcome of a warning decision. |
| 03B | 4–6 | District fixed effects for compact NB2, development lag diagnostics and district strata based on cumulative reported hospital admissions from 2022–24. | Variation by hospital burden is an existing analysis. Control for volume and event frequency before attributing gains to local history. |
| 04A | 7–8, 11–15 | Fits national signed-residual intervals from 2024, assesses coverage at pre-2025 national P75 and P90, computes raw TreeSHAP, checks meteorological correlations and sums absolute contributions by feature family. | Neither quantile cutoffs nor grouped SHAP establish novelty. Our busy week is district-specific. Our instability measure tracks the dominant signed group across refits and is evaluated against later wrong decisions. |
| 04B | 7–11, 13–14 | Reconstructs locked national, naive and count comparators on the canonical panel, aligns observations, and implements paired block intervals, HAC comparisons and Holm adjustment. | These methods are precedents. Our primary forecasting measure is log-scale WIS. |
| 05 | 6–10 | Builds spatial weights and examines residual dependence with global and weekly Moran statistics, including sensitivity to adjacency. | Residual heterogeneity is already addressed. It alone cannot support the proposed incremental prediction claim. |
| 06 | 6–10, 12 | Uses validation errors to estimate covariance for MinT reconciliation and compares hierarchical, nonnegative and historical-share alternatives. | Covariance shrinkage reconciles forecasts across levels. The proposed local shrinkage estimates probabilities of wrong decisions at a given lead. |
| 07 | 5–9 | Checks demographic linkage, standardised metrics, population and density strata, associations and rank changes. | District rank or fairness descriptions alone would be a weak distinction. Our policy also measures lost service. |

## Reading limits and reproducibility

The secondary keyword check included Brier, logistic, alert, alarm, abstention, instability, cross-fitting and decision error. The precise patterns are in [the indexing script](notebook_index.py). Zero direct matches do not rule out equivalent implementations under other names. We examined the target constructions, comparisons, uncertainty calculations and attribution steps above in context. We found no implementation of the paired incremental wrong-decision comparison specified in §§6–7. This is a bounded observation about the code. A full article and supplement review could change it.

The published archive MD5 matched 1e665a98a64de542bac38a8003124f14. Independently computed SHA-256 was c5c473fa5541f041b4ccac73bec2906bcceca1cfce6966e4cf417e4da7f0ff12. An initial API request returned 403. The download from the public Zenodo record succeeded. To reproduce the index locally, pass the unmodified ZIP to the script and compare standard output with the committed CSV. The script runs no notebook code.
