# denguecast-asia
Probabilistic climate-informed dengue early warning for Malaysia and Bangladesh

**Stage 0 · Research software setup**

This repository will support a weekly dengue forecasting study in Malaysia and Bangladesh.
It contains no case data, forecasts or evaluation results. See the [checkpoint record](docs/PROGRESS.md).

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
Stage 0 uses no data credentials. With Quarto installed, `quarto preview site` opens the
project status page. It contains no risk map or warnings.

## Study plan

**Probabilistic Climate-Informed Dengue Early Warning in Tropical Asia: A Leakage-Safe, Cross-Country Evaluation in Malaysia and Bangladesh**

The proposed forecasts cover 1, 2, 4 and 8 weeks ahead. The study will compare
23 predicted quantiles against a seasonal-naive baseline using relative Weighted
Interval Score. Each input must have been available on the forecast issue date.
Weekly data coverage, delays, licensing and cross-country comparability require verification.

## Repository map

| Path | What it does |
| --- | --- |
| `.python-version`, `pyproject.toml`, `uv.lock` | Set Python 3.12, define the package and tools, and fix dependency versions. |
| `config/project.yaml` | Records the horizons, quantiles, outbreak rule, evaluation settings and inactive test period. |
| `config/malaysia.yaml`, `config/bangladesh.yaml` | List candidate sources and unresolved country decisions. |
| `src/denguecast/` | Reserves separate modules for ingest, processing, features, models, evaluation, explanations and forecasts. |
| `data/raw/manifest.csv`, `data/processed/` | Keep a public provenance index and local derived files. Raw downloads are ignored by Git. |
| `docs/DATA_DICTIONARY.md`, `docs/EXPERIMENT_LOG.csv` | Provide templates for source evidence, variable definitions and run provenance. |
| `docs/DECISION_RULES.md`, `docs/DECISIONS.md`, `docs/PROGRESS.md` | Distinguish planned rules, decisions taken and verified progress. |
| `notebooks/`, `results/`, `paper/` | Reserve space for exploration, logged outputs and script-generated figures and tables. |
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
supported by source evidence. The final test window has no dates yet. The Stage 3
data reader must enforce access control, and Stage 5 must test leakage in actual
features before any experimental result counts.
