# Can the two countries support the proposed dengue forecasts?

**Stage 1 · 21 December 2026 · Source review only**

The researcher approved **state by epidemiological week for Malaysia** and
**division by calendar month for Bangladesh**, both subject to verification.
Neither series is ready for model fitting. The most useful next step is a request
for aggregate counts with dates of first publication and revisions. The
[request drafts](DATA_REQUESTS.md) specify the fields for each agency.

| Question | Malaysia | Bangladesh |
| --- | --- | --- |
| Can we verify at least five seasons of the original weekly design? | No. A study describes restricted state-week data. Public files reviewed do not establish a comparable panel. | No. The modern archive has three calendar years with all dates listed. Report links alone cannot establish complete district weeks. |
| What can we check now? | Daily reporting labels, state bulletins, historical annual counts and population keys. | Daily report dates, selected report layouts, division-day and division-month keys. |
| What could change the decision? | A documented state-week extract or validated bulletin series, plus a route to future updates. | DGHS confirmation of monthly incidence or admissions, area definitions and source records for each month. |

## Calendar feasibility update · 28 December 2026

The approved three-season rule applies both to the target comparison and to historical forecast errors used by the seasonal baseline. These are separate checks. For the 2023 validation fold, that baseline needs 30 previous errors per lead, pooled across divisions. Each historical forecast must use information available at its own issue. The latest training target ends on 31 July 2022. With history from January 2020, a July 2022 target has at most July 2020 and July 2021 as previous matching seasons. No earlier training month can supply three. A 2023 target could have three, but that cannot repair the missing training errors.

The table gives best-case calendar limits assuming eight stable divisions, promptly released complete months and no further exclusions. The limits are identical at each of the two monthly leads. They are calculated separately without pooling leads. They are neither measured sample sizes nor clearance decisions.

| History begins | Matching target months per division in 2023 / 2024 | Maximum pooled training errors for 2023 | Maximum for 2024 |
| --- | ---: | ---: | ---: |
| January 2018 | 12 / 12 | 152 | 248 |
| January 2019 | 12 / 12 | 56 | 152 |
| January 2020 | 12 / 12 | 0 | 56 |
| January 2022 | 0 / 0 | 0 | 0 |

With full coverage from 2019, January–July 2022 offers at most seven eligible errors per division, or 56 in total. Fewer areas, gaps, changed definitions, late releases and missing input vintages can reduce support. A start in 2019 can help but cannot guarantee usable models. Request earlier years where available. No new start-year cutoff has been adopted.

If verified history begins only in 2020, the prespecified baseline cannot support the first validation fold. Keep Bangladesh exploratory and record the authorised Malaysia-only fallback for the main analysis if the checks fail. Do not pool leads, count later errors or shorten the history rule. The existing country list remains unchanged pending verification.

[Scenario calculations](evidence/bangladesh_calendar.csv) · [Calendar-only code](../src/denguecast/history_support.py) · [Short-history synthetic tests](../tests/test_history_support.py) · [Protocol sections 3–6](PROTOCOL.md)

To reproduce the scenarios, run `uv run --locked python -m denguecast.history_support`. This command reads only the approved design settings.

## What the probe measured

The [manifest](../data/raw/manifest.csv) links every configured source to a download
or access record. The [structural inventory](evidence/structure.json) records
date ranges, missing keys, file layouts and original source identifiers. Of 61
distinct resources, 50 passed the file checks, 9 returned HTTP errors and 2
authenticated samples stopped before submission because no CDS key was available.
The counts use the last attempt per resource. Entries shared by the two countries
are counted once. An accessible file can still have the wrong definition or unit.

The checks use catalogue metadata, date and geography keys, and document labels.
No case series was assembled, scored or used to select a period. Calendar coverage
describes the index or file inspected. It cannot certify numeric accuracy, clinical
definitions, publication timing or completeness of surveillance.

## Malaysia

