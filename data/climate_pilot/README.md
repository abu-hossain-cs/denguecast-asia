# Historical weather pilot

**Quality checks only.** These eight ERA5 grid cells cover two small test areas. They cannot represent Malaysia, Bangladesh, their states or their divisions. No observations were joined to cases. Population weights, observation release dates and versions available at past issue times are unverified. All rows carry `REAL_ERA5_GRID_QC_ONLY`, with null `available_at_issue`.

| Test area | Included coordinates, °N × °E | Local years | Complete grid periods |
| --- | --- | --- | --- |
| Malaysia | 3.00 and 3.25 × 101.50 and 101.75 | 2014–2025 | 2,500 weeks and 576 months |
| Bangladesh | 23.75 and 24.00 × 90.25 and 90.50 | 2020–2025 | 288 months |

The four corners of each [predefined box](../../src/denguecast/ingest/access.py) were requested from the [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) with ERA5 alone, nearest grid selection and altitude correction disabled. The [18 receipts](manifest.csv) give the requests, UTC retrieval times and SHA-256 digests of the raw JSON. Retrieval was on 28 December 2026 in Singapore time. Responses stay in the ignored local cache. A fresh API response can differ, including its server timing metadata.

## What was checked

The [audit](quality.json) covers 631,200 local grid hours, excluding UTC padding. Each annual response had the requested coordinates, units, continuous UTC timestamps and finite readings. The calculation uses local standard time in Kuala Lumpur (UTC+8) and Dhaka (UTC+6) for these years.

- Convert hourly temperature and dew point in °C to local calendar days. Average the 24 instantaneous temperatures and derived humidities from local midnight through 23:00. Include the 24 preceding-hour precipitation amounts stamped 01:00 through the following midnight. Totals are precipitation in mm, with the provider's precision.
- Calculate relative humidity over water as `100 × exp(17.67 × (Td/(243.5 + Td) − T/(243.5 + T)))` using [saturation vapour pressure](https://www.weather.gov/media/epz/wxcalc/rhTdFromWetBulb.pdf). One reading at 23.75°N, 90.50°E on 23 December 2023 at 22:00 UTC had air temperature 15.5°C and dew point 15.6°C. Retain the original pair. Cap only derived humidity at 100% for this check and log the exception. Larger excesses stop processing. Revisit the rule before study use.
- Combine consecutive local days into complete Sunday–Saturday weeks or calendar months. For weekly Malaysia summaries, exclude four days at each end per cell. Keep interior weeks that cross years. Monthly data include every day. Weekly and monthly totals overlap.
- [era5_periods.parquet](era5_periods.parquet) stores inclusive `start` and `end`, coordinates, unit and country. The columns `tmean_c`, `tmin_c` and `tmax_c` are the mean and extremes of the hourly samples over a period. They are distinct from continuous-time extremes. `precipitation_mm` is summed and `rh_pct` averaged. The file contains 3,364 rows and no administrative identifiers.

## Reproduction

From the repository root, use the first command only with network access and within the provider’s [non-commercial terms and request limits](https://open-meteo.com/en/terms). Cached responses are verified and reused. The second command requires a fresh output directory.

```sh
uv run --locked python -m denguecast.ingest.era5
uv run --locked python -m denguecast.process.climate --out .local-review/weather-check
```

A later modelling decision needs verified boundary masks, dated weights and a full spatial extract with [historical release evidence](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=overview). The retrieval clock does not establish availability in a historical replay.

## Credit and licence

Contains modified Copernicus Climate Change Service information (2026). Source data from [ERA5 hourly data on single levels](https://doi.org/10.24381/cds.adbb2d47), ECMWF and the Copernicus Climate Change Service, accessed via [Open-Meteo](https://open-meteo.com/). The [API data licence](https://open-meteo.com/en/licence) is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived weather table is shared on those terms. Changes include time conversion, a flagged humidity calculation and aggregation. The providers do not endorse these calculations. Neither the European Commission nor ECMWF is responsible for use of the information.
