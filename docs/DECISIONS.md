# Decisions

All dates use Malaysia time. Entries describe software setup and the existing
research plan. The researcher has not approved a study protocol or a data source.

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Start with Stage 0 only. | The build prompt requires a separate session for each stage and a passing checkpoint before advancing. | P06 Master Build Prompt v1.0, “Read this before you start” and Stage 0. |
| 2026-12-21 | Use Python 3.12, uv and a small initial environment. | The setup and configuration tests only need PyYAML, Ruff, pytest and pre-commit. Add scientific packages when their stage requires them. | [Project settings](../pyproject.toml) and [dependency lock](../uv.lock). |
| 2026-12-21 | Use 42 as the initial seed. | The prompt requests a reproducible seed without specifying a value. No experiments have used it. | [Project configuration](../config/project.yaml). |
| 2026-12-21 | Carry forward the four horizons, 23 quantiles and prior-season outbreak rule. | These are fixed design inputs from the master prompt. | [Project configuration](../config/project.yaml) and [tests](../tests/test_project.py). |
| 2026-12-21 | Leave the test period locked with both dates unset. | The researcher will review dates at the protocol stage. A setting alone cannot enforce data access. | P06 Master Build Prompt, Stages 3 and 11. |
| 2026-12-21 | Treat both sets of sources and reporting delays as unverified. | The guide lists candidates. Stage 1 must establish evidence before approval of coverage or resolution. | Guide pp. 7–8 and 21–24, [Malaysia](../config/malaysia.yaml), [Bangladesh](../config/bangladesh.yaml). |
| 2026-12-21 | Keep raw downloads out of Git and use header-only provenance and experiment logs. | There is no evidence of reuse rights and there are no experiments. | [Git exclusions](../.gitignore), [manifest](../data/raw/manifest.csv), [log](EXPERIMENT_LOG.csv). |
| 2026-12-21 | Keep the original MIT copyright and use collective contributor attribution in the software citation stub. | No person, institutional affiliation or paper authorship has been confirmed. | [Citation stub](../CITATION.cff) and guide p. 23. |
| 2026-12-21 | Run CI on pushes, pull requests and manual dispatch. | Pushes are required by Stage 0. The other triggers support review and rechecks without data credentials. | [Workflow](../.github/workflows/tests.yml) and [uv integration guide](https://docs.astral.sh/uv/guides/integration/github/). |
| 2026-12-21 | Preserve the existing repository and enable tracking of Quarto sources. | The initial Python ignore file excluded the entire site folder. Only the generated site should be ignored. | [Initial commit](https://github.com/abu-hossain-cs/denguecast-asia/commit/89a9d213c8951fe38c74fe10d9aa447942c9ac41) and [updated ignore rules](../.gitignore). |

## Stage 1 · Source feasibility

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Record the researcher's conditional approval of state–week for Malaysia. | No public panel across states has met the five-season rule. The next route is an aggregate MOH extract. | Researcher response on 21 December and [Malaysia configuration](../config/malaysia.yaml). |
| 2026-12-21 | Record the researcher's conditional approval of division–month for Bangladesh, subject to DGHS verification. | A complete district-week panel across five seasons was not established. Treat the monthly workbook as unverified. | Researcher response on 21 December, [Bangladesh configuration](../config/bangladesh.yaml) and [coverage](DATA_FEASIBILITY.md). |
| 2026-12-21 | Leave the title and Malaysia horizons unchanged. Do not assign monthly horizons. | The approvals cover further data verification. Cross-country transfer still requires compatible definitions and calendar alignment. | [Decision rules](DECISION_RULES.md) and [project settings](../config/project.yaml). |
| 2026-12-21 | Add iDengue, the restricted eDengue study, an independent daily division compilation and OpenDengue as checks on the initial candidates. | Annual totals and partial report archives cannot establish weekly availability. The extra records test possible alternatives. | [Request registry](../config/probes.yaml) and [dictionary](DATA_DICTIONARY.md). |
| 2026-12-21 | Exclude the 2018 Malaysian state group with a conflicting OpenDengue source identifier. | Its UUID links to Indonesia and DHF. Its true provenance and outcome are unresolved. | [Inventory](evidence/structure.json), group MYS / Admin1 / Year / Total. |
| 2026-12-21 | Preserve unknown reporting delays, unapproved denominators and the locked test settings. | A dated release is insufficient to establish availability at forecast time. No test period has been selected. | [Timing review](DATA_FEASIBILITY.md) and [access evidence](../data/raw/manifest.csv). |
| 2026-12-21 | Keep all downloaded files local and log failed attempts. | Coverage, terms and release history differ across providers. Retrieval success alone cannot establish suitability. | [Evidence notes](evidence/README.md). |

## Stage 2 · Literature support

| Date | Decision | Reason | Evidence |
| --- | --- | --- | --- |
| 2026-12-21 | Start with 12 unscreened paper records and link a correction separately. | The guide and earlier data review supplied leads. No researcher-confirmed reading log was available. The correction is linked to the original scoring article and cannot count as a second study. | [Reading list](../paper/literature/READING_LIST.md), [PLOS correction](https://doi.org/10.1371/journal.pcbi.1010592) and P06 guide pp. 5–6, 14. |
| 2026-12-21 | Use Crossref publication years for the bibliography and preserve OpenAlex years separately. | The Selangor paper appeared online in 2024 and in its journal issue in 2025. Both records share a DOI. | [Article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC11570709.1/PMC11570709.1.pdf) and [registry checks](../paper/literature/metadata.json). |
| 2026-12-21 | Keep official DOI links separate from verified PDF links. | The Penang landing page served unrelated article metadata during a check. The direct PDF matched the intended title and DOI. Unpaywall links for later imports must be checked before being marked verified. | [Publisher PDF](https://journals.itb.ac.id/index.php/jmfs/article/download/25266/7158), [Crossref](https://api.crossref.org/works/10.5614/j.math.fund.sci.2025.57.1.2) and PDF_Tracker. |
| 2026-12-21 | Keep manuscript evidence and gap approval pending. | A title-based comparison suggestion is insufficient for a novelty claim. The researcher controls full reads and the approved paragraph. The temporal units remain conditional and incompatible for a direct weekly comparison. | P06 Stage 2, [review workbook](../paper/literature/literature_matrix.xlsx), [draft outlines](../paper/sections/) and [country decisions](DATA_FEASIBILITY.md). |
| 2026-12-21 | Adopt the 12 verified papers for the first round of reading. | The researcher selected this set and confirmed zero full reads. Keep the correction with paper 10 and preserve the 15-paper checkpoint. | Researcher confirmation and [reading order with workbook serial numbers](../paper/literature/READING_LIST.md). |
| 2026-12-21 | Apply the amended AI extraction checkpoint and proceed to Stage 3. | The researcher expressly replaced personal reading with full-text AI extraction pending author review. Author checks remain separate. | [Stage 2 review](reviews/STAGE_2.md) and [evidence register](../paper/literature/evidence.json). |
| 2026-12-21 | Count 19 papers and exclude the linked correction. | Seven full-text articles supplement the original twelve. The search was targeted. Unassessed records do not justify absence claims. | [Search register](../paper/literature/search_hits.csv) and [audit](../paper/literature/full_text_audit.csv). |
| 2026-12-21 | Narrow the contribution to matched timing, weather contribution, adaptation and explanatory stability. | Existing studies evaluate probabilistic scoring, working platforms, warning maps and explanations. Transfer needs comparable monthly targets. | [Comparators](../paper/literature/COMPARISONS.md) and [gap draft](../paper/sections/03_research_gap.md). |
