# Can District-Level Dengue Alerts Be Trusted? Evaluating the Reliability of Forecasts and Explanations from Explainable AI in Bangladesh

*Protocol-v3.2 • pre-analysis manuscript • conditional approval and pending source audit • 29 December 2026*

## Abstract

## Introduction

A district hospital preparing for a busy week needs to know how much confidence to place in a warning. A forecast that is accurate on average across Bangladesh may be consistently late in a particular district. A model may also predict the weekly workload well while giving an unhelpful probability of crossing a local planning threshold. Hospital teams need evidence at the lead time at which they can act.

Two dates matter for this comparison. One identifies the reporting period in which a hospital recorded an admission. The other identifies when a forecaster could have used that report. Publicly compiled dengue records facilitate comparison across places, but a later reconstruction can contain information that staff did not yet have when the decision was due [1,2]. In Bangladesh, the available district series describes reported hospital admissions by the district of the reporting hospital [3]. Referral pathways, access to care and administrative delays can all affect this measure. A forecast of this series concerns reported workload. It cannot establish where a patient lives or where infection occurred.

Seasonal changes in reported dengue in Bangladesh have been associated with rainfall and temperature [4]. Weather can be useful for prediction only if a suitably timed observation adds information beyond recent admissions and the seasonal calendar. The cost of waiting for a weather release is particularly relevant at short leads. We will compare models with and without weather using matched issue dates and allow validation to favour the simpler option.

A separate problem concerns explanations. When several lags contain similar information, changing the training window can change which lag receives credit [5,6]. A plausible explanation of an individual prediction may therefore give a misleading impression of precision. We will examine whether explanations remain similar after refitting and whether their instability helps identify mistakes after accounting for the forecast probability, lead, district volume and the training frequency of busy weeks.

We ask three linked questions. First, in which reporting districts and at which leads of one to four weeks do the candidate models improve on simple forecasts? Second, do partially pooled estimates of earlier decision error improve on that benchmark, and how much geographic coverage is lost by withholding low-confidence decisions? Third, do grouped feature attributions remain stable, and does instability help predict when an alert decision will be wrong?

## Related Work

### District forecasts and lead time

Haque and colleagues have already evaluated a pooled district approach for a one-week horizon in Bangladesh [7]. Their abstract describes district forecasts, aggregation to national demand, persistence and negative binomial additive comparisons, residual uncertainty intervals and SHAP analysis. It also discloses changes after initial 2025 results became known. We therefore treat that year as development. Our comparison focuses on variation in later decision error across district and lead combinations. We inspected the source cells of their ten deposited notebooks [23]. The canonical workflow uses national residual intervals with burden-specific coverage checks. It also analyses district explanations, weather correlations and feature families. A separate notebook stratifies districts by historical volume. The full article remains unread. Our distinction is provisional pending review of its complete methods and supplements.

Other Bangladesh studies address different parts of the same question. Shiddik and colleagues modelled outbreaks at district level with explainable methods [8]. Fuad and colleagues compared predictions over different horizons, including uncertainty and variable importance [9]. Rahman and colleagues investigated interpretable tree-based warnings [10] and explanations of environmental predictors [11]. Hossain and colleagues’ preprint relates probabilistic predictions to warning thresholds [12]. Work in Vietnam also illustrates the use of ensembles at district scale [13]. A new map, a feature ranking or a different algorithm alone would duplicate elements of this evidence.

A public Bangladesh repository already describes district predictions at one to four weeks, burden-specific conformal calibration, alert policies and a partial forward evaluation [19]. Its README explicitly withdraws several earlier claims. We use the documented design to assess overlap without using its numerical results. Separate records describe district preparedness with conformal intervals [20], a reconciled weekly district panel [21] and alarm evaluation under constrained false alarm workloads [22]. These precedents narrow the proposed contribution to the prospective usefulness of estimated reliability and explanation instability. The gap remains provisional pending full-text review of Haque and colleagues.

### Reliability and the option to withhold

An interval score accounts for both the width of a forecast interval and the magnitude of an observation outside it [14,15]. The Brier score addresses a different question, namely how close an estimated event probability is to the event indicator. Neither measure alone tells a hospital how often a warning system will be silent. A rule can reduce average error among retained decisions by removing the very districts with least evidence. We will therefore pair selective error with the number of districts losing service and the proportion of workload events left without a warning.

