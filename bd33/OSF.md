# Protocol-v3.3 • OSF registration text and EPIFORGE crosswalk

**Prepared for the author on 30 December 2026. Unsubmitted.** Use the field text below for an open-ended registration with attachments. Complete contributor and institutional fields before filing. Update prior access and completed analyses truthfully on the filing date.

| Field | Registration text |
|---|---|
| Title | Can District-Level Dengue Alerts Be Trusted? Evaluating the Reliability of Forecasts and Explanations from Explainable AI in Bangladesh |
| Contributors and affiliations | [CONFIRM] Enter names, identifiers, contributions and institutional details only with consent. |
| Description | We will forecast weekly reported hospital admissions by the reporting hospital’s district in Bangladesh, estimate reliability of alert decisions and assess whether past errors or unstable explanations help predict later mistakes. |
| Questions | RQ1 compares the selected ensemble with simple references across districts and leads. RQ2 asks whether partially pooled error history adds information beyond forecast and district characteristics, and how much service withholding removes. RQ3 examines explanation stability and its additional predictive value. |
| Design | Observational secondary analysis. Direct leads of one to four report weeks. Pooled training from 2022, weather choice in 2024, out-of-time prediction, partially pooled reliability estimation and error-rule development in 2025, reserved retrospective comparison in 2026 and a separate, prospectively timestamped series in 2027 if feasible. |
| Prior knowledge | The initial draft was withheld. The author conditionally approved the limited v3.2 and v3.3 amendments before any observed-data fitting. We examined 2022–25 event frequencies and zero flags before registration. An independent count indicated very limited P90 support. We reproduced three eligible districts at each lead under the former three-per-class screen. P75 was chosen using meaning and support. Only 22, 20, 20 and 25 districts could meet the proposed observable requirements at the respective leads. The under-30 rule triggered partial pooling. We inspected no model skill on observations. Simulations used invented operating characteristics. Published 2025 results already exist. The archived code of Haque et al. was inspected at notebook level. Their full article remains unread. Differences in event frequency motivated the v3.2 benchmark. A synthetic seasonal failure with raw r motivated v3.3 before any model fitting on observations. We evaluated the amended term with a predeclared 12-cell synthetic check. |
| Data status and 2026 disclosure | Outcomes for the proposed 2026 period already existed before registration. Public files had been downloaded. We routed the later records by date before decoding outcome values, without displaying them, fitting to them or scoring them. Public availability limits any claim of blinding. The currently pinned release is incomplete for a full year. We propose only Friday issues 2 January through 30 October, with targets ending by 27 November. We will access 2026 outcomes only after registration, review and code freeze and the author’s subsequent exact instruction “UNLOCK 2026”. Only evidence archived before outcomes qualifies as prospective. |
| Data, units and sample size | All eligible district-weeks in the fixed periods for 64 districts in Bangladesh. Combine Dhaka City and the rest of Dhaka once. No recruitment. Report the actual number of eligible pairs and effective time blocks. No prospective power guarantee. |
| Eligibility and missingness | Require the author’s complete, adjudicated 100-row check. Proceed only below two confirmed disagreements. Apply sections 2–4 and 6 of the attached protocol. Preserve missing calendar weeks. Do not substitute zeros or assign a negative decision to an unavailable forecast. |
| Zero sensitivity | Retain complete documented zero weeks. Recompute support and analysis after dropping zero weeks with a positive census or a within-year rise in cumulative reported hospital admissions. Analyse rises alone separately. |
| Busy week | Strictly exceed the larger of four and the higher empirical 75th percentile of all complete weekly observations ending in 2022–23. Compare the mature-only anchor, P90 and an inclusive surge of ten or more and at least 1.5 times the four preceding available scheduled weeks’ mean. Thresholds do not relax the fitting clock. |
| Weather | Compare all main models with and without weather on identical rows. Keep weather only when ensemble log-scale WIS ratio ≤ 0.98, paired upper bound < 1, busy-week Brier no worse and coverage of eligible rows ≥ 90% per lead. Otherwise retain history alone. |
| Primary analysis | Compare ensemble minus persistence WIS after applying log1p separately to each observation and every forecast quantile. Use log-residual reference distributions, district means within lead, equal lead weights and paired blocks of eight issue weeks. Lower favours the ensemble. Raw-count WIS is secondary. |
| Decision error | Before withholding, W is one for a false alarm or a miss at the 0.50 busy-week threshold and zero for a correct decision. Missing pairs remain missing. Score probabilities of W with the Brier score. Preserve busy-week Brier separately. |
| Common benchmark | M0 is a logistic regression of W on min(p, 1−p), three lead indicators with lead one as reference, district mean weekly volume from complete 2022–24 labels mature before the first 2025 issue, and the fraction of busy weeks in that district and lead’s mature training rows for the issuing forecast vintage. Freeze volume. Use only information available at fit or issue. |
| RQ2 history | Within lead, x of n local decisions were wrong. The other districts supply m = (peer errors + 0.5)/(peer decisions + 1). Use r = (x + 8m)/(n + 8) with at least one local and eight peer decisions. Compare strengths 4 and 16 in sensitivity analyses. Compute r and m at the same cutoff for each district and lead in eleven consecutive four-Friday 2025 blocks, preserving calendar gaps. Only earlier blocks contribute, with target plus 29 days at midnight and any later release strictly before the block’s first Friday at 07:00 Asia/Dhaka, for peers and local rows alike. Exclude unavailable histories from both members. |
| Warning fits | Fit on matched out-of-time 2025 predictions only, with mature outcomes before 2 January 2026 at 07:00 Dhaka time. Standardise on fitting rows only. Use L2 logistic models with C = 1, an unpenalised intercept and at least 30 errors and 30 correct decisions per comparison. Freeze all transforms, coefficients and final mature 2025 rates. Record unsupported fits and exclusions. |
| RQ2 primary contrast | For the local pooled wrong-decision rate r and leave-one-district-out peer rate m at the same cutoff, clip each separately to [0.001, 0.999]. Add only H = logit(c(r)) − logit(c(m)) to M0 to obtain MH, where c denotes clipping and logit(x) = ln(x/(1−x)). Use the cross-fitted pair at training and the paired frozen rates from all eligible mature 2025 decisions for later rows. Preserve missingness and the training standardisation. Compare later wrong-decision Brier of MH minus M0 before withholding on identical rows with equal district weights within equally weighted leads. Negative values favour history. Retain r versus m as a secondary descriptive contrast. Report coverage lost through withholding. |
| RQ2 sensitivity and limitations | Fit the same pair on identical rows using untransformed cross-fitted r and later frozen r as a sensitivity only. It adds no Holm comparison. Report rows and wrong decisions entering each block and lead. Early 2025 blocks have no usable history. One development year cannot fully separate district effects from seasonal effects. Peer centring may leave residual drift. |
| RQ3 | For exploratory MI add only median explanation instability to M0. Use one minus the fraction retaining the dominant group and sign across 20 training-block refits, requiring 16 usable refits. Fit M0 and MI on identical explanation-eligible 2025 rows. Compare later paired MI minus M0 error Brier, ROC area, average precision and calibration. SHAP is associational. |
| Inference | Use 5,000 shared calendar resamples of circular eight-origin blocks, seed 42, and the paired support and suppression rules in §8. Report 95% intervals. RQ1 remains the sole study primary. Apply Holm to the other two ensemble log-WIS contrasts and MH minus M0 error Brier. Use Benjamini–Yekutieli for local skill. Show sensitivity and false alarm denominators and Wilson and paired block intervals. Withholding, fairness and explanation analyses are exploratory. |
| Development disclosure | Historical v3.3 draft superseded by the [corrected v3.4 text](../bd34/OSF.md). Claude checked 100 rows. The author checked 20 purposively selected rows after the AI review. No observed-data model was fitted at the time of this draft. |
| Reproducibility | Record the exact approved branch revision, dependency lock, file digests, public data DOIs, code access, exclusions, version changes and deviations. The development repository contains synthetic test code. |
| Ethics, funding, competing interests and data rights | [CONFIRM] Public aggregates and no user study. Cite Saha and Sahajee Prachi and Naher, CC BY 4.0, with modifications. Verify institutional determination and funding disclosures. |
| Access | [CONFIRM] Choose public access or an author-approved embargo. Check contributor consent and licence for original study materials separately from third-party data. |

