# OSF registration guide for the author

**Updated 29 December 2026 · Protocol v2.1 · No submission has been made**

In [My Registrations](https://osf.io/my-registrations), start a new registration **from scratch**, select **Open-Ended Registration** and create a draft. Use the actual submission date. The author authorised this amendment on 28 December 2026 before OSF submission and before case access. Use the registration copy from the v2.1 tag.

## Metadata

| Field | Suggested entry |
| --- | --- |
| Title | Probabilistic Climate-Informed Dengue Early Warning in Tropical Asia: A Leakage-Safe, Cross-Country Evaluation in Malaysia and Bangladesh |
| Description | This study will compare a fixed weather ensemble against seasonal naive in Malaysian state-weeks. Where historical vintages are unavailable, we will report retrospective hindcasts using final data with simulated information cutoffs. International transfer requires comparable outcomes and eligible validation folds. |
| Contributors | Use your verified OSF name as administrator and bibliographic author. Add only confirmed contributors with their agreed roles and order. |
| Affiliation | Albukhary International University, if linked and applicable. Otherwise leave blank. |
| License | CC BY 4.0 if all rights holders agree for these two study documents. Otherwise select no license where offered. No third-party data are included. |
| Subjects | Public Health, Epidemiology and Statistics, where available. |
| Tags | dengue, Malaysia, Bangladesh, probabilistic forecasting, climate, retrospective evaluation |
| If shown | Choose Study Registration and English. Enter documented funding only. Leave publication DOI blank unless a corresponding paper exists. |

## Summary to paste, including the 2026 disclosure

> This registration contains the authorised protocol-v2.1 amendment and unchanged calendar. It supersedes protocol-v2 before case access. Validation covers all of 2023 and 2024. Recalibration uses eligible 2025 labels only as they meet the maturity and cutoff rules. The 2026 and 2027 base models will use training targets ending no later than 31 July 2024.
>
> We will use dated vintages wherever they exist. A known late release always delays access. Where histories are absent, we will document the final source, missing vintage history and simulated delay. Weather becomes eligible seven local days after period end and cases after the agency’s documented delay. No shorter delay is allowed. Wait 90 days for each label and use the latest verified version available within that window. Only in its absence may the agency’s verified final extract serve as a historical label. All training and adjustment cutoffs remain fixed. We will describe affected analyses as “retrospective hindcasts using final data with simulated information cutoffs”. Revision bias and differences between final ERA5 and preliminary ERA5T can change apparent skill. We will repeat the analysis with one and two extra periods of case delay.
>
> The primary ratio compares mean weighted interval score (WIS) of the unadjusted weather ensemble to seasonal naive. The key secondary ratio compares the same weather ensemble to an equal-weight ensemble of matched no-weather models. Refit on identical rows with the same settings. For the distributed lag member, remove both weather cross-bases and retain the negative binomial GAM, area effects, four case lags, cyclic seasonality and REML. Use the same Malaysian state-weeks at leads of 1, 2, 4 and 8 weeks, equal lead weights and paired eight-week block intervals. Three prior matched seasons and 30 historical training errors per baseline and lead remain mandatory. Bangladesh stays exploratory if either requirement fails in either validation fold.
>
> **2026 outcomes already existed at registration, but the project had neither assembled nor scored them.** This does not establish complete or final annual coverage. The full 2026 test is retrospective and remains locked. Earlier feasibility checks examined source structures, report dates and geography. These checks informed the design. We checked historical weather and population-weighted summaries through 2025. The project acquired no 2026 or later case counts. We fitted and tested models only on synthetic data to verify the software. We have not fitted, selected, recalibrated or evaluated any model using real case outcomes. Our calendar checks used only the approved dates and hypothetical history lengths. The 2027 secondary prospective evaluation requires dated input and label evidence and on-time archives, including for issues in 2026. Neither fallback nor backfilling is allowed. Some issue dates have already passed. No prospective forecasting is authorised.

## Foreknowledge of data or evidence

If accurate for **every author**, select **“Authors have observed the data, but have not performed the proposed analyses.”** Feasibility evidence informed the design, and the project has examined weather. Model tests used fictional observations. The proposed analyses of official surveillance outcomes remain pending. This is a personal certification. Read the full option, correct the summary for any further access and choose the truthful category before submitting.

## Supplemental files

Upload exactly these two files. The [v2.1 registration copy](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2.1) includes the change table on page 11. The [fixed v2 tag](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) retains the earlier review copy.

1. [PROTOCOL.pdf](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/protocol-v2.1/docs/PROTOCOL.pdf) · 11 pages, authorised amendment.
2. [forecast_origins.csv](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/protocol-v2.1/docs/forecast_origins.csv) · 1,280 calendar rows, no predictions or case counts.

<details>
<summary>Check the files against these SHA-256 fingerprints</summary>

| File | SHA-256 |
| --- | --- |
| PROTOCOL.pdf | `a7ffed8119de1f8d387afac7eecfb93c81620ec1b60c338e1456c33bb04944ef` |
| forecast_origins.csv | `2f5d520c16f81557ebbf91ad973cda65a715c363a0db465ef223a1a7d59312d0` |

</details>

Review both attachments and the disclosure, select **Register**, choose public release or an applicable embargo and submit yourself. Retain the OSF URL, timestamp and DOI when available. Registration grants no additional analysis permissions.

[OSF instructions](https://help.osf.io/article/330-registrations) · [Template fields, version 4](https://api.osf.io/v2/schemas/registrations/6afb9b928dd335a001daa56c/) · [Metadata guidance](https://help.osf.io/article/571-add-metadata-to-your-osf-registration)
