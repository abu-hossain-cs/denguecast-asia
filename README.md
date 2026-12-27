# denguecast-asia
Probabilistic climate-informed dengue early warning for Malaysia and Bangladesh

**Stage 4 · Protocol v2 approved on 28 December 2026 · Stopped at the data gate**

[Stage 4 review](docs/reviews/STAGE_4.md) · [OSF guide for the author](docs/OSF_REGISTRATION.md) · [Planned limitations](paper/sections/limitations.md) · [Weather checks](data/climate_pilot/README.md)

The author approved acquisition, checks and pipeline code only. The [protocol-v2 tag](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v2) preserves the design reviewed by the author. The PDF below adds the approval record and explains the 31 July 2024 ceiling for training targets in both evaluations.

[Historical change table](docs/reviews/STAGE_3_V2.md) · [Protocol](docs/PROTOCOL.md) · [PDF](docs/PROTOCOL.pdf) · [Forecast dates](docs/forecast_origins.csv) · [Preserved v1](https://github.com/abu-hossain-cs/denguecast-asia/tree/protocol-v1)

Full 2023 and 2024 are for validation. Full 2025 is reserved for recalibration. The 2026 retrospective test is locked. The 2027 prospective evaluation will accept only forecasts archived by their issue dates. Neither country is cleared for modelling.

**Stage 2 · PASS (AI) — awaiting author review**

The [Stage 2 review](docs/reviews/STAGE_2.md) links the [19 papers and one correction](paper/literature/READING_LIST.md), [Excel workbook](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/main/paper/literature/literature_matrix.xlsx), [five comparisons](paper/literature/COMPARISONS.md) and [manuscript drafts](paper/sections/). AI extraction and author verification are tracked separately.

### Data feasibility

The current review supports further verification of **state-week data for
Malaysia** and **division-month data for Bangladesh**. Both decisions are
conditional. The source files and publication history still require verification
before either series can support forecasts.

- Read the [country decisions](docs/DATA_FEASIBILITY.md) and [data dictionary](docs/DATA_DICTIONARY.md).
- Inspect the [access log](data/raw/manifest.csv), [evidence](docs/evidence/structure.json)
  and [checkpoint record](docs/PROGRESS.md).
- See the [historical probe instructions and current restrictions](docs/evidence/README.md),
  or see the [unsent aggregate data requests](docs/DATA_REQUESTS.md).

The repository includes licensed weather summaries for eight grid cells and an audit of fictional reports. It contains no surveillance counts or model results. The data requests remain unsent.

## Reproduce the synthetic check

Use a new output directory. The command writes a marked CSV, two Parquet files and a quality report under `SYNTHETIC_ONLY`. It has no input path for real case records and needs no credentials or network access.

```sh
uv run --locked python -m denguecast.process.synthetic --out data/processed
```

Compare the output with the [recorded checks](docs/evidence/stage4_synthetic.json). The [weather pilot](data/climate_pilot/README.md) has a separate cache, command and licence. Its rows cannot establish historical availability for modelling.

> Research tool. Not an official health warning. For official advice follow the Ministry of Health Malaysia or DGHS Bangladesh.

## Run the local checks

Open a terminal in the folder that contains `pyproject.toml`. The commands work in
PowerShell and Bash with [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git.

```sh
uv python install 3.12
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
uv run --locked pre-commit run --all-files
```

To run the same hooks before each local commit, use `uv run --locked pre-commit install`.
The tests run offline without source credentials. With Quarto installed, `quarto preview site` opens the
project status page. It contains no risk map or warnings.

## Study plan

**Probabilistic Climate-Informed Dengue Early Warning in Tropical Asia: A Leakage-Safe, Cross-Country Evaluation in Malaysia and Bangladesh**

The primary Malaysia design covers 1, 2, 4 and 8 weeks ahead. The proposed common monthly
horizons are 1 and 2 calendar months, conditional on comparable reported counts. The study will compare
23 predicted quantiles against a seasonal-naive baseline using relative Weighted
Interval Score. Each input must have been available on the forecast issue date.
Weekly data coverage, delays, licensing and cross-country comparability require verification.

## Repository map

| Path | What it does |
| --- | --- |
| `.python-version`, `pyproject.toml`, `uv.lock` | Set Python 3.12, define the package and tools, and fix dependency versions. |
| `config/project.yaml` | Records the horizons, quantiles, outbreak rule, evaluation settings and protected evaluation periods. |
| `config/malaysia.yaml`, `config/bangladesh.yaml` | Record conditional units and link source IDs to public probes. |
| `src/denguecast/` | Contains source checks and weather retrieval in `ingest/`, synthetic and climate pipelines in `process/` and reference tools in `literature/`. |
| `data/raw/manifest.csv`, `data/processed/` | Keep a public provenance index and local derived files. Raw downloads are ignored by Git. |
| `docs/DATA_DICTIONARY.md`, `docs/EXPERIMENT_LOG.csv` | Describe source fields and reserve an experiment log for model runs. |
| `docs/DECISION_RULES.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md` | Distinguish planned rules, decisions taken and verified progress. |
| `paper/literature/`, `paper/references.bib`, `paper/sections/` | Track literature, verified references and manuscript sections awaiting evidence. |
| `notebooks/`, `results/`, `paper/figures/`, `paper/tables/` | Reserve space for exploration, logged outputs and script-generated figures and tables. |
| `site/` | Contains the Quarto project and a status page with the research disclaimer. |
| `tests/`, `.pre-commit-config.yaml`, `.github/workflows/tests.yml` | Check the configuration locally and on GitHub pushes and pull requests. |
| `.gitignore`, `.gitattributes` | Exclude credentials and local files, and normalise text line endings across systems. |
| `LICENSE`, `CITATION.cff` | Apply MIT to the software and provide provisional software citation metadata. Source data retain their own terms. |

## Check GitHub Actions

The [Tests workflow](https://github.com/abu-hossain-cs/denguecast-asia/actions/workflows/tests.yml)
runs on every push and pull request. For local development, clone the repository
to keep the original history and its GitHub remote.

```sh
git clone https://github.com/abu-hossain-cs/denguecast-asia.git
cd denguecast-asia
git rev-parse HEAD
```

Use the commit SHA to match the run in Actions. The progress log links the
evidence for the most recent verified checkpoint. A successful local run
cannot establish that a hosted run passed.

## Research boundaries

Keep credentials in local account configuration or GitHub secrets. Never include
keys, private URLs or source files in the public log. Record only measurements
supported by source evidence. Use the [guarded reader](src/denguecast/holdout.py) on dated partitions before opening observations. The 2026 retrospective and 2027 prospective outcomes are closed separately. Stage 4 is limited to acquisition, checks and pipeline code. The [data gate](src/denguecast/eligibility.py) requires evidence of source, case definition, reporting delay and reuse permission before fitting. A separate leakage check on actual features must pass before any experiment counts.
