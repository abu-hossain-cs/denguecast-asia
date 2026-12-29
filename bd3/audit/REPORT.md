# Public data audit · Bangladesh

**Recommendation · CHANGE.** Proceed to protocol review for a conditional study of weekly reported hospital admissions. The target is workload at the reporting hospital’s district. The data cannot establish residence, infection location or an individual's risk. The original DGHS release times are too incomplete to call reconstructed historical predictions live forecasts.

## What was checked

[Saha and Sahajee Prachi, Mendeley Data v1](https://doi.org/10.17632/xmkrm5mpjt.1) was published 10 December 2026. [Naher, v1](https://doi.org/10.17632/z5mvwrfgsz.1) is the division comparison. Both deposits identify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) in their metadata. All 12 primary archive members and eight comparison CSVs match their respective Mendeley content hashes. See [hashes](hashes.csv). We checked the publisher manifests separately from the ZIP. Attribution covers filtering, regrouping, calendar checks, cross-comparison and matching of weather in this review. The CC licence does not settle rights in third-party bulletins. The limited image excerpts are for private source checking.

The first field of each dated row was inspected before decoding non-date values. The local staging tool directed later bytes into a separate access-restricted directory. The [file coverage record](CHECKSUMS.json) has only file digests and date bounds. The source extends through 3 December 2026 and weather through 1 December. Later outcomes were not parsed, displayed, evaluated or put in a repository. The original public download is not a blinded randomised lock. A later full-year test must account for partial coverage and prior public availability.

## Development coverage

The 2022–2025 calendar contains 1,461 dates and 94,965 unique date-region slots including the extra city row. The 1,440 dates with district tables have complete admission fields, with no negative, fractional or duplicate target values. The 18 missing reports and three summary-only dates leave 1,365 empty region-days. All are [listed here](gaps.csv). The July 2024 interruption affects several weeks. A missing day makes an entire district-week unavailable. Never replace an absent report with zero or disaggregate a summary.

| Year ending Friday | Complete Saturday–Friday weeks per district |
|---|---:|
| 2022 | 52 |
| 2023 | 49 |
| 2024 | 49 |
| 2025 | 46 |

These are complete targets before issue deadlines, input requirements, season support or paired comparisons. A year is assigned by week end. The last partial week is excluded.

**District mapping.** The deposit separates hospitals within the two Dhaka city corporations from those elsewhere in Dhaka district. Sum the two once only when both are observed. Compare this to the inclusive division minus the rest of the division. Across 1,440 usable dates the city increment reconciled exactly, and all eight district-to-division sums agreed with the primary division file. Do not treat the city as a 65th district. One reporting district may contain multiple lines for separate hospitals. Sum constituent lines only, excluding printed subtotals.

**Other columns.** We found 507 negative cumulative discharges, one negative current inpatient entry and four within-year decreases in cumulative admitted values between adjacent days. Exclude these series and all cumulative or concurrent hospital fields. Use only the daily new 24-hour admission column, ending 08:00 local as described by the deposit. Each available district row equals its public plus private components. The publisher QC log identifies 47 development dates with some discrepancy. On 1 and 2 January 2023 it flags higher-level row arithmetic for this target. Preserve the district observation and rerun without affected weeks as a sensitivity check.

## Source reconciliation

**100 of 100 readable district-days agreed.** The observed discrepancy fraction was 0%, meeting the screening criterion of less than 2%. A two-sided 95% Wilson interval under a simple independent sample is 0–3.70%. It is descriptive here. The stratified design, related transcription sources and use of the depositor’s row locators limit independence. The sample cannot establish a population error rate below 2%. Only 36 sampled days had positive reported hospital admissions. This check cannot detect unsubmitted hospital records.

[Fixed sample](selection.csv) uses 25 different days per year from 2022–25, six or seven per quarter per year, spanning all 64 districts and eight divisions. Seed 29501 allocates districts and dates from the parsed manifest without seeing values. Four Dhaka district-days include both city and other hospitals. At the retrieval freeze there were 95 first choices, two first reserves and three third reserves from the same district, year and quarter. The reserve identifiers are 25, 48, 76, 78 and 93. Earlier candidates were unavailable or timed out at selection. No difference was discarded. Selection is frozen even if a URL returns later.

We used archived copies of original DGHS PDFs because the old direct links were unreliable. Each PDF matched the depositor’s SHA-256. These hashes check byte identity, not the provenance of the depositor’s manifest. We re-read 120 contributing lines using location metadata, tested printed public plus private components against the 24-hour column and compared each district sum with the downloaded field. For Jamalpur, 23 August 2023, page 8, serial 20, the table was a raster image. The row and printed date were read visually. Its text-layer date flag remains false. The other 99 dates were found in page text. Check all names, dates and blue boxes in the separate private worksheet. All human decisions remain pending. A mismatch triggers original-page adjudication, correction documentation and a rerun. At two or more confirmed discrepancies pause fitting, expand the audit and amend the decision before proceeding.

[Division comparison](division_check.csv) · [exceptions](division_exceptions.csv). From 2022–24 there were 8,666 exact agreements among 8,672 comparable division-days based on complete district sums. The six differences are on four dates. Including division-only summaries yielded 8,690 agreements in 8,696 comparisons. Missing pages were excluded. The comparison is a related derivative of the same reporting system. It checks transcription and aggregation, not true disease occurrence. Keep the primary file unchanged. Flag disagreements and exclude those weeks in sensitivity analyses.

## Reporting diagnostics and treatment

* There were 636 district-days with a jump of at least ten and at least four times the trailing seven-day median with a floor of one. There were 459 returns of at least five after three zeros, including seven dates affecting five or more districts. These are possible release batches, not confirmed admission dates. Do not shift counts back or smooth peaks. Exclude flagged weeks and the following week in a separate diagnostic.
* We found 2,340 pairs of consecutive identical positive observations and 36 endpoints of runs of four equal positive values. All districts repeated together on 51 adjacent-day comparisons, 44 of them consecutive all-zero days. Keep documented zeros. Treat repeated rows as audit flags, never infer duplicates from value equality alone. Exclude any unresolved duplicate key, untraceable sum or incomplete source day.
* [Calendar comparison](calendar.csv) divides each national reporting-day sum by its own observed month mean, for diagnostics only. Mean indices were 0.452 on Friday, 1.207 on Sunday, 0.420 across 77 Bangladesh holiday dates, 1.033 on other days and 0.904 on non-holidays immediately after holidays. These overlap with weekday patterns and epidemic timing. The [holidays package](https://holidays.readthedocs.io/en/latest/) version 0.111 supplied the BD calendar. It is a proxy for service disruption. It does not certify facility closures. Use complete weeks and report sensitivity excluding holiday-affected weeks. Never use this within-month diagnostic as a predictor.
* Release lag is distinct from the 24-hour admission window. The [earlier date-only audit](../../docs/DATA_FEASIBILITY.md) found 103 same-calendar-day listings, two delayed by one day and one by two days among 106 public metadata pairs. A PDF creation timestamp or archive capture cannot establish first publication. Require a source receipt at issue for operational claims. The draft separates simulated delay analyses from that evidence.

## Can each district support a weekly alert?

[District support](support.csv) uses the 156 development calendar weeks ending in 2022–24. Each district has 150 complete weeks. Requiring at least 90% complete, 30 positive weeks and ten weeks with at least five reported hospital admissions leaves **62 of 64** provisionally eligible for pooled modelling and grade assessment. Requiring ten weeks with at least ten also leaves 62. Moulvibazar had 36 positive weeks and nine at or above five. Sunamganj had 26 and nine. Retain both in pooled estimation, display “not enough evidence” and show them in the denominator for lost coverage. Volume is not evidence of model performance. This screen must not be used retroactively to select 2024 validation rows.

## Weather check

The linked file has 65 reporting units at 59 distinct grid points. The three selected weather fields have no missing rows in the development panel. [Eight fixed comparisons](weather_check.csv) use the deposited coordinates, local dates and the Open-Meteo ERA5 interface, one per division. Absolute mean temperature differences reached 0.3 °C. Humidity and precipitation agreed at reported precision. This checks repeatability against the same provider, not independent station validation. Elevation adjustment, grid sharing, revisions and data release delays remain relevant. The primary no-weather option is always available. Data credit goes to Open-Meteo and modified Copernicus Climate Change Service information, [ERA5](https://doi.org/10.1002/qj.3803). Neither the European Commission nor ECMWF is responsible for this use.


## Reproduction

Run only in an isolated local environment with Python 3.12, pandas, NumPy, holidays 0.111 and PyMuPDF. From bd3/audit use the following sequence. This requires internet access and writes the source material outside Git. The code does not load a model.

```sh
root="$(mktemp -d)/review"
python fetch.py "$root"
python quality.py "$root"
python sample.py "$root"
python read_pdf.py "$root" images
```

Compare the generated audit tables to the committed versions in a disposable checkout. A failed URL is missing evidence. Keep the pinned selection and retry later. The private package contains the annotated review images for this run. Keep original archives and later-year partitions out of version control. Local permissions are an operational guard, not encryption.

## Calendar feasibility under the draft

The [calendar-only check](calendar_support.csv) reads just the list of absent district reporting days. It does not inspect any outcomes or train a model. With a complete target and four consecutive history weeks, the 2024 window permits at most 35, 34, 34 and 34 matched observations per district for leads one through four. The 2025 grading window permits at most 34, 33, 33 and 33 respectively. Also requiring the seasonal lag lowers those 2025 ceilings to 31, 30, 30 and 31. Receipt delays and additional exclusions may reduce them further. A grade requires 25 observations and adequate events and decisions. The 62-district historical screen is therefore an upper bound, never a promise of service. If fewer observations remain, withhold the grade without changing the rule.
