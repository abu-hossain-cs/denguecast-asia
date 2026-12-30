# OSF registration text · protocol v3.5

**Preparation only.** Use the OSF Open-Ended Registration template. The registration covers a reserved retrospective evaluation after completed development and a separate planned prospective replication. Use a clean registration with only the reviewed attachment. If starting from an existing component, check all inherited files and add-ons. Never include private review materials or a release record. The field text below is followed by a reporting map. See [author decisions](AUTHOR_ONLY.md) for personal and institutional fields. No form has been submitted.

## Title

Can District-Level Dengue Alerts Be Trusted? Evaluating the Reliability of Forecasts and Explanations from Explainable AI in Bangladesh

## Description

We evaluate forecasts of weekly reported hospital admissions for dengue in 64 Bangladesh districts, defined by the reporting hospital’s location. At leads of one to four weeks we compare a fixed ensemble with simple references, examine whether prior-year errors predict later wrong decisions, and quantify the coverage lost by withholding alerts. We assess explanation stability separately. Protocol v3.5 follows completed 2024–25 development. The 2026 comparison is a reserved retrospective analysis of data already public in part. A separate 2027 stream is planned only for predictions archived before outcomes.

## Subjects

Public Health, Epidemiology, Biostatistics, Computer Sciences. Choose the closest available subject terms.

## Tags

Bangladesh, dengue, reported hospital admissions, district forecasts, alert reliability, weighted interval score, partial pooling, abstention, explanation stability, EPIFORGE

## Resource information if shown

English. Study protocol and statistical analysis plan. Observational secondary analysis of aggregated public data.

## Summary or narrative response

This registration fixes protocol v3.5 for the remaining analyses. The accompanying protocol, development report, change record and synthetic checks form part of the plan. The analysis code is frozen at https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v3.5 and the revision is recorded in the attachment. The plan governs any discrepancy with this summary. We will date and explain any subsequent deviation and state whether outcomes had been viewed.

Timing and existing knowledge. This is an outcome-informed registration following development. The public district source is Mendeley Data v1, doi 10.17632/xmkrm5mpjt.1. The development extract ended on 31 December 2025. We previously checked report quality, availability, zero weeks, event frequencies, subgroup support and division consistency. Claude visually checked 100 sampled district-days against DGHS images and then listed 20 purposive rows, including multipart, Dhaka, larger and zero entries. The author personally checked those 20 rows. They were nonrandom. The checks were recorded separately with zero confirmed disagreements. The gate was amended after the checks. Two confirmed disagreements would have stopped development. The source can contain revisions and does not establish time of receipt. Reports identify hospital workload and may reflect referral patterns.

We used outcome frequencies through 2025, including support in the development year, to choose the busy-week endpoint and partial pooling. Other investigators have published 2025 analyses. We completed 2024 validation and 2025 out-of-time development before registration. Development included all forecasts and references, weather selection, coverage, calibration, errors by lead and district, sensitivity and subgroup analyses, withholding, explanation refits, permutation comparisons and error-warning fits. These are retrospective hindcasts using final data with simulated information cutoffs. The 2024 weather rule selected history alone on 8,768 pairs. The first two 2024 lead-one GLM solver attempts failed. All final negative binomial fits used damped Newton iterations in a QR basis for the same likelihood and dispersion rule. In 2025 the ensemble did not demonstrate an improvement over persistence on log WIS. Its paired difference was +0.0025 with a 95% block interval of −0.0943 to +0.1087. It generated 2,367 alerts versus 1,126 for persistence on 8,512 scored decisions and over-forecast in July, August and September. LightGBM scored better numerically. We added its named secondary contrast after observing these results. The ensemble remained primary. No recalibration or forecast refitting was performed for v3.5.

After seeing 2025 results and before access to 2026 outcomes, we amended error history and added the deployment withholding analysis. The original same-year RQ2 fit used 6,208 decisions. Both the RQ3 fit and the revised RQ2 fit used 8,512. The reviewer’s exploratory same-year coefficient moved from −0.564 to about −0.1 after centring by block and lead. The reviewer reported a prior-year coefficient near +0.056 (approximate 95% block interval −0.18 to +0.13) and district rank correlations of about 0.03–0.12. Our reproduction gave −0.5639, −0.1048 and +0.0556. The interval was −0.1475 to +0.1365 holding the earlier year fixed and −0.1896 to +0.1778 resampling both years. The exact interval differed. Lead-specific Spearman correlations were 0.1227, 0.0409, 0.1237 and 0.0286. Each interval included zero. Prior-year standard withholding retained 3,547 of 8,512 decisions, with no coverage in 27 districts. The within-year version retained 48 of 8,512. Synthetic controls passed in all 12 scenarios, including strong seasonal variation. These diagnostics cannot establish later performance.

The 2026 data are already public in part. Public files had been downloaded during the earlier source audit. We routed later rows by date before decoding their outcome fields. No reserved outcome values were inspected, fitted or scored. There has been no internal evaluation of the reserved outcomes. Public exposure outside this analysis is possible. The scheduled 2 January to 30 October 2026 Friday issues, with targets through 27 November, are retrospective. The pinned release may leave dates unscored. We will report all gaps and suppress unsupported estimates. Access requires completed registration, independent review, a frozen revision and a separate subsequent exact author release. No forecast will be backdated as a prospective prediction. In a separate proposed 2027 stream, only predictions and availability records archived before their target windows will qualify. We will never pool these streams.

