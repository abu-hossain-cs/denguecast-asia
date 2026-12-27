# Related work

*Draft for author review. All performance statements describe the cited studies.*

## What counts as advance warning?

An input lag measures how far a model looks back. Forecast lead measures how much time a decision-maker has before the target. A Penang study combined weather-dependent biting rates with compartmental dynamics for repeated short forecasts [@lu2025-560caa]. A Selangor study found that errors changed across movement restrictions [@lu2025-3280bc]. A multi-state attention model varied its input window, while a Kuala Lumpur and Putrajaya study classified outbreak weeks using an index that incorporated current-week temperature [@majeed2023-d68abf; @yavarinejad2021-8567f2]. These designs answer different questions about advance warning.

Ismail and colleagues reported weekly errors across leads and examined the effect of removing entomological inputs. Their evaluation covered two localities and a short holdout. They derived accuracy from percentage error, which precludes direct comparison with classification accuracy [@ismail2022-29d253]. Differences between states and changes during the pandemic also warrant reporting by area and period [@hamedin2026-69f18f; @mdiderus2023-8e603e].

## What can the surveillance record support?

Bangladeshi studies document seasonal peaks and associations with weather [@bhowmik2023-4afdfb; @hasan2024-c29056]. One national neural forecasting study used stochastic disaggregation to represent monthly data at daily frequency [@almobin2026-0628c8]. This introduces assumptions about when cases occurred. We will retain the verified reporting frequency.

Shiddik and colleagues evaluated district risk classifiers on a later year and illustrated geographic alerts [@shiddik2026-e46e78]. A classifier can rank districts well while assigning probabilities that are too extreme. Assessing changing thresholds also requires a predictive distribution. The OpenDengue study describes how cumulative reports and gaps complicate harmonisation [@clarke2024-6b159d]. Historical replay additionally requires evidence of when each observation became available.

## Operational and probabilistic benchmarks

The Vietnamese D-MOSS evaluation compared operational forecasts against seasonal and random predictors. Improvements in aggregate error coexisted with difficulties anticipating unusually early peaks [@campbell2026-b99cf1]. That experience motivates separate measures of missed episodes, false alarms and warning time.

In northern Peru, Mills and colleagues evaluated ensembles on a transformed count scale [@mills2025-66d182]. In Freetown, Sesay and colleagues aligned forecast pairs across models and illustrated how high coverage can accompany wide intervals [@sesay2026-24e74d]. We will assess coverage and width alongside weighted interval score on matching count targets, taking account of the correction to the original scoring paper [@bracher2021-b8b585; @bracher2022-f409c8].

## Transfer and interpretation

A Bangladesh analysis used SHAP to examine predictors in tree models [@rahman2025-e06ec2]. An international study combined attribution and perturbation with a temporal holdout [@shiddik2026-3690f9]. A later year can still contain locations represented in training. Excluding the destination from training and tuning tests a different form of generalisation.

The reviewed evidence leaves open how much weather known at issue improves forecasts in these settings and whether that gain survives transfer. Our comparisons will match forecast targets and information deadlines, vary the amount of local fitting and examine whether the importance of grouped lags persists across seasons. We follow EPIFORGE in documenting targets, uncertainty and availability assumptions [@pollett2021-feb98e].