A sensitivity estimate based on a handful of busy weeks can change markedly after a single error. Estimating each district separately can leave large parts of the map without an interpretable history. Districts can have different error rates simply because their event frequencies differ. A local estimate may then outperform the other districts’ average even if it contributes no information beyond what is already available. We therefore ask whether borrowing information across districts at the same horizon improves on an explicit model of those differences. Coverage loss will remain an outcome even where the system withholds a decision.

### Reproducibility of model explanations

TreeSHAP decomposes a particular model output relative to a reference distribution [5]. Which reference is used matters when features are dependent [6]. The relative importance of predictors is also sensitive to the distinction between prediction and intervention [16]. Our analysis separates the median predicted by a tree model from the probability of an ensemble alert. It tests agreement between methods for the same output and uses a later period to check whether explanation instability contributes any additional information about decision error. No attribution will be interpreted as the effect of changing an exposure.

## Methods

### Design and data

We propose a time-ordered study following EPIFORGE [2]. The primary public source is the first version of the district admission and weather archive [3]. Its administrative unit identifies the reporting hospital's district. We will combine the two mutually exclusive Dhaka components once and compare district sums with a separate division compilation where dates overlap [17]. We will retain source identifiers and checksums. The source audit uses a stratified sample of DGHS bulletins, checks public and private admission arithmetic, and flags possible batch reporting, unusual repeats, holiday effects and discrepancies. Missing reports will remain missing. Development requires a completed author review of the fixed 100 district-days and fewer than two confirmed disagreements.

For each complete zero week, we will compare consecutive within-year cumulative reported hospital admissions and the previous and current Friday totals. We will flag occupancy on any day separately. Patients remaining in hospital can have been admitted before the observation window. We will retain documented zeros and repeat the analysis excluding flagged weeks from targets, fixed thresholds, residuals and histories. No absent report will become a zero.

The target will be the sum of seven daily reports from Saturday through Friday, using the new 24-hour field only. We will exclude any incomplete target week. The issue time will be 07:00 Asia/Dhaka on Friday, before the first target reporting window begins. Each horizon will predict a separate week ending one, two, three or four Fridays later. The first lead therefore does not promise a full week of advance notice before the first admission in the target window.

Where available, dated releases will define the information set at issue. For historical periods without that evidence we will apply explicit lags to final observations. Reported hospital admissions will be usable at midnight three calendar days after their report date. Weather will require seven complete intervening days. Later known release dates take precedence. Estimation and reliability assessment require 28 complete days after the last target date and all requisite releases. We will describe affected estimates as retrospective hindcasts using final data with simulated information cutoffs. Longer input delays, a longer maturity wait and a timestamp-confirmed subset will assess sensitivity to these assumptions. Prospective predictions require timestamped inputs.

### Models and validation

Each lead will use a pooled negative binomial generalised linear model, a negative binomial additive model with natural cubic splines and a LightGBM quantile model [18]. Predictors will comprise four log-transformed weekly admission lags, district indicators and two seasonal harmonics. Weather variants add temperature, precipitation and humidity from the two prespecified eligible weeks. Weather variables come exclusively from the public archive. We will compare the three models and an equal-weight quantile ensemble with persistence, the corresponding week 52 weeks earlier and the trailing four-week mean. Each reference distribution adds empirical quantiles of mature signed log1p residuals to the transformed centre at the same lead. We will return the resulting quantiles to the count scale for probabilities and raw-scale scoring. The protocol specifies the error pooling, sparsity rules and hyperparameters.

We will fit on mature observations beginning in 2022, with fixed model parameters within each annual issue window and an expanding training set at each boundary. Matched 2024 validation will retain weather only if ensemble WIS on log(1 + reported hospital admissions) improves by at least 2%, the paired upper confidence limit for its ratio is below one, busy-week Brier score does not worsen, and coverage of otherwise eligible predictions is at least 90% at each lead. We will estimate partially pooled reliability and alert-error diagnostics using 2025 out-of-time predictions. Both 2024 and 2025 are development periods. The reserved retrospective comparison covers Friday issues from 2 January through 30 October 2026, with final targets ending 27 November. Outcomes for this period already existed in part before registration. We separated later records by date without inspecting outcome values. This design does not support a claim of prospective evaluation in 2026. For a separate proposed 2027 stream we will archive each prediction and its input record before its target window begins.

### Forecast accuracy, alert reliability and coverage