The [current catalogue](https://data.gov.my/data-catalogue) exposed 368 dataset
IDs in each language. Searching the English and Malay metadata for dengue,
denggi or DHF returned no match. Six legacy archive requests returned HTTP 503.
Two national press PDFs returned 403 to the probe. These results leave archive
coverage and terms **UNVERIFIED**.

Three independent checks explain why the weekly state requirement remains open.

1. [iDengue](https://idengue.mysa.gov.my/) had daily and cumulative columns for
   15 area labels on 20 December 2026. A snapshot cannot supply the preceding
   five seasons. The [Selangor index](https://jknselangor.moh.gov.my/) linked
   48 of epidemiological weeks 1–49 of 2026. Week 13 had a label but no PDF link.
   The sampled Johor and Selangor weeks run Sunday through Saturday. Johor
   listed dengue fever and dengue haemorrhagic fever (DHF) separately in week 34
   of 2015. Its week 24 of 2024 has a different layout. Combining those labels
   requires evidence about overlap.
2. The [Malaysian Mendeley workbook](https://data.mendeley.com/datasets/r3k8rxg2cw/1)
   has 15 area labels and year columns from 1999 to 2019. Its internal heading
   ends in 2015. Kuala Lumpur and Putrajaya share a row. Annual observations
   cannot be converted into observed weekly counts.
3. In [OpenDengue v1.4](https://opendengue.org/data), the spatial extract contains
   Malaysian weekly records at national level. Its state records are monthly
   or yearly. The 15 state-year records in the 2018 group labelled `Total`
   link to `MOH-IDN-2018-Y01-13`. Its register entry names Indonesia and DHF.
   This conflict prevents inferring the true case definition or provenance of
   the Malaysian rows. Exclude the group unless the source is reconciled.

A [Malaysian study](https://doi.org/10.3389/fpubh.2023.1213514) documents
eDengue records aggregated by state and epidemiological week for 2014–2021.
The authors direct requests to the Ministry of Health. Access for this project
has not been granted. A notification requirement or a website's daily refresh
cannot determine time from illness to first public availability.

**Decision rule.** Seek at least five complete, comparable seasons across the
approved geography. Verify retrospective vintages, reuse rights and continuity
of current reporting separately. If recent data require PDFs, stratify the
hand check by state, year and layout. Compare the extracted count with an
independent transcription for every sampled area-week. Record errors and
denominator, counting failed extractions as errors. Apply the guide's 2% rule
before retaining any affected years. This audit has not been performed.

## Bangladesh

The [older DGHS archive](https://dghs.gov.bd/pages/static-pages/dengue-press-release-gxrgtg-6a9eb4cc7a024513d1b8c896)
has 1,720 dated links in the modern filename pattern. A separate group of 159
legacy links was excluded from the modern span. The [newer listing](https://dghs.gov.bd/pages/miscellaneous-infos?filters=%7B%22miscellaneous_info_type%22%3A%226a9cf0471fa8cd87d1f50227%22%7D&page=1&page_size=200)
contributed 104 report dates. Individual DGHS pages and their PDFs recovered
2 and 8 December 2026. Together the sources identify 1,826 distinct modern
dates from 13 December 2021 through 19 December 2026.

| Year | Distinct dates listed | Interpretation |
| --- | ---: | --- |
| 2021 | 19 | Modern series starts 13 December. |
| 2022 | 365 | Full calendar of links. |
| 2023 | 365 | Full calendar of links. |
| 2024 | 360 | Six dates unlisted from 18 to 23 July, inclusive. |
| 2025 | 365 | Full calendar of links. |
| 2026 | 352 | Through 19 December. The 18 September link is unresolved. |

These gaps do not imply zero cases. Only eight PDFs were sampled across
2022–2026. Their district tables, institutional subtotals, city corporations and
report layouts need reconciliation. The [HEOC dashboard](https://dashboard.dghs.gov.bd/pages/heoc_dengue_v1.php)
and sampled bulletins distinguish admissions and deaths. A count by hospital
location may differ from a count by residence. Verify how Dhaka city corporations
are handled before combining them with the rest of the division.

**The monthly source needs two corrections or explanations.** The
[Mendeley v2 description](https://data.mendeley.com/datasets/cgwjshkx5k/2)
states 574 rows. Its workbook contains 576 distinct keys after expanding the
explicitly merged division and year labels. The eight divisions have 72 month
labels each. The deposit was published on 11 December 2025 but includes
December 2025. The completeness and status of that month are uncertain.
The authors describe laboratory-confirmed cases aggregated from government
bulletins without a record-level crosswalk. Keep the workbook out of modelling
until DGHS can confirm the definition and totals. Do not use the derived
`Class` column as an input or substitute outcome.

The [daily division compilation](https://data.mendeley.com/datasets/z5mvwrfgsz/1)
has 1,096 distinct dates in each of eight CSVs covering 2022–2024. It offers
a possible cross-check, subject to source tracing. The time span and division
geography cannot establish five district-level seasons.

## Publication lag and comparability

| Stream | Observation | Consequence |
| --- | --- | --- |
| Malaysia | Daily refresh documented. First appearance and subsequent revisions per area-week remain unknown. | Keep `reporting_delay_days` unset. Collect historical release timestamps. |
| Bangladesh | For 106 report titles with publication dates, 103 had the same date, 2 appeared one calendar day later and 1 appeared two days later. | The median report-to-listing lag is 0 calendar days. Admission-to-publication delay and intraday availability remain UNVERIFIED. Do not assign a zero delay. |
| ERA5 | [CDS](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview) describes about five days of latency for the initial release and possible revisions after two to three months. | Check actual availability at each issue date. Final reanalysis cannot automatically stand in for the preliminary vintage. |

The two approved verification units differ. Preserve Malaysia's 1, 2, 4 and
8 week horizons. There is no approved monthly horizon or case-definition
mapping. If transfer remains defensible, compare at a common monthly scale
using dated observations and a prespecified rule for weeks crossing month
boundaries. Never manufacture weekly Bangladesh labels from monthly counts.
A shared calendar will not resolve a difference between admissions and cases.

The [fallback title](DECISION_RULES.md) for review is *Probabilistic
Climate-Informed Dengue Early Warning in Tropical Asia: A Leakage-Safe
Evaluation in Malaysia with Transfer to Bangladesh*. Retain the existing
project title until the researcher approves a change. If Bangladesh proves
unusable, reconsider the Malaysia-only option once its own data qualify.

## Decisions under the project rules

| Country and unit | Decision | Remaining evidence |
| --- | --- | --- |
| Malaysia · state–week | **CONDITIONAL GO** for source verification | Five or more comparable seasons, access and reuse terms, publication history and a reliable update source. |
| Bangladesh · division–month | **CONDITIONAL GO** for DGHS verification | Confirm the monthly count definition, coverage, area mapping, incomplete periods, release dates and reuse terms. The original district–week design remains on hold. |
