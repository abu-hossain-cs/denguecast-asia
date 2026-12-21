# Related work

*Draft for author review. All performance statements describe the cited studies.*

## What counts as advance warning?

A weather variable measured several periods before a case report can be useful even in a model that predicts only the next period. Its lag says how far back the model looks. Lead time says how far ahead a decision can be taken. This distinction matters when comparing Malaysian studies. A Penang analysis coupled a weather-dependent biting rate with compartmental dynamics and repeated short forecasts [@lu2025-560caa]. A Selangor study used neural residual correction and found that errors changed across movement restrictions [@lu2025-3280bc]. A multi-state attention model varied its input window, while a Kuala Lumpur and Putrajaya study classified outbreak weeks using an index that incorporated current-week temperature [@majeed2023-d68abf; @yavarinejad2021-8567f2]. Different input windows and current-week classifications cannot be interpreted as equivalent warning horizons.

The field study by Ismail and colleagues provides a closer comparator for weekly forecasting. It reported errors at successive leads and examined performance after removing entomological inputs. Its evaluation covered two localities and a short holdout. Its accuracy measure was calculated from percentage error, so comparison with a classifier’s accuracy would be misleading [@ismail2022-29d253]. Variation in local seasonality and the change in pandemic-era notifications further motivate reporting errors separately by region and period [@hamedin2026-69f18f; @mdiderus2023-8e603e].

## What can the surveillance record support?

In Bangladesh, descriptive and regression studies document the timing of reported peaks and associations with weather [@bhowmik2023-4afdfb; @hasan2024-c29056]. A national neural forecasting analysis used stochastic disaggregation to represent earlier monthly observations at daily frequency [@almobin2026-0628c8]. Such a constructed sequence contains assumptions about when cases occurred within each month. Our proposed comparison will retain the frequency at which counts can be verified.

Shiddik and colleagues provide directly relevant evidence for geographic early warning in Bangladesh. They evaluated district risk classifiers on a later year, analysed spatial risk and illustrated alert maps [@shiddik2026-e46e78]. A risk classifier can rank districts well while its probabilities remain too extreme or too conservative. The corresponding count forecast also needs an explicit distribution if warning thresholds can change. A geographic map or a high ranking score does not answer these separate questions.

The OpenDengue study describes how heterogeneous series are brought together, including handling cumulative reports and data gaps [@clarke2024-6b159d]. For historical replay, each record also needs evidence of when it became available. We will distinguish a documented historical release from a reconstruction that assumes a reporting delay and report the latter as a sensitivity analysis.

## Operational and probabilistic benchmarks

The Vietnamese D-MOSS evaluation examined forecasts issued by an operational system across multiple leads. It compared seasonal and random predictors, examined peak timing and assessed exceedance probabilities in decision scenarios. Improvement in aggregate error coexisted with challenges around atypically early peaks [@campbell2026-b99cf1]. This finding motivates reporting how often an alert precedes an event and how often it produces a false alarm, alongside average forecast scores.

In northern Peru, Mills and colleagues compared models and ensembles on a transformed case scale and assessed interval coverage alongside WIS [@mills2025-66d182]. In Freetown, Sesay and colleagues aligned forecast pairs across models. Their results illustrate how a high coverage rate can accompany very wide intervals [@sesay2026-24e74d]. We will compare distributions on the same observed count scale within each task. WIS rewards concentration while penalising observations outside the submitted intervals. It should be interpreted alongside coverage and width. The worked example in the original scoring paper has a published correction [@bracher2021-b8b585; @bracher2022-f409c8].

## Transfer and interpretation

A Bangladesh analysis used SHAP to examine climate and contextual predictors in tree models [@rahman2025-e06ec2]. An international analysis combined several attribution and perturbation methods with a temporal holdout [@shiddik2026-3690f9]. These are precedents for explainable dengue modelling. A later year in a pooled panel, however, can contain locations represented during training. A stronger test of transportability excludes the destination country from fitting and tuning, then measures how much destination-specific recalibration or retraining changes performance.

The proposed analysis would group correlated lags, compare attribution rankings across seasons and evaluate how held-out performance changes when groups of inputs are perturbed. We would describe associations in model predictions and preserve the distinction between a median count explanation and an alert probability explanation. Following EPIFORGE, we would publish the targets, validation scheme, uncertainty representation and availability assumptions needed to interpret these comparisons [@pollett2021-feb98e].