Design. Use all eligible district weeks from the fixed calendar. Combine the two Dhaka components once. Require seven valid daily reports per target, Saturday through Friday. Do not impute missing reports. Issue at 07:00 Bangladesh time on Friday for target weeks ending one, two, three or four Fridays later. Where dated evidence is absent, use historical report date plus three days and weather date plus eight days at midnight. Later known releases prevail. Require target end plus 29 days and any later receipt strictly before fitting or history cutoffs. Repeat with longer input delays, 90-day label maturity and the documented source-quality sensitivities. The 2024 and 2025 usable labels all cleared their next simulated cutoffs. A busy week exceeds the higher of four and the district’s 75th percentile of complete 2022–23 weeks using the higher order statistic. Also assess the 90th percentile and the specified surge event. Issue an alert at probability at least 0.50. This is a planning threshold.

RQ1. Pool expansion training by lead from 2022 using only mature data and freeze parameters within each annual issue window. The retained ensemble averages the count quantiles of the negative binomial GLM, negative binomial GAM and LightGBM. The sole primary contrast is ensemble minus persistence WIS on log(1 + reported hospital admissions) in the reserved window. Average equally over paired issues within district, districts within lead and the four leads. Negative favours the ensemble. Report raw WIS, interval coverage, calibration, Brier score, hits, false alarms, misses and lead times. Keep the 2024 weather decision fixed.

RQ2. A wrong decision is a false alarm or a miss before withholding. M0 uses min(p, 1−p), lead indicators, fixed district volume and training event fraction. Across districts within lead, m is the number of errors elsewhere plus 0.5 divided by eligible trials elsewhere plus 1. For x local errors in n pairs use r = (x + 8m)/(n + 8). Clip both separately to [0.001, 0.999]. MH adds only logit(r) minus logit(m). Use the full preceding mature issue window. Train the matched, standardised L2 logistic pair on 2025 decisions with fixed 2024 history. Freeze coefficients and transformations and apply 2025 history to later decisions. Compare MH minus M0 wrong-decision Brier on matched later rows. Do not use training scores as later evidence. Keep same-year fits, raw r and other shrinkage strengths as sensitivities. Report the peer comparison separately. Estimate district error rank correlations by lead for each year pair with independent calendar resampling across years. Freeze support and rates before applying each withholding policy to the following year. Report retained error, geographic losses, withheld busy weeks and effective sensitivity. Compare Dhaka with other districts and higher with lower volume.

RQ3. Assess grouped raw LightGBM median explanations separately from ensemble probability contributions. Compare refits, places, seasons, dependence checks, grouped permutation ranks and decision classes. Compare the addition of instability alone to matched M0 using later Brier as exploratory. SHAP does not support a causal interpretation.

Inference. Use 5,000 circular eight-Friday block draws, seed 42, shared across districts, leads and methods, preserving missingness. Give paired 95% intervals, four- and twelve-week support checks and two-sided centred-bootstrap tests. The sole primary has level 0.05. Apply Holm at 0.05 to exactly four secondary contrasts, ensemble versus seasonal persistence and four-week mean on log WIS, LightGBM versus persistence on log WIS, and MH versus M0 on wrong-decision Brier. Apply Benjamini–Yekutieli at 5% to 3,072 local contrasts. Preserve unsupported family members as p = 1 only for adjustment. Report negative findings and limitations. A single development transition cannot separate persistent district differences from season, reporting changes and model vintage.

## Attachment

Protocol_v35_OSF_attachment.pdf

The attachment contains the approved protocol, a dated comparison with the previous version, development disclosures, simulation rules and findings, a reporting crosswalk and the revision identifier. Do not attach the private review ZIP.

## Related resources if shown

- Source dataset [10.17632/xmkrm5mpjt.1](https://doi.org/10.17632/xmkrm5mpjt.1)
- Historical division cross-check [10.17632/z5mvwrfgsz.1](https://doi.org/10.17632/z5mvwrfgsz.1)
- Frozen analysis [protocol-v3.5](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v3.5)
- Reporting guideline [EPIFORGE](https://doi.org/10.1371/journal.pmed.1003793)

## Other fields and final review

Use the separate [author checklist](AUTHOR_ONLY.md) for contributors and institutions, licence, declarations and release choices. Check the attachment and the disclosure at signing. The guide follows [OSF registration instructions](https://help.osf.io/article/330-registrations) and [metadata guidance](https://help.osf.io/article/571-add-metadata-to-your-osf-registration), checked 30 December 2026. The narrative is supplied as one complete response. Additional fields can vary by registry.

## EPIFORGE reporting map

Paraphrased from [Pollett et al., 2021, Table 1](https://doi.org/10.1371/journal.pmed.1003793). Numbers refer to protocol-v3.4 sections. A plan is not evidence that an analysis has been performed.

| Item | Where addressed | Work still required |
|---|---|---|
| 1 Forecasting study | Title | Abstract remains blank |
| 2 Purpose and targets | §1 | Verify intended audiences |
| 3 Reproducibility | §§2–9 | Version and lockfile frozen, preserve private inputs |
| 4 Timing | §§2–3 | Simulated for development, archive any prospective runs |
| 5 Data origin | §2 and audit | Document revisions |
| 6 Data access | Audit DOIs and licences | Verify release at analysis |
| 7 Preparation | §§2–4 | Development reported, later flow reserved |
| 8 Model assumptions | §4 | Record convergence and failures |
| 9 Code access | §9 | See attachment revision and protocol-v3.5 tag |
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
