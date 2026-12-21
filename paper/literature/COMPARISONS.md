# Five comparators for DengueCast Asia

These studies were selected for their relevance to Malaysian field data, Bangladesh alerts, operational use, distributional scoring and calibration. They are complementary comparisons. Their scores differ in units, endpoints and evaluation dates and cannot be used as a league table. An unreported feature may exist outside the linked paper. All five assessments await author verification.

## 16 · The practicality of Malaysia dengue outbreak forecasting model as an early warning system

[`ismail2022-29d253`](https://doi.org/10.1016/j.idm.2022.07.008) · [Full text](https://pmc-oa-opendata.s3.amazonaws.com/PMC9418377.1/PMC9418377.1.pdf) · PDF pp. 3, 5, 7–12 · Tables 3–4

| Dimension | Evidence |
| --- | --- |
| Country, data and resolution | Malaysia · Selayang and Bandar Baru Bangi. Weekly e-Dengue notifications, onset and interventions, local weather and mosquito indices over 81 weeks. |
| Lead time and models | 1–4 weeks. Random forest, autoregressive distributed lag, hierarchical models, SVM and neural network. |
| Validation and timing | Weeks 1–70 fit and 71–81 test. Publication vintages for every predictor were not established. |
| Metrics, uncertainty and calibration | Median MAPE 5.4602% for RF, 8.3186% with two variables removed. Also MASE, RelMAE, GMRAE and UMBRAE. Point-error comparison without quantile calibration. |
| Cross-country validation | Within Malaysia only. No country held out or target recalibration assessed. |
| Tool and explanation | Integration into e-Dengue proposed. No routine deployment evaluation. Removing two field variables tests dependence on inputs. |
| Limitations and relevance | Closest weekly field comparator. Two sites and 11 test weeks limit inference. Accuracy here means 100 minus MAPE, not classification accuracy. |

## 15 · District-Level Dengue Early Warning Prediction System in Bangladesh Using Hybrid Explainable AI and Bayesian Deep Learning

[`shiddik2026-e46e78`](https://doi.org/10.3390/tropicalmed11030073) · [Full text](https://pmc-oa-opendata.s3.amazonaws.com/PMC13030265.1/PMC13030265.1.pdf) · PDF pp. 2–5, 8–9, 12–14 · §3.3 and Figs. 3, 5

| Dimension | Evidence |
| --- | --- |
| Country, data and resolution | Bangladesh · 64 districts. Annual DGHS 2017–24 and monthly 2022–24, climate, economic, land and service indicators. Outbreak classification. |
| Lead time and models | Annual MLP and monthly ConvLSTM with other classifiers and BYM2/RW2 spatial modelling. Risk maps for 2025–26. Fixed live lead unverified. |
| Validation and timing | Fit annual 2017–23 and monthly 2022–23. Test 2024, fivefold tuning. Predictor release history unresolved. |
| Metrics, uncertainty and calibration | Monthly ConvLSTM at 0.30 had recall 0.881 and ROC AUC 0.810. Bayesian risk estimates do not verify calibrated case-count intervals. No WIS comparison identified. |
| Cross-country validation | Within Bangladesh. No external country test or country transfer recalibration demonstrated. |
| Tool and explanation | Prototype alert maps and SHAP. Routine use with archived as-issued alerts was not demonstrated. |
| Limitations and relevance | Closest Bangladesh warning study. Short monthly history. Resolve ambiguous risk cutoff wording and distinguish predictions from prospective alerts. |

## 14 · Performance evaluation of an operational dengue forecasting system (D-MOSS) in Vietnam

[`campbell2026-b99cf1`](https://doi.org/10.1371/journal.pgph.0005867) · [Full text](https://pmc-oa-opendata.s3.amazonaws.com/PMC12965583.1/PMC12965583.1.pdf) · PDF pp. 4–8, 11–12, 17–22 · performance and decision scenarios

| Dimension | Evidence |
| --- | --- |
| Country, data and resolution | Vietnam · 63 provinces. Monthly dengue notifications and incidence, GloSea seasonal weather and VIC hydrology. Issued forecasts July 2019–September 2022. |
| Lead time and models | 1–6 months. D-MOSS combines four Bayesian spatiotemporal models, updating weights monthly using inverse squared CRPS. |
| Validation and timing | Actual forecast archive compared with observations, random and expanding seasonal predictors. The four operational scenarios cover 2020 only. |
| Metrics, uncertainty and calibration | Overall RMSE improved 17.8% over seasonal. Peak error, trajectory distance, AUC and Brier assess timing and exceedances. Distributional forecasts and CRPS weights, distinct from a target-country calibration test. |
| Cross-country validation | Vietnamese forecasts evaluated within Vietnam. No second-country validation of the fitted system in this evaluation. |
| Tool and explanation | Deployed D-MOSS platform. Threshold probabilities and operational scenarios. This is direct evidence against claiming that a warning platform alone is new. |
| Limitations and relevance | Strongest deployment comparator. Delays and atypical peaks, especially June 2022, complicate interpretation. Scenario results have limited temporal coverage. |

## 17 · Multi-model approach to understand and predict past and future dengue epidemic dynamics

[`mills2025-66d182`](https://doi.org/10.1098/rsos.241870) · [Full text](https://pmc-oa-opendata.s3.amazonaws.com/PMC12588092.1/PMC12588092.1.pdf) · PDF pp. 3–7, 10–13, 15–17 · Table 2 and Figs. 4–5

| Dimension | Evidence |
| --- | --- |
| Country, data and resolution | Peru · 14 northern provinces. Monthly surveillance and climate indicators, May 2010–December 2021. Cases analysed on a log(1 + cases) scale. |
| Lead time and models | One month. Bayesian climate and spatial models, SARIMA, TCN and TimeGPT among others. Median of model quantiles compared with a persistence-based predictive baseline. |
| Validation and timing | Expanding monthly evaluation January 2018–December 2021. Availability of each historical vintage needs separate verification. |
| Metrics, uncertainty and calibration | Median ensemble WIS 0.34 versus 0.38. Nominal 95% coverage was 95.2%, AUC 0.88. Bias, RMSE and sensitivity also reported. Uses transformed scale. |
| Cross-country validation | Provincial testing within Peru. No source-country to target-country transfer experiment reported. |
| Tool and explanation | Forecast workflow and illustrative outputs. Routine live rollout was not assessed. Model comparisons include a no-covariate ensemble. |
| Limitations and relevance | Closest WIS benchmark. Transformation and outcome scale limit numerical comparison, and the single lead leaves longer horizons open. |

## 20 · Probabilistic forecasting of monthly dengue cases using epidemiological and climate signals: A BiLSTM-Negative Binomial Model versus Mechanistic and Count-Model Baselines

[`sesay2026-24e74d`](https://doi.org/10.1371/journal.pgph.0005404) · [Full text](https://pmc-oa-opendata.s3.amazonaws.com/PMC13029795.1/PMC13029795.1.pdf) · PDF pp. 4–7, 10–17, 24–26 · Tables 1–2

| Dimension | Evidence |
| --- | --- |
| Country, data and resolution | Sierra Leone · Freetown. One city, 120 monthly case counts in 2015–24 and lagged rainfall, temperature and humidity. |
| Lead time and models | 1, 2 and 3 months. INGARCH-NB, BiLSTM-NB, renewal and negative binomial GLMs, including limited weather variants. |
| Validation and timing | Expanding retrospective forecasts, 32 common origin–target pairs per lead. Publication delays not explicitly modelled. |
| Metrics, uncertainty and calibration | INGARCH-NB led on mean log score in Table 2. Coverage at 50% and 90%, widths, PIT and paired score tests. BiLSTM-NB at three months had 100% coverage for a 90% interval of width 69.5. |
| Cross-country validation | Single city. No cross-country validation or adaptation experiment. |
| Tool and explanation | Retrospective evaluation with calibration diagnostics. No operational rollout or local alert attribution evaluation identified. |
| Limitations and relevance | Strongest coverage versus width illustration. Small aligned sample. Rely on Table 2 and detailed results where the summary conflicts. |
