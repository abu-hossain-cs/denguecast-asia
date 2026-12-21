# Stage 1 data dictionary

**Access date · 21 December 2026 UTC**

This is an inventory of source structures. An observation is eligible only after
its definition, area, time interval, availability and use terms have been checked.
No dataset has been approved for modelling.

The [manifest](../data/raw/manifest.csv) contains the exact URL, final public URL,
timestamp, HTTP outcome, bytes, SHA-256 and licence label for each attempt. Look up
a source ID in the manifest, then its resource IDs in the
[structural inventory](evidence/structure.json). The
[probe registry](../config/probes.yaml) gives the requested format and pinned
publisher checksums. On a failed request, the format is the one sought.

## Malaysia

| Source ID | Source, format and time coverage | Geography and definition | Licence and disposition |
| --- | --- | --- | --- |
| `my_archive` | [Legacy CKAN archive](https://archive.data.gov.my/) · HTML and API checks returned 503. File type, years and weeks UNVERIFIED. | State all-dengue versus DHF-only status UNVERIFIED. | UNVERIFIED. Do not infer a licence from an earlier listing. |
| `my_catalogue` | [National catalogue](https://data.gov.my/data-catalogue) · English and Malay HTML with embedded JSON. No matching ID in either 368-ID snapshot. | No usable dengue field or coverage established. | No matched dataset. Terms UNVERIFIED. |
| `my_state_bulletins` | [Selangor](https://jknselangor.moh.gov.my/) · PDFs for ME51/2025 and ME49/2026. Index links ME1–49/2026 except ME13. Johor PDFs for EW34/2015 and EW24/2024. National sample requests returned 403. | State and district tables. Selangor reports dengue. Johor 2015 has separate fever and DHF labels. Overlap and later changes unresolved. | UNVERIFIED. Restrict to layout review pending an extraction audit. |
| `my_idengue` | [iDengue](https://idengue.mysa.gov.my/) · HTML daily snapshot dated 20 Dec 2026 and cumulative column. Separate PDF has a national 2020–2021 weekly comparison. | 15 daily area labels including a generic federal territory label and Labuan. Exact mapping and historical releases UNVERIFIED. | UNVERIFIED. Possible current source. |
| `my_edengue` | [Study methods and access statement](https://doi.org/10.3389/fpubh.2023.1213514) · HTML. Describes 2014–2021 epidemiological weeks. | Confirmed dengue by state and district. Only the publication was accessible. | Study data restricted. Seek MOH permission and current data terms. |
| `my_mendeley` | [Zulkifli v1](https://doi.org/10.17632/r3k8rxg2cw.1) · JSON and XLSX. Year headers 1999–2019. | 15 unit labels, Kuala Lumpur and Putrajaya combined. Exact diagnostic definition and original data lineage UNVERIFIED. | CC BY 4.0. Annual only. |
| `my_opendengue` | [OpenDengue v1.4](https://opendengue.org/data) · ZIP containing CSV and a separate source CSV. National weeks 2011–2022, state months 1993–2010 for a subset, state years 2009–2018 and 2023. | No state-week group. `Total` and `Confirmed` vary by source. The 2018 state group points to an Indonesian DHF register entry. | CC BY 4.0. Quarantine conflicting provenance. |
| `my_census` | [DOSM state table](https://data.gov.my/data-catalogue/population_state) · HTML and annual CSV. The 13 states start in 1970, Kuala Lumpur in 1980, Labuan in 1991 and Putrajaya in 2010. All end in 2026. | 16 separate state and territory labels. The national synthesis must resolve any combined territories first. | CC BY 4.0. Check release vintages and boundaries before use. |
| `my_worldpop` | [Malaysia STAC item](https://api.stac.worldpop.org/collections/MYS/items/mys_pop_2024_CN_100m_R2025A_v1) · JSON for 2024. | Population per approximately 100 m grid cell. | CC BY 4.0. Metadata checked. |
| `my_cds` | [ERA5 hourly single levels](https://doi.org/10.24381/cds.adbb2d47) · catalogue JSON, request form and terms. | Atmospheric grid. Proposed Malaysian sample blocked before transmission. | CC BY 4.0. Authenticated retrieval UNVERIFIED. |

## Bangladesh

| Source ID | Source, format and time coverage | Geography and definition | Licence and disposition |
| --- | --- | --- | --- |
| `bd_dghs` | [HEOC](https://dashboard.dghs.gov.bd/pages/heoc_dengue) · HTML selectors 2017–2026. [Dynamic view](https://dashboard.dghs.gov.bd/pages/heoc_dengue_v1.php) lists 2023–2026. Modern links span 13 Dec 2021 to 19 Dec 2026 with seven unlisted dates. Eight PDFs sampled. | Hospital reporting, divisions and city corporations, district and institution tables in sample reports. No proven district-week export or complete monthly data. | UNVERIFIED. Obtain definition, reuse terms and release history from DGHS. |
| `bd_mendeley` | [Hasan et al. v2](https://doi.org/10.17632/cgwjshkx5k.2) · JSON and XLSX. January 2020–December 2025, 576 distinct division-month keys. | Eight divisions. Depositor describes lab-confirmed counts and government bulletins. No row-level source mapping. December 2025 completeness unresolved. | CC BY 4.0. Hold pending DGHS reconciliation. |
| `bd_daily` | [Daily compilation v1](https://doi.org/10.17632/z5mvwrfgsz.1) · JSON and eight CSVs, 1 Jan 2022–31 Dec 2024. All eight have 1,096 distinct day keys. | One file per division. Clinical definition, provider crosswalk and release dates UNVERIFIED. | CC BY 4.0. Potential cross-check only. |
| `bd_opendengue` | [OpenDengue v1.4](https://opendengue.org/data) · ZIP and CSV. National monthly labels from Jan 2008 to Oct 2026 and annual labels with gaps between 1980 and 2021. | National only. Monthly label changes from `Confirmed` to `Total` after Sep 2021. | CC BY 4.0. Unsuitable for division-month rows. |
| `bd_census` | Bangladesh Bureau of Statistics (BBS) · [Statistical Pocketbook 2022](https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-bbs/2024/12/e1e7c26845ec46deac17c68cdab4ba9f.pdf#page=16), table 2.3. Census portal returned 503. | 2022 census populations for eight divisions and Bangladesh. The district column counts administrative units. It is not a district population field. | UNVERIFIED. The scanned table was checked with OCR for headings only. No values imported. |
| `bd_worldpop` | [Bangladesh STAC item](https://api.stac.worldpop.org/collections/BGD/items/bgd_pop_2024_CN_100m_R2025A_v1) · JSON for 2024. | Population per approximately 100 m grid cell. | CC BY 4.0. Metadata checked. |
| `bd_cds` | [ERA5 hourly single levels](https://doi.org/10.24381/cds.adbb2d47) · shared catalogue JSON, request form and terms. | Atmospheric grid. Proposed Bangladesh sample blocked before transmission. | CC BY 4.0. Authenticated retrieval UNVERIFIED. |

## Fields and transformations to verify

| Source fields or labels | Meaning, type and unit | Handling |
| --- | --- | --- |
| Selangor `Minggu Epidemiologi`, Johor `EPID WEEK` or `EW` | Source week number and inclusive date range. | Keep the printed epidemiological year and dates, including any week 53. Verify each calendar before computing lags. |
| Selangor `DAERAH`, iDengue `NEGERI` | District and state or territory names, text. | Preserve original spelling and geography. Avoid adding a district subtotal to its state. |
| iDengue `KES HARIAN`, `JUMLAH KES TERKUMPUL` | Daily cases and cumulative cases, counts. | Keep these separate. A cumulative value cannot be summed as incidence. Verify revisions and reset dates. |
| Malaysia workbook `NEGERI`, `TAHUN`, `Kes` | Area text and annual case count by year column. | Use year headers as file evidence. Investigate why the original title ends in 2015. |
| DGHS report date, publication date | Separate calendar dates. | Map Bengali numerals to digits, parse day first, retain the original fields. Record exact first availability separately if known. |
| DGHS new admissions, currently admitted, discharged, deaths | Incident flow, inpatient stock and distinct event types. | Confirm the 24-hour window, classification and geographic allocation. Never sum the stock over days. |
| Bangladesh workbook `Division`, `Year`, `Month` | Text, integer year, English month label. | Expand only declared merged ranges in A and B. Trim the trailing space in the Dhaka key. Keep year-month as the period. |
| `Infected`, `Death`, `Class` | Depositor-labelled monthly cases and deaths, plus an outcome-derived category. | Validate the first two against DGHS. Exclude the derived class from predictors. |
| `Pollution`, `Density`, `temperature`, `Humidity`, `Pressure ` | Categories, categories, °C, fraction, mbar according to the depositor. The last header ends with a space. | Provenance and time of release are uncertain. These fields cannot substitute for verified weather or a numeric population denominator. |
| Daily CSV `Date`, `effected` and `effected-*` | Day-month-two-digit year and inconsistent event labels. | Check date keys only. Resolve label variants such as `Rajhshahi` and `Syllhet` against area codes. |
| OpenDengue `ISO_A0`, `S_res`, `T_res`, `adm_1_name`, `calendar_start_date`, `calendar_end_date` | Country, administrative level, frequency, area and date bounds. | Group by geography and frequency together. Accept neither aliases nor national rows as new states. |
| OpenDengue `UUID`, `case_definition_standardised`, `case_definition_original` | Source key and two definition labels. | Join the [source register](https://raw.githubusercontent.com/OpenDengue/master-repo/main/data/raw_data/sourcedata_V1.4.csv) and check the source country. Skip the `dengue_total` value in the inventory. |
| DOSM `state`, `date`, `sex`, `age`, `ethnicity`, `population` | Area, year reference date, three group labels, thousands of people. | Select `both / overall / overall` exactly once per area-year. Multiply by 1,000 for persons only after vintage approval. |
| BBS enumerated and adjusted population | Two alternative census totals in persons per division. | Keep separate and document the chosen basis. One census year cannot establish annual estimates. |
| WorldPop R2025A v1 | GeoTIFF described in STAC, EPSG 4326. People per pixel, NoData −99999. | Only 2024 item metadata was checked per country. Confirm raster availability for each vintage and aggregate with matching boundaries. |
| ERA5 `2m_temperature`, `2m_dewpoint_temperature`, `total_precipitation` and min/max fields | Hourly gridded weather. The request form lists all five fields. | Check decoded units and accumulation windows before any conversion. Relative humidity requires a later derivation. The min/max fields refer to the period since previous post-processing. |

## Timing, missing data and licence records

- The ERA5 record spanned 1 Jan 1940–15 Dec 2026 at retrieval. Its atmospheric
  reanalysis grid is 0.25°. Initial data have about five days of latency. The
  [catalogue](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview)
  also warns of subsequent revisions. Retain the product vintage and time of release.
- Both country delays remain **UNVERIFIED**. The [feasibility report](DATA_FEASIBILITY.md)
  separates observed report-to-publication gaps from the required clinical delay.
  Missing reports, absent dates, suppressed figures and revised counts need
  distinct flags. Only an explicit reported zero can become zero.
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) records require
  appropriate attribution, a licence link and identification of changes.
  Cite the original authors, release and DOI. Retain the source-specific
  attribution requirements. The MIT code licence does not cover data.
  No public distribution permission was assumed for the other sources.
- This review establishes no institutional ethics decision. Confirm requirements
  with the responsible institution before using aggregate surveillance data.
