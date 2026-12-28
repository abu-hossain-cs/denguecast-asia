# Research gap and proposed contribution

*AI-assisted draft awaiting author review. Scope limited to the targeted evidence set.*

## Research gap

Local field forecasts in Malaysia and district risk estimates in Bangladesh show that dengue warnings can draw on weather and surveillance data [@ismail2022-29d253; @shiddik2026-e46e78]. Vietnam already has an operational probabilistic system [@campbell2026-b99cf1]. Studies in Peru and Sierra Leone have evaluated distributional accuracy and interval behaviour [@mills2025-66d182; @sesay2026-24e74d]. Across the papers reviewed, we could not establish how much weather available at forecast time improves a case-history forecast in these two surveillance settings, or how much of any improvement survives transfer after matching the outcome definition, calendar and information available at issue. A temporal holdout across many countries leaves the performance of a model fitted entirely outside the destination country unresolved [@shiddik2026-3690f9].

## Novelty statement

We propose to measure three differences on matched forecast targets. The first is the change in raw-count distributional accuracy when weather is added to case history. The second is the change in destination performance when a frozen source model is recalibrated on earlier local observations or replaced by a locally trained model. The third is the change in the importance of grouped weather lags across seasons and, where support overlaps, countries. These comparisons would link changes in forecast quality to the information available at issue and to the amount of local adaptation required. Published feature rankings and warning maps provide a starting point for that analysis [@rahman2025-e06ec2; @shiddik2026-e46e78].

## Limits on the claim

Transfer requires compatible monthly counts and administrative definitions. A week that crosses two months cannot be assigned to one month without additional information. We will use independently verified calendar-month totals or aggregate exact daily counts. If comparability fails, the cross-country claim will be withdrawn. If a final-data fallback contributes, we will label the analysis “retrospective hindcasts using final data with simulated information cutoffs”. The primary comparator is seasonal naive. The key secondary comparator is the equal-weight ensemble of matched no-weather models. A targeted sample cannot establish publication priority. No forecast gains, deployment or public-health benefit have been demonstrated by this project.