**Attachments for the author** include protocol-v3.3, the earlier public audit and checksums, v3.1 design checks, support and zero tables, the synthetic control plans and tables through v3.3, the v3.2 and v3.3 decision records, novelty log, this crosswalk, empty reporting templates and the frozen revision with dependency lock. Save file hashes and the registration receipt. Keep the later partition, source images and medical review materials private. Update the disclosure if access changes. No submission has occurred.

## EPIFORGE reporting map

Paraphrased from [Pollett et al., 2021, Table 1](https://doi.org/10.1371/journal.pmed.1003793). Numbers refer to protocol-v3.3 sections. A plan is not evidence that an analysis has been performed.

| Item | Where addressed | Work still required |
|---|---|---|
| 1 Forecasting study | Title | Abstract remains blank |
| 2 Purpose and targets | §1 | Verify intended audiences |
| 3 Reproducibility | §§2–9 | Archive approved code and environment |
| 4 Timing | §§2–3 | Supply real receipt and issuance logs |
| 5 Data origin | §2 and audit | Document revisions |
| 6 Data access | Audit DOIs and licences | Verify release at analysis |
| 7 Preparation | §§2–4 | Report actual exclusions |
| 8 Model assumptions | §4 | Record convergence and failures |
| 9 Code access | §9 | Supply final frozen revision |
| 10 Validation | §§3, 6 | Confirm separation and paired support |
| 11 Evaluation | §§5–8 | Populate estimates and denominators |
| 12 Benchmarks | §§4, 6–7 | Report each reference |
| 13 Horizons | §§1–2 | Distinguish planning horizons and report lag |
| 14 Uncertainty | §§5, 8 | Show distributions, calibration and block limits |
| 15 Interpretation | §§1, 6 | Plain-language findings pending |
| 16 Release version | §§3, 9 | Record identifiers if released |
| 17 Limitations | Audit and §§2, 8 | Add failures and revision effects |
| 18 Health relevance | §§1, 6 | Describe loss of coverage and feasibility |
| 19 Generalisation | §§1, 3 | Restrict conclusions to verified units and periods |
