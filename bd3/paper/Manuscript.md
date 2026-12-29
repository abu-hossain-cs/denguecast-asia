# Can District-Level Dengue Alerts Be Trusted? Evaluating the Reliability of Forecasts and Explanations from Explainable AI in Bangladesh

*Pre-analysis working draft • 29 December 2026 • author verification pending*

## Abstract

## Introduction

A district hospital preparing for a busy week needs to know how much confidence to place in a warning. A forecast that is accurate on average across Bangladesh may be consistently late in a particular district. A model may also predict the weekly workload well while giving an unhelpful probability of crossing a local planning threshold. Hospital teams need evidence at the lead time at which they can act.

Two dates matter for this comparison. One identifies the reporting period in which a hospital recorded an admission. The other identifies when a forecaster could have used that report. Publicly compiled dengue records facilitate comparison across places, but a later reconstruction can contain information that staff did not yet have when the decision was due [1,2]. In Bangladesh, the available district series describes reported hospital admissions by the district of the reporting hospital [3]. Referral pathways, access to care and administrative delays can all affect this measure. A forecast of this series concerns reported workload. It cannot establish where a patient lives or where infection occurred.

Seasonal changes in reported dengue in Bangladesh have been associated with rainfall and temperature [4]. Weather can be useful for prediction only if a suitably timed observation adds information beyond recent admissions and the seasonal calendar. The cost of waiting for a weather release is particularly relevant at short leads. We will compare models with and without weather using matched issue dates and allow validation to favour the simpler option.

A separate problem concerns explanations. When several lags contain similar information, changing the training window can change which lag receives credit [5,6]. A plausible explanation of an individual prediction may therefore give a misleading impression of precision. We will examine whether explanations remain similar after refitting and whether their instability helps to identify errors that probabilities and forecast intervals alone fail to flag.

We ask three linked questions. First, in which reporting districts and at which leads of one to four weeks do the candidate models improve on simple forecasts? Second, do reliability grades estimated from prior performance distinguish later alert errors, and how much geographic coverage is lost by withholding low-confidence decisions? Third, do grouped feature attributions remain stable, and does instability help predict when an alert decision will be wrong?

## Related Work

### District forecasts and lead time

Haque and colleagues have already evaluated a pooled district approach for a one-week horizon in Bangladesh [7]. Their abstract describes district forecasts, aggregation to national demand, persistence and negative binomial additive comparisons, residual uncertainty intervals and SHAP analysis. It also discloses changes after initial 2025 results became known. We therefore treat that year as development. Our comparison focuses on variation in later decision error across district and lead combinations. The full text of this closest study remains unavailable to us. Any stronger distinction requires checking its complete methods and supplements.

Other Bangladesh studies address different parts of the same question. Shiddik and colleagues modelled outbreaks at district level with explainable methods [8]. Fuad and colleagues compared predictions over different horizons, including uncertainty and variable importance [9]. Rahman and colleagues investigated interpretable tree-based warnings [10] and explanations of environmental predictors [11]. Hossain and colleagues’ preprint relates probabilistic predictions to warning thresholds [12]. Work in Vietnam also illustrates the use of ensembles at district scale [13]. A new map, a feature ranking or a different algorithm alone would duplicate elements of this evidence.

### Reliability and the option to withhold

An interval score accounts for both the width of a forecast interval and the magnitude of an observation outside it [14,15]. The Brier score addresses a different question, namely how close an estimated event probability is to the event indicator. Neither measure alone tells a hospital how often a warning system will be silent. A rule can reduce average error among retained decisions by removing the very districts with least evidence. We will therefore pair selective error with the number of districts losing service and the proportion of workload events left without a warning.

### Reproducibility of model explanations

TreeSHAP decomposes a particular model output relative to a reference distribution [5]. Which reference is used matters when features are dependent [6]. The relative importance of predictors is also sensitive to the distinction between prediction and intervention [16]. Our analysis separates the median predicted by a tree model from the probability of an ensemble alert. It tests agreement between methods for the same output and uses a later period to check whether explanation instability contributes any additional information about decision error. No attribution will be interpreted as the effect of changing an exposure.

## Methods

### Design and data

We propose a time-ordered study following EPIFORGE [2]. The primary public source is the first version of the district admission and weather archive [3]. Its administrative unit identifies the reporting hospital's district. We will combine the two mutually exclusive Dhaka components once and compare district sums with a separate division compilation where dates overlap [17]. We will retain source identifiers and checksums. The source audit uses a stratified sample of DGHS bulletins, checks public and private admission arithmetic, and flags possible batch reporting, unusual repeats, holiday effects and discrepancies. Missing reports will remain missing.

