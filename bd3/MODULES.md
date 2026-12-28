# Existing code inventory

Each pre-pivot module is classified by its role in v3. ARCHIVE keeps the old implementation intact. KEEP includes regression coverage of legacy constraints. ADAPT means new wrappers or reuse of design elements in bd3. No old study settings carry authorisation into v3.

| Module | Status | Reason |
|---|---|---|
| `.github/workflows/archive-two-country.yml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `.github/workflows/availability.yml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `.github/workflows/tests.yml` | KEEP | Reusable library, source indexing or test infrastructure |
| `.pre-commit-config.yaml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `checks/map_browser.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `config/bangladesh.yaml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `config/malaysia.yaml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `config/probes.yaml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `config/project.yaml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `docs/protocol.css` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `docs/render.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `docs/render_options.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `paper/part_c/screen_titles.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `paper/print.css` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `paper/render.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/_quarto.yml` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `site/demo/app.js` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/demo/index.html` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/demo/style.css` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/live/contract.mjs` | ARCHIVE | Earlier protocol and schema cannot release v3 forecasts |
| `site/live/core.mjs` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/live/index.html` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `site/live/map.css` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/live/map.mjs` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/live/offline.js` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/live/vendor/leaflet.css` | KEEP | Reusable library, source indexing or test infrastructure |
| `site/live/vendor/leaflet.js` | KEEP | Reusable library, source indexing or test infrastructure |
| `site/live/words.mjs` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `site/status.css` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/eligibility.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/evaluate/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/evaluate/bank_audit.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/evaluate/checks.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/evaluate/receipt.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/evaluate/rolling.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/evaluate/scores.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/evaluate/secondary.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/evaluate/stress.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/evaluate/transfer.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/explain/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/explain/analysis.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/explain/report.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/features/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/features/asof.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/forecast/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/history_support.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/holdout.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/ingest/access.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/bulk.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/bulk_check.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/compare.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/era5.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/geography.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/indexes.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/ingest/inventory.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/probe.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/ingest/structure.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/literature/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/literature/__main__.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/literature/matrix.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/literature/metadata.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/local/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/local/fixture.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/local/intake.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/local/outputs.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/local/run.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/models/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/models/bank.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/models/calibration.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/models/dlnm.R` | ARCHIVE | No distributed-lag weather modelling in v3 |
| `src/denguecast/models/experiment.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/origins.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/process/__init__.py` | KEEP | Reusable library, source indexing or test infrastructure |
| `src/denguecast/process/climate.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/process/regional.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/process/synthetic.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `src/denguecast/process/webmap.py` | ARCHIVE | Two-country-specific input, workflow, publication or research design |
| `src/denguecast/vintages.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `tests/map.test.mjs` | KEEP | Retain regression and safety checks |
| `tests/test_amendment.py` | KEEP | Retain regression and safety checks |
| `tests/test_asof.py` | KEEP | Retain regression and safety checks |
| `tests/test_demo.py` | KEEP | Retain regression and safety checks |
| `tests/test_diagnostics.py` | KEEP | Retain regression and safety checks |
| `tests/test_eligibility.py` | KEEP | Retain regression and safety checks |
| `tests/test_geography.py` | KEEP | Retain regression and safety checks |
| `tests/test_history_support.py` | ADAPT | Reuse logic with district weeks, lead-specific safeguards or reviewed UI |
| `tests/test_literature.py` | KEEP | Retain regression and safety checks |
| `tests/test_manuscript.py` | KEEP | Retain regression and safety checks |
| `tests/test_models.py` | KEEP | Retain regression and safety checks |
| `tests/test_private_intake.py` | KEEP | Retain regression and safety checks |
| `tests/test_probes.py` | KEEP | Retain regression and safety checks |
| `tests/test_project.py` | KEEP | Retain regression and safety checks |
| `tests/test_protocol.py` | KEEP | Retain regression and safety checks |
| `tests/test_realmap.py` | KEEP | Retain regression and safety checks |
| `tests/test_scores.py` | KEEP | Retain regression and safety checks |
| `tests/test_stage4_climate.py` | KEEP | Retain regression and safety checks |
| `tests/test_stage4_synthetic.py` | KEEP | Retain regression and safety checks |
