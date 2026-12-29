# OSF registration worksheet • draft only

Use an open-ended registration that accepts attachments, or map the following text to equivalent fields. Preview the entire record. Do not submit while authorship, approval, disclosure, ethical determination or exclusions remain unresolved. Registration, future fitting and health publication are separate actions.

| Field | Proposed entry |
|---|---|
| Title | Can District-Level Dengue Alerts Be Trusted? Evaluating the Reliability of Forecasts and Explanations from Explainable AI in Bangladesh |
| Contributors and affiliations | [CONFIRM] Enter names, identifiers, contributions and institutional details only with consent. |
| Description | We will test probabilistic forecasts of weekly reported hospital admissions across the reporting hospitals’ districts, assess whether prior reliability grades travel to later weeks, and evaluate stability and incremental warning value of explanations. |
| Questions | RQ1 asks where and at what lead the models improve on three references. RQ2 tests later alert error and loss of coverage after withholding. RQ3 studies robustness of attributions and error prediction beyond uncertainty. |
| Design | Observational secondary analysis. Direct leads of one to four report weeks. Pooled training from 2022, weather choice in 2024, grading and error-rule development in 2025, reserved retrospective comparison in 2026 and a separate, prospectively timestamped series in 2027 if feasible. |
| Prior knowledge | We inspected descriptive 2022–25 quality, discrepancies, workload support and reporting patterns and used them to inform feasibility. Previous authors published 2025 results. No model was fitted on observations during protocol preparation. |
| Data status and 2026 disclosure | Outcomes for the proposed 2026 period already existed before registration. Public files had been downloaded. We routed the later records by date before decoding outcome values, without displaying them, fitting to them or scoring them. Public availability limits any claim of blinding. The currently pinned release is incomplete for a full year. We propose only Friday issues 2 January through 30 October, with targets ending by 27 November. Only evidence archived before outcomes qualifies as prospective. |
| Data, units and sample size | All eligible district-weeks in the fixed periods for 64 districts in Bangladesh. Combine Dhaka City and the rest of Dhaka once. No recruitment. Report the actual number of eligible pairs and effective time blocks. No prospective power guarantee. |
| Eligibility and missingness | Apply sections 2–4 and 6 of the attached protocol. Preserve missing calendar weeks. Do not substitute zeros or assign a negative decision to an unavailable forecast. |
| Primary analysis | Test the equal-weight mean paired WIS difference of the selected three-member ensemble versus persistence with shared eight-week resampling. Lower is better. Use section 8 for inference and multiplicity. |
| Secondary and exploratory | Two other reference contrasts and grade A versus B Brier are Holm adjusted. Local comparisons use Benjamini–Yekutieli. Other checks, including attribution stability, error models and fairness, are exploratory. Follow sections 5–8. |
| Reproducibility | Record the exact approved branch revision, dependency lock, file digests, public data DOIs, code access, exclusions, version changes and deviations. The development repository contains synthetic test code. |
| Ethics, funding, competing interests and data rights | [CONFIRM] Public aggregates and no user study. Cite Saha and Sahajee Prachi and Naher, CC BY 4.0, with modifications. Verify institutional determination and funding disclosures. |
| Access | [CONFIRM] Choose public access or an author-approved embargo. Check contributor consent and licence for original study materials separately from third-party data. |

**Attach after approval** the approved protocol, DECISIONS.md, audit/REPORT.md, hashes.csv, CHECKSUMS.json, selection.csv, support.csv, gaps.csv, research/GAP.md, this crosswalk, results shells and the final analysis-code digest with uv.lock. Record the exact revision, timestamp and SHA-256 list in the record. Do not upload private images, full source bundles, later-year values, drafts for medical review or credentials. Save a receipt and immutable copy. Revise the access disclosure if anything changes before submission.

## EPIFORGE reporting map

Paraphrased from [Pollett et al., 2021, Table 1](https://doi.org/10.1371/journal.pmed.1003793). Numbers refer to draft protocol sections. A plan is not evidence that an analysis has been performed.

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
| 12 Benchmarks | §4 | Report each reference |
| 13 Horizons | §§1–2 | Distinguish planning horizons and report lag |
| 14 Uncertainty | §§5, 8 | Show distributions, calibration and block limits |
| 15 Interpretation | §§1, 6 | Plain-language findings pending |
| 16 Release version | §§3, 9 | Record identifiers if released |
| 17 Limitations | Audit and §§2, 8 | Add failures and revision effects |
| 18 Health relevance | §§1, 6 | Describe loss of coverage and feasibility |
| 19 Generalisation | §§1, 3 | Restrict conclusions to verified units and periods |