The target will be the sum of seven daily reports from Saturday through Friday, using the new 24-hour field only. We will exclude any incomplete target week. The issue time will be 07:00 Asia/Dhaka on Friday, before the first target reporting window begins. Each horizon will predict a separate week ending one, two, three or four Fridays later. The first lead therefore does not promise a full week of advance notice before the first admission in the target window.

Where available, dated releases will define the information set at issue. For historical periods without that evidence we will apply explicit lags to final observations. Reported hospital admissions will be usable at midnight three calendar days after their report date. Weather will require seven complete intervening days. Later known release dates take precedence. Estimation and grading require 28 complete days after the last target date and all requisite releases. We will describe affected estimates as retrospective hindcasts using final data with simulated information cutoffs. Longer input delays, a longer maturity wait and a timestamp-confirmed subset will assess sensitivity to these assumptions. Prospective predictions require timestamped inputs.

### Models and validation

Each lead will use a pooled negative binomial generalised linear model, a negative binomial additive model with natural cubic splines and a LightGBM quantile model [18]. Predictors will comprise four log-transformed weekly admission lags, district indicators and two seasonal harmonics. Weather variants add temperature, precipitation and humidity from the two prespecified eligible weeks. Weather variables come exclusively from the public archive. We will compare the three models and an equal-weight quantile ensemble with persistence, the corresponding week 52 weeks earlier and the trailing four-week mean. Reference distributions use historical signed forecast errors from the same lead. The protocol specifies the error pooling, sparsity rules and hyperparameters.

We will fit on mature observations beginning in 2022, with fixed model parameters within each annual issue window and an expanding training set at each boundary. Matched 2024 validation will retain weather only if ensemble WIS improves by at least 2%, the paired upper confidence limit for its ratio is below one, Brier score does not worsen, and coverage of otherwise eligible predictions is at least 90% at each lead. We will estimate grades and alert-error diagnostics using 2025 out-of-time predictions. The proposed retrospective test covers Friday issues from 2 January through 30 October 2026, with final targets ending 27 November. Outcomes for this period already existed in part before registration. We separated later records by date without inspecting outcome values. This design does not support a claim of prospective evaluation in 2026. For a separate proposed 2027 stream we will archive each prediction and its input record before its target window begins.

### Forecast accuracy, alert reliability and coverage

We will calculate WIS from the median and eleven central intervals [14,15]. The primary contrast will be the selected ensemble minus persistence on the same eligible observations, averaging weeks within district and lead, districts within lead, then the four leads equally. Lower WIS indicates better predictive performance. Secondary summaries include median absolute error, interval widths, empirical coverage and calibration.

We will define a workload event as a weekly value strictly exceeding the larger of four and the higher empirical 90th percentile of mature district training weeks in 2022–23. This is a research threshold. Forecast probabilities will be obtained from the length of the interpolated quantile function above that threshold, with constant tails. A probability of at least one half will trigger an alert. We will report Brier scores, reliability plots, sensitivity, false alarm fractions, missed events and advance notice for the first week of contiguous episodes.

Reliability grades will use only prior observations and predictions. A minimum volume screen and minimum numbers of matched observations, events, non-events and warnings precede grade assignment. We will compare the frozen grades on subsequent data using the criteria in protocol-v3, sections 5 and 6. The rule will display “not enough evidence” when support or performance is insufficient. At successively stricter withholding levels we will quantify retained error, geographic coverage, withheld events and missed warnings counting withheld events as misses. Comparisons will distinguish Dhaka from other districts and higher-volume from lower-volume districts using a pre-evaluation split.

### Explanations and inference

We will aggregate signed tree contributions before ranking their magnitudes, verify reconstruction and examine rank agreement, leading-group overlap and direction across training-block refits, districts and seasons. We will examine grouped permutation loss and dependence-aware alternatives, including merged correlated variables. Ensemble probability contributions will be computed separately. Analyses of correct warnings, false alarms and missed events will precede an exploratory comparison of two fixed logistic models predicting an incorrect decision, one adding explanation instability to uncertainty and lead indicators.

To preserve spatial dependence and overlap across horizons, we will resample blocks of eight consecutive issue weeks jointly across districts, leads and methods. We will report paired 95% intervals and suppress unstable comparisons. A single primary test will use a two-sided level of 0.05. Holm adjustment will cover the three specified secondary tests. Benjamini–Yekutieli adjustment will control the local comparison family. Other analyses remain exploratory. Simulated timing, changes to final records, short evaluation windows and sparse district histories will constrain interpretation.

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
