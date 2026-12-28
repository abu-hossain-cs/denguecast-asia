# Historical source review

**Protocol v2.1 protection.** The commands below describe the earlier review. A full replay is now blocked before download because the original registry includes unbounded or live resources. The original 2026 archive must stay closed. For permitted future checks use a separately scoped, date-bounded development extract through 2025. A checksum does not establish its time coverage. The existing public manifest contains metadata only.

The 21 December 2026 review paired [17 country-specific candidates](../../config/)
with [59 public requests](../../config/probes.yaml) and two optional climate
samples. The [manifest](../../data/raw/manifest.csv) has 69 rows. Seven public
resources are indexed under both countries. The Khulna CSV has an earlier 503
and a successful retry. Group by `resource_id` and use the last attempt to
reproduce the 61 distinct outcomes in [structure.json](structure.json).

## Run locally

From the checkout root, use Python 3.12 and the committed dependency lock.

```sh
uv sync --locked --group probe
uv run --locked --group probe python -m denguecast.ingest.probe --run review1 --with-cds
uv run --locked --group probe python -m denguecast.ingest.probe --recheck review1
```

The first probe creates a new directory under `data/raw/probes/review1/`.
Omit `--with-cds` for public metadata and source files only. The command prints
each access status and exits with code 1 if any resource remains unavailable.
Inspect the manifest even when the exit code is 1. A parser failure is reported
separately. Use a fresh name or omit `--run` on subsequent downloads.

The offline recheck validates every successful file against its saved SHA-256
and size before rebuilding the local structural inventory. It requires the
original local files. A fresh checkout includes only the metadata, so download
a new run before using the offline command. Mutable websites and releases may
change. Compare differences and retain the original evidence before updating
any reviewed record. The probe never overwrites the committed inventory.

## Check authenticated access independently

The [two sample requests](cds_requests.json) each cover one historical hour
over a small box and ask for temperature, dewpoint and precipitation.
The 21 December checks stopped before submission because credentials were absent.
The catalogue, field list and licence were independently accessible.

Follow the [official CDS setup](https://cds.climate.copernicus.eu/en/how-to-api)
and accept the [dataset terms](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download)
in the CDS account. Use a private local `~/.cdsapirc` or `CDSAPI_KEY` environment
variable. Never paste tokens into chat, configuration tracked by Git or logs.
Run only the two climate checks with the following command.

```sh
uv run --locked --group probe python -m denguecast.ingest.probe --only-cds
```

Check for an HTTP 200, GRIB header and checksum for each country. The GRIB
header establishes retrieval only. Unit checks and processing belong to Stage 4.

## How the evidence is generated

| Module under `src/denguecast/ingest/` | Role |
| --- | --- |
| `probe.py` | Matches country entries to the public registry, deduplicates requests, records attempts and runs the inventory. |
| `access.py` | Downloads with size limits, removes sensitive URL parameters, checks formats and published hashes, and handles optional CDS access. |
| `indexes.py` | Reads catalogue entries, report links, headings and publication dates. Legacy Bengali font extraction is approximate. A text match alone cannot certify a district table. |
| `structure.py` | Counts distinct calendar and area keys, reads Excel merges, and checks the joint resolution and provenance of OpenDengue rows. |
| `inventory.py` | Rechecks raw checksums and writes the structural summary. No case values are emitted. |
| `tests/test_probes.py` from the repository root | Exercises the manifest and parsers offline with synthetic fixtures and checks conditional approvals. |

The BBS table on PDF page 16 was checked separately with OCR because the
embedded text layer was empty. The [source table](https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-bbs/2024/12/e1e7c26845ec46deac17c68cdab4ba9f.pdf#page=16)
is the evidence for the labels. No population values were transcribed into
a study dataset. The PDF case-count error rate is unmeasured.