We will use the median and eleven central intervals [14,15]. The primary score is WIS after applying the natural logarithm of one plus the value separately to the observation and each predictive quantile. This limits the influence of large absolute errors in high-volume districts such as Dhaka. Raw-scale WIS remains a secondary measure of the magnitude of hospital workload errors. The primary contrast is the selected ensemble minus persistence on paired rows, averaging weeks within district, districts within lead and the four leads equally. A negative value favours the ensemble. Median absolute error, interval widths and coverage will remain on the admission scale.

A busy week will have reported hospital admissions strictly above the larger of four and the district’s 75th percentile of complete weeks ending in 2022–23, using the higher observed order statistic. The amendment was informed by pre-registration inspection of 2022–25 event support, including the 2025 development period, and workload meaning. We did not examine model skill when making this change. For the descriptive reference only, weeks may enter once their reports are available. Estimation labels still require full maturity. We will compare the mature-only reference and the original 90th percentile definition. A separate surge requires at least ten reported hospital admissions and at least 1.5 times the arithmetic mean from four consecutive completed weeks known at issue. A missing lag precludes classification. Probability will be derived from the interpolated count quantile function. The alert threshold is 0.50.

We will estimate reliability continuously, with partial pooling. Fewer than 30 districts had sufficient event support at each lead for separate estimates under the prespecified feasibility rule. For a decision to be retained, we will require the volume screen, 25 prior pairs, eight events, eight non-events, three prior warnings, a positive reference Brier score and the prespecified reliability cutoffs.

For each lead we will estimate sensitivity, the fraction of warnings that are false, the false positive rate and overall decision error. For x occurrences in n trials, the partially pooled value is (x + 8m)/(n + 8), where m is the rate among other districts at that lead with a half-count added to the numerator and one to the denominator. We will require local observations and at least eight peer trials. The direct comparison of pooled error with the peer rate is secondary.

The outcome for the warning models is a wrong decision before withholding, whether a false alarm or a miss. The logistic benchmark M0 uses the ensemble’s implied probability of error min(p, 1−p), lead indicators, the district mean of complete weekly reported hospital admissions in 2022–24 mature before the first 2025 issue, and the busy-week fraction in the base forecast’s eligible mature training rows by district and lead. We will hold district volume fixed and compute the training fraction at each base fit. Both models for each contrast will use the same 2025 out-of-time pairs, training-only standardisation, an unpenalised intercept and an L2 penalty with C = 1. Each fit requires 30 errors and 30 correct decisions.

For RQ2, MH adds just the partially pooled error rate. To avoid having a decision contribute to its own predictor, we will divide the 44 scheduled Friday issues of 2025 into 11 consecutive blocks of four. Each block uses only earlier 2025 decisions whose outcomes matured and were released strictly before its first issue. We apply this restriction to the district and its peers. Both fits exclude unsupported rows. We will freeze the warning models and rates from available mature 2025 decisions before 07:00 on 2 January 2026. We will use the frozen rate on later predictions and compare error Brier scores on matched decisions. A negative difference for MH minus M0 favours added history. This endpoint is distinct from the Brier score for predicting a busy week.

We will give numerator and denominator counts, descriptive Wilson intervals and principal dependence-aware intervals from shared calendar resampling. We will count missed events, false alarms, lead time to the first window of an episode, and episodes with incomplete histories. Withholding policies will compare retained error, the proportion of decisions retained, districts losing coverage and the number of events left without a warning. We will compare Dhaka with the other districts and higher-volume with lower-volume districts.

### Explanations and inference

We will aggregate signed tree contributions before ranking their magnitudes, verify reconstruction and examine rank agreement, leading-group overlap and direction across training-block refits, districts and seasons. We will examine grouped permutation loss and dependence-aware alternatives, including merged correlated variables. Ensemble probability contributions will be computed separately. Analyses of correct warnings, false alarms and missed events will precede an exploratory comparison against exactly the same benchmark specification. On matched explanation-eligible 2025 pairs we will fit M0 and MI, which adds only instability. Instability is one minus the proportion of usable refits that retain the dominant group and sign. We require 16 of 20 usable refits. We will compare later paired MI minus M0 error Brier, ROC area, average precision and calibration.

To preserve spatial dependence and overlap across horizons, we will resample blocks of eight consecutive issue weeks jointly across districts, leads, score scales and methods, recalculating peer rates when assessing their uncertainty. We will report paired 95% intervals and suppress unstable comparisons. A single primary test will use a two-sided level of 0.05. Holm adjustment will cover the other two ensemble log-scale WIS contrasts and the RQ2 difference for MH versus M0. Benjamini–Yekutieli adjustment will control the local comparison family. Other analyses remain exploratory. Simulated timing, changes to final records, short evaluation windows and sparse district histories will constrain interpretation.

