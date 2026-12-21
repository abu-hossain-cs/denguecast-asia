# Stage 2 review · Literature and research question

**PASS (AI) — awaiting author review** · Evidence cut 21 December 2026

[Download the Excel workbook](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/main/paper/literature/literature_matrix.xlsx) · [Read the proposed contribution](../../paper/sections/03_research_gap.md) · [Inspect the five comparisons](../../paper/literature/COMPARISONS.md)

## Main finding

A working dengue warning platform, a probabilistic ensemble and a SHAP analysis all have precedents. The useful question is how much weather adds when forecasts have the same information deadline. If comparable monthly outcomes exist, we can also measure how much local adaptation a transported model needs. The [Vietnam evaluation](https://doi.org/10.1371/journal.pgph.0005867), [Bangladesh district study](https://doi.org/10.3390/tropicalmed11030073) and [Peru benchmark](https://doi.org/10.1098/rsos.241870) constrain the claim.

## Checkpoint

| Requirement | Status | Evidence |
| --- | --- | --- |
| Original 12 papers and at least 3 more | PASS (AI) | 12 original + 7 added = 19. A separate correction is excluded. All have matched DOIs in both registries and checked full-text PDFs. |
| Reading status and 12 columns | PASS (AI) | All 19 are labelled “Full text, AI-extracted, author verification pending”. Zero abstract-only entries and zero personal reads recorded. Quartiles retain the prescribed verification marker. |
| Search and decisions | PASS | Five Europe PMC searches, 128 hits, 117 unique, 3 prior records, 7 additions and 107 unassessed. This is a targeted review. |
| Competitors | PASS (AI) | Malaysia, Bangladesh, Vietnam, Peru and Sierra Leone. Each row distinguishes lead, uncertainty, validation and deployment. |
| Manuscript | PASS (AI) | Introduction, Related Work and gap/novelty drafts cite the extracted evidence. No claim of priority. |
| Local quality checks | PASS | Ruff lint and formatting, 38 tests, workbook formulas, link targets and citation eligibility. |
| Author verification and approval | Pending | No personal reading, endorsement or data clearance inferred. The amended checkpoint permits protocol work. |

## Files changed

| Purpose | Files |
| --- | --- |
| Review records | [Workbook](../../paper/literature/literature_matrix.xlsx), [reading list](../../paper/literature/READING_LIST.md), [methods](../../paper/literature/README.md), [evidence](../../paper/literature/evidence.json), [comparisons](../../paper/literature/COMPARISONS.md) |
| Traceability | [Queries](../../paper/literature/searches.json), [hits](../../paper/literature/search_hits.csv), [PDF audit](../../paper/literature/full_text_audit.csv), [DOIs](../../paper/literature/project_dois.txt), [metadata](../../paper/literature/metadata.json), [BibTeX](../../paper/references.bib) |
| Manuscript | [Introduction](../../paper/sections/01_introduction.md), [Related Work](../../paper/sections/02_related_work.md), [research gap and novelty](../../paper/sections/03_research_gap.md) |
| Controls | [Tests](../../tests/test_literature.py), [overview](../../README.md), [progress](../PROGRESS.md), [decisions](../DECISIONS.md) and this review |

## Open questions and recommendations

| Question | Recommended answer |
| --- | --- |
| What claim should lead the paper? | Lead with paired forecast comparisons under documented information deadlines. Treat software and attribution as supporting contributions. |
| Should the paper promise international transfer? | Keep it conditional on compatible calendar-month counts. Preserve weekly Malaysia forecasts separately. Drop the transfer claim if the outcomes differ. |
| How should ambiguous findings be handled? | Preserve the warnings on records 4, 15, 18 and 20. Use the detailed results over a conflicting summary and avoid relying on disputed denominators. |
| What remains for the author? | Review the proposed contribution and corrections. No separate DOI list or reading confirmations are required for progression. |

No modelling, data request, deployment or locked test access occurred in Stage 2.
