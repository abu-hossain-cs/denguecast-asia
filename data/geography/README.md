# Weather, boundaries and population · 28 December 2026

**Retrospective quality control only.** The two regional Parquet files cover every ADM1 unit of the selected maps. All release-at-issue fields are null. No case counts are involved. The maps are provisional pending an official surveillance crosswalk. They never appear on the fictional site.

| Coverage | Malaysia | Bangladesh |
| --- | --- | --- |
| Local years | 2014–2025 | 2020–2025 |
| ADM1 units | 16 | 8 |
| ERA5 rectangular grid | 27 × 80 | 25 × 20 |
| Local grid hours per variable | 227,214,720 | 26,304,000 |
| Complete area periods | 10,000 weeks and 2,304 months | 576 months |
| Population outside masks by year | 0.102–0.515% | 1.862–1.871% |
| Grid hours with derived humidity capped | 9,150 | 436 |

## Data lineage and reuse

- [Source manifest](sources.csv) pins 22 boundary, metadata and population assets. The unsimplified [geoBoundaries gbOpen](https://www.geoboundaries.org/) polygons are fixed at revision 8ce2700. Malaysia represents 2017, from OpenStreetMap contributors via Wambacher under [ODbL 1.0](https://www.openstreetmap.org/copyright). Bangladesh represents 2015, from geoBoundaries and Wikimedia Commons under CC0 according to the item metadata. Credit William & Mary geoLab and the original providers. Preserve source spellings such as “Rajshani” until crosswalk verification.
- [WorldPop](https://hub.worldpop.org/project/categories?id=3), University of Southampton, population counts per 100 m pixel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Malaysia 2014 uses the older unconstrained series. Subsequent rasters use the [constrained R2025A v1 release](https://doi.org/10.5258/SOTON/WP00839). This change in product can shift weights. Estimated surface years cannot establish publication dates.
- The [weight table](weights.parquet) assigns non-missing pixel centres inside each polygon to their nearest quarter-degree grid point. Divide assigned population by that area-year's total, then check sums and normalize floating point residuals. No redistribution of [unmatched pixels](coverage.csv). Release the derived geographic database under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), with source credits and component rights retained. Source links and transformation code allow reconstruction.
- Contains modified Copernicus Climate Change Service information (2026). Credit ECMWF, [ERA5 hourly single levels](https://doi.org/10.24381/cds.adbb2d47) and [Open-Meteo AWS Open Data](https://github.com/open-meteo/open-data), CC BY 4.0. [Archive receipts](archive.csv) identify 237 objects, their ETags and SHA-256 for the decoded hourly float32 slabs in time, latitude and longitude order. The ETags identify provider objects. Neither the European Commission nor ECMWF is responsible for this use. No endorsement is implied. No MIT licence is asserted for data.

The clock conversion, humidity equation and precipitation convention follow the [pilot](../climate_pilot/README.md). Use the previous UTC day for padding. Select the annual archive through 2021, then unique 21-day slices. Apply that year's weights to local daily means, extrema, precipitation sums and humidity. Then compute the period means, extrema of the daily area summaries and precipitation totals. Exclude partial weekly edges. Apply the pilot humidity rule across the full rectangles, including uninhabited cells. The largest positive dew point excess was 0.05°C. The raw cache is temporary. The public source identifiers and decoded checksums support reconstruction. See [quality checks](quality.json).

## Matched comparison

The [GitHub configuration check](https://github.com/abu-hossain-cs/denguecast-asia/actions/runs/52146125540) found no CDS credential. Direct authenticated CDS retrieval remains untested. The comparison uses the [public Google ARCO replica of CDS data](https://github.com/google-research/arco-era5) and the Open-Meteo ERA5 API. Both derive from ERA5. This is a check of processing differences, without independent ground truth.

Compare the same eight [pilot](../climate_pilot/manifest.csv) coordinates at 00 UTC on 15 January, 06 UTC on 15 April, 12 UTC on 15 July and 18 UTC on 15 October in 2020, 2023 and 2025. Convert K to °C and metres to mm. Check coordinate orientation. [Matched values](comparison.csv) and [ARCO checksums](arco.csv) allow audit. Differences are Open-Meteo minus ARCO.

| Variable | Pairs | Mean signed difference | Mean absolute difference | Largest absolute difference |
| --- | ---: | ---: | ---: | ---: |
| Air temperature, °C | 96 | 0.0281 | 0.0329 | 0.0737 |
| Dew point, °C | 96 | 0.0280 | 0.0348 | 0.0748 |
| Preceding-hour precipitation, mm | 96 | −0.0107 | 0.0158 | 0.0847 |

The sample cannot certify equivalence under extremes, release-time parity or all archive hours. The API rounds its outputs differently from the bulk archive.

### Bulk inputs used for aggregation

The [second GitHub check](https://github.com/abu-hossain-cs/denguecast-asia/actions/runs/52146125540/job/161781764334) again found no configured credential. We therefore repeated the comparison with the **bulk files used in the regional analysis**. The same 12 UTC hours were retained to distinguish differences between delivery methods from changes to the sample. The [comparison table](bulk_comparison.csv) covers both rectangles in full, including cells outside the administrative polygons.

We verified the 27 sampled Open-Meteo objects against the archived versions and all 54 decoded regional checksums. We checked 36 ARCO objects against the previous digests, reversed latitude, shifted longitude and checked all eight pilot coordinates at every hour and variable. We also applied the same area-year population weights to the signed differences before taking absolute values. Each grid cell or area receives equal weight within a country and variable across the 12 hours.

| Region | Variable | Grid pairs | Grid mean absolute difference | Weighted area pairs | Area mean absolute difference | Largest absolute area difference |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Malaysia | Air temperature (°C) | 25,920 | 0.012465 | 192 | 0.005663 | 0.023998 |
| Malaysia | Dew point (°C) | 25,920 | 0.012458 | 192 | 0.006348 | 0.024267 |
| Malaysia | Rain (mm) | 25,920 | 0.015732 | 192 | 0.011094 | 0.076762 |
| Bangladesh | Air temperature (°C) | 6,000 | 0.012392 | 96 | 0.002545 | 0.009569 |
| Bangladesh | Dew point (°C) | 6,000 | 0.012582 | 96 | 0.002179 | 0.006958 |
| Bangladesh | Rain (mm) | 6,000 | 0.011123 | 96 | 0.007190 | 0.045672 |

The 95,760 grid comparisons and 864 area comparisons describe the same weather observations at different spatial scales. These checks cannot support an inference about performance at extreme rainfall, live release timing, a direct authenticated CDS download or any association with dengue. The [reproduction script](../../src/denguecast/ingest/bulk_check.py) checks source identities before writing statistics. It does not access surveillance data.

## Protocol v2.1 availability

[ERA5T can change before final release](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview). Preserve all revisions. Require dated population and geography. Prefer the latest verified weather vintage available at issue, subject to a minimum of seven local calendar days after the complete period ends. A date-only publication is usable the next local day. Honour later dates. Shift the full distributed lag window together and log age.

Where historical weather vintages do not exist, retain the source, evidence of absence and the seven-day simulation record separately from the original release fields. Never fabricate publication dates in the archive. Describe affected analyses as “retrospective hindcasts using final data with simulated information cutoffs”. Final ERA5 may differ from preliminary ERA5T. For 2027 withhold any input lacking dated evidence. The current archived weights and boundaries still require independent eligibility checks.

## Rebuild from the repository root

The raw cache is ignored by Git. The bulk commands require several GB of working storage and network access. Use a fresh checkout and compare manifests before replacing any previous freeze. The API pilot is needed for the matched comparison only.

```sh
uv sync --locked
uv run --locked python -m denguecast.ingest.geography
uv run --locked python -m denguecast.ingest.bulk
uv run --locked python -m denguecast.process.regional
uv run --locked python -m denguecast.ingest.era5
uv run --locked python -m denguecast.ingest.compare
uv run --locked python -m denguecast.ingest.bulk_check
```
