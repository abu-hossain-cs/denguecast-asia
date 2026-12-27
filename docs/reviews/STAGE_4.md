# Stage 4 review · Data gate closed

**28 December 2026** · The author approved the [fixed protocol-v2 design](https://github.com/abu-hossain-cs/denguecast-asia/tree/6b22315ba9a4fdd79d1dd6ddc2627ec884fe91a7) and authorised acquisition, verification and pipeline code only. Stage 4 has started and is on hold. No real case counts were acquired in this stage. No models were fitted, no 2026 outcomes were opened or scored, and no forecasts were produced.

[OSF submission guide](../OSF_REGISTRATION.md) · [Approved PDF](../PROTOCOL.pdf) · [Calendar](../forecast_origins.csv) · [Unsent data requests](../DATA_REQUESTS.md)

## Checkpoints

| Check | Status | Evidence |
| --- | --- | --- |
| Protocol approval | Recorded | [Decisions](../DECISIONS.md) and [progress](../PROGRESS.md). The v2 tag and all 1,280 calendar entries are unchanged. |
| Training cutoff | Documented | Both evaluations restrict base training targets to 31 July 2024 or earlier. The gap is longer in 2027. See [protocol §3](../PROTOCOL.md) and [planned limitations](../../paper/sections/limitations.md). |
| OSF registration | Author to submit | The guide contains the two attachments, file hashes, suggested field text and the 2026 disclosure. No OSF record is claimed. |
| Synthetic pipeline | Passed | 922 fictitious report versions produced 914 area-periods and 914 matching synthetic weather summaries. [Run record](../evidence/stage4_synthetic.json). |
| Real weather acquisition | Pilot only | 18 ERA5 responses, eight cells, 631,200 local grid hours and 3,364 period summaries. [Weather audit and licence](../../data/climate_pilot/README.md). |
| Reproducibility | Passed locally | 121 tests. Synthetic outputs and the climate outputs from the cached responses matched their independent rebuilds byte for byte. |
| Country evidence | **Blocked** | Zero of four required evidence items verified in each country. |
| Analysis and release | **Closed** | Stage 4 prohibits all fitting. The 2026 retrospective test and 2027 prospective stream require separate authorisations. |

## Missing evidence

| Required item | [Malaysia](../../config/malaysia.yaml) · state-week | [Bangladesh](../../config/bangladesh.yaml) · division-month |
| --- | --- | --- |
| Source | MOH extract for weeks ending in 2014–2025 if available, at least five comparable seasons, stable states and territory groupings, official week dates including week 53. | DGHS confirmation of monthly totals, reporting coverage, division boundaries, workbook provenance and completeness, including 2020–21 and December 2025. |
| Case definition | New all-dengue notifications, date basis and handling of overlapping classifications. | Establish whether counts represent admissions or notifications, verify time assignment and check comparability with official Malaysian calendar months. |
| Reporting delay | First publication dates and revisions, or a documented delay rule with evidence for historical availability. | Equivalent release and correction history from DGHS. A download date cannot substitute for publication. |
| Reuse permission | Written terms covering analysis, derived outputs, retention and sharing, with applicable institutional requirements. | Written terms from the custodian for the same intended uses and any institutional requirements. |

**Bangladesh remains exploratory.** A series beginning in 2022 could provide at most one matched prior season for 2023 and two for 2024. Both fail the three-season rule. Verified continuous data from 2020 could supply three and four, subject to availability for each slot. Later years cannot replace validation. Document a Malaysia-only decision if Bangladesh is unusable. Malaysia would still need every check and separate modelling approval.

**Weather remains provisional.** The Malaysian grid covers 2014–2025 and the Bangladesh grid covers 2020–2025. One dew point exceeded air temperature by 0.1°C. The source values were retained and the derived humidity was capped for that grid-hour only. Full coverage, stable area masks, dated population weights, validated variable definitions and historical weather release versions are still needed. No pilot cell represents a state or division.

## What the synthetic run tested

- The [offline pipeline](../../src/denguecast/process/synthetic.py) generates four fictional areas. It constructs 626 Malaysian weeks, 144 Malaysian calendar months and 144 Bangladeshi calendar months directly from simulated days. It never apportions weeks to months.
- The seven-day mock delay and synthetic week numbering are examples only. The exercise keeps four explicit zeroes, four missing reports and four periods with no release by day 90 distinct. It excludes eight late versions from the maturity snapshot. Synthetic release timestamps may extend beyond 2025 for earlier periods. All period ends are in 2020–2025.
- The [weather code](../../src/denguecast/process/climate.py) tests dated cell weights using fictional inputs only. Real grid records come from a separate [weather-only downloader](../../src/denguecast/ingest/era5.py). Markers, identifiers, files and checks keep the two runs separate.
- [Reproduction commands](../../README.md) use [locked dependencies](../../uv.lock). The [protocol](../../tests/test_protocol.py), [synthetic](../../tests/test_stage4_synthetic.py) and [climate](../../tests/test_stage4_climate.py) tests include lock checks, coverage, missing values, late revisions, calendar edges, receipt integrity and unit errors. The [project settings](../../config/project.yaml) grant no analysis release.

## Outstanding decisions and recommendations

| Question | Recommendation |
| --- | --- |
| What should be registered now? | Submit the approved PDF and dates-only CSV. Verify personal foreknowledge before signing. Preserve the retrospective disclosure and log any later amendment. |
| What should happen before the gate is reconsidered? | Obtain custodian evidence through 2025 using the prepared requests. Seek metadata only for later periods. Do not request or accept mixed-year files containing protected counts. No messages have been sent. |
| Can work move to fitting or prospective forecasts? | Keep both closed. Even complete evidence would require separate authorisation. Leave all missed 2027 issue dates empty. |