## Results

## Discussion

## Conclusion

## References

1. Clarke et al. A global dataset of publicly available dengue case count data. [Scientific Data, 2024](https://doi.org/10.1038/s41597-024-03120-7).
2. Pollett et al. Recommended reporting items for epidemic forecasting and prediction research. [PLOS Medicine, 2021](https://doi.org/10.1371/journal.pmed.1003793).
3. Saha D, Sahajee Prachi P. District hospitalisation and weather data for Bangladesh, v1. [Mendeley Data, 2026](https://doi.org/10.17632/xmkrm5mpjt.1).
4. Hasan et al. Two decades of endemic dengue in Bangladesh (2000–2022). [Journal of Medical Entomology, 2024](https://doi.org/10.1093/jme/tjae001).
5. Lundberg et al. From local explanations to global understanding with explainable AI for trees. [Nature Machine Intelligence, 2020](https://doi.org/10.1038/s42256-019-0138-9).
6. Aas et al. Explaining individual predictions when features are dependent. [Artificial Intelligence, 2021](https://doi.org/10.1016/j.artint.2021.103502).
7. Haque et al. District-informed and direct national forecasting of dengue hospital admissions in Bangladesh. [BMC Public Health, 2026](https://doi.org/10.1186/s12889-026-30204-3). Abstract only.
8. Shiddik et al. District-level dengue early warning prediction system in Bangladesh. [Tropical Medicine and Infectious Disease, 2026](https://doi.org/10.3390/tropicalmed11030073).
9. Fuad et al. Tactical vs. strategic. [PLOS ONE, 2026](https://doi.org/10.1371/journal.pone.0353069).
10. Rahman et al. Dengue early warning system and outbreak prediction tool in Bangladesh. [Health Science Reports, 2025](https://doi.org/10.1002/hsr2.70726).
11. Rahman et al. Explainable artificial intelligence for predicting dengue outbreaks in Bangladesh using eco-climatic triggers. [Global Epidemiology, 2025](https://doi.org/10.1016/j.gloepi.2025.100210).
12. Hossain et al. Bayesian hybrid statistical and machine learning models for dengue forecasting in Bangladesh. [medRxiv, 2025](https://doi.org/10.1101/2025.09.14.25335716). Preprint.
13. Draidi Areed et al. A district-level ensemble model to enhance dengue prediction and control for the Mekong Delta Region of Vietnam. [PLOS Neglected Tropical Diseases, 2025](https://doi.org/10.1371/journal.pntd.0013571).
14. Bracher et al. Evaluating epidemic forecasts in an interval format. [PLOS Computational Biology, 2021](https://doi.org/10.1371/journal.pcbi.1008618).
15. Bracher et al. Correction to evaluating epidemic forecasts in an interval format. [PLOS Computational Biology, 2022](https://doi.org/10.1371/journal.pcbi.1010592).
16. Janzing et al. Feature relevance quantification in explainable AI. [Proceedings of AISTATS, 2020](https://proceedings.mlr.press/v108/janzing20a.html).
17. Naher N. Division-level comparison data, v1. [Mendeley Data, 2026](https://doi.org/10.17632/z5mvwrfgsz.1).
18. Ke et al. LightGBM. [Advances in Neural Information Processing Systems, 2017](https://papers.nips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html).
19. Raf1-alam. [Calibrated dengue forecasting for Bangladesh](https://github.com/Raf1-alam/research_on_dengu/blob/d6e4b16d4a01edf8d1581daa73b0684840d7076c/README.md). Repository documentation, including withdrawal notice.
20. [EpiST-Shield](https://doi.org/10.5281/zenodo.23572710). Zenodo software and data record.
21. [Reconciled weekly Bangladesh district panel](https://doi.org/10.6084/m9.figshare.33040637). Figshare data record.
22. Shohelex. [Dengue alert benchmark](https://github.com/shohelex/dengue-alert-benchmark). Public repository documentation.
23. Haque MZ et al. [Code for the nationwide comparison of one-week-ahead dengue hospital admission forecasts in Bangladesh](https://doi.org/10.5281/zenodo.23928401). Zenodo, version 1.0.0, 2026. Static notebook review.
