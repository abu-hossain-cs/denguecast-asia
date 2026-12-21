# Literature evidence and review method

[Reading list](READING_LIST.md) · [Excel workbook](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/main/paper/literature/literature_matrix.xlsx) · [Five comparisons](COMPARISONS.md) · [Stage 2 review](../../docs/reviews/STAGE_2.md)

## Scope and selection

This targeted literature review addresses dengue forecasting in Malaysia and Bangladesh, operational warning systems, external validation, probabilistic scoring and model explanations. The original 12 papers were retained for local evidence, data provenance or methods. The correction to record 10 is linked as record 13, outside the paper count. Seven new articles were selected to cover complementary designs, including two relevant probabilistic evaluations outside Asia.

The five [Europe PMC searches](searches.json) on 21 December 2026 returned 128 rows. The [search register](search_hits.csv) preserves every position and identifier. Deduplication used a lower-case DOI, then PMCID or source and identifier when necessary. There were 117 distinct records, including three already in the collection. Seven were added. The other 107 were left unassessed for this targeted sample. Repeats are identified by the position of their earliest hit. An unassessed record is not an exclusion. General web discovery informed the topics. Only the reproducible database searches contribute to the totals. Eleven earlier suggested queries remain explicitly planned.

For each selected addition we required a relevant forecasting, evaluation or interpretation question, a research article with accessible methods and results, matching DOI records at Crossref and OpenAlex, no OpenAlex retraction flag and a freely accessible complete article. The retained papers include contextual and methodological contributions. Only five are used as close performance or deployment comparators. This search cannot establish publication priority.

## Extraction and verification

Every main article PDF, including the correction, matched its SHA-256 and contained its DOI. Text was extracted in plain and layout-preserving passes. Automated processing covered the 324 text-bearing pages. Sentence screening for design, numerical results and limitations guided targeted checks of the source text, figures and tables. A full-text AI extraction is distinct from independent author verification or a line-by-line audit of every supplement. There were no abstract-only entries in this set. No publisher files or extracted article text are redistributed.

- [Metadata](metadata.json) keeps the registry responses in normalised form and records the direct PDF URL, byte count and checksum. The [audit](full_text_audit.csv) records the processed page count, text checksum and words. The PDF hash identifies the version. Word counts and text hashes depend on PDF extraction software.
- [Evidence](evidence.json) mirrors the narrative columns of the workbook. Its page references are PDF page positions. Numerical claims belong to the cited studies. They are not DengueCast results.
- The original Penang DOI landing page served mismatched metadata when checked. Use the matched direct PDF. The Selangor paper has different online and issue years. Record 18 has inconsistent geographic denominators. Record 20 has conflicting performance summaries. These caveats remain visible in the matrix.

## Workbook guide

| Tab | How to interpret it |
| --- | --- |
| Literature_Matrix | Twelve fields per paper. L opens the DOI and M opens the checked PDF. Journal quartiles require independent SJR or JCR verification for the year and category. |
| Search_Log | EP1–EP5 ran. Q01–Q11 are proposals. Export counts include overlaps. |
| Screening_Log | E gives the inclusion decision. F records extraction status. G dates the extraction, H records the reason and I identifies the original source or search position. J counts unique included AI-extracted papers. L tracks author verification independently. |
| Closest_Competitors | Each row names its study and sources. Complete means the comparison fields are populated. Unreported deployment or validation is explicitly qualified. |
| Research_Gap_Matrix | Record numbers link to the PDF evidence. C15 remains Pending until the author approves the draft in D15. |
| XAI_Literature | XQ1–XQ5 identify available evidence, interpretation limits and remaining questions. |
| PDF_Tracker | Document identity, access and licensing labels are separate from reading status. Check the original licence before reuse. |

## Import a list of DOIs

From the repository root, save a UTF-8 text file under `.local-review/` with
one DOI or doi.org URL per line. Blank lines and lines starting with `#` are
ignored. The script performs identifier lookups only. The example below
rechecks the project list. Replace the input filename for a new batch.

In PowerShell, enter your contact email locally when prompted. The command
passes it to Crossref and Unpaywall. Keep private files and credentials out
of Git, screenshots and chat.

```powershell
$env:LITERATURE_EMAIL = Read-Host "Contact email for the metadata services"
uv run --locked python -m denguecast.literature paper/literature/project_dois.txt --out .local-review/batch01
```

In Bash the equivalent is

```bash
read -r -p 'Contact email for the metadata services: ' LITERATURE_EMAIL
export LITERATURE_EMAIL
uv run --locked python -m denguecast.literature paper/literature/project_dois.txt --out .local-review/batch01
```

For a second batch, close the workbook, keep the edited copy with its
`metadata.json`, and use a new output directory.

```sh
uv run --locked python -m denguecast.literature .local-review/more.txt --source .local-review/batch01 --out .local-review/batch02
```

The importer preserves existing rows, notes, reading decisions and keys.
It fills reserved slots up to 100 records, including the starting set. An
existing destination or a full template stops the import. Open the new copy
in a spreadsheet application to recalculate the linked fields.

| Output | Meaning |
| --- | --- |
| `literature_matrix.xlsx` | New records enter as unread and unscreened. Only a verified DOI is linked in L. Potential free links appear in the PDF tracker as **Candidate only**. Verify access and document identity before linking column M. |
| `metadata.json` | Cumulative records that passed the Crossref checks. Older rows keep the original verified version and PDF evidence. |
| `lookups.json` | Results of this batch, including mismatches, skipped services, rechecks and errors. Compare changes to existing records here. Check any year discrepancy, retraction or correction before using a source. |
| `references.bib` | Cumulative Crossref bibliography. Review changes before replacing the [paper bibliography](../references.bib). A bibliography entry alone cannot support a claim in the manuscript. |

[Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)
supplies the citation fields. A matching DOI, title, venue, author list
and publication year are required. The importer supports journal and
proceedings papers. Unresolved rows stay in the lookup log and return exit
code 1. Check malformed identifiers against the publisher. Quartiles remain
**TO VERIFY (SJR/JCR)** until the researcher checks the journal, category
and year against SJR or JCR.

[OpenAlex](https://help.openalex.org/api/authentication/) provides an
independent DOI, title, year, venue and access check. The importer can read
`OPENALEX_API_KEY` locally if configured. [Unpaywall](https://unpaywall.org/api/v2)
requires a contact email. Without `LITERATURE_EMAIL`, the log records the
skipped request and the other lookups continue. The initial review used
directly checked publisher and PubMed Central PDFs. No live Unpaywall request
was made for that review.

Check a downloaded PDF locally with `Get-FileHash -Algorithm SHA256` in
PowerShell or `sha256sum` in Bash, followed by the filename. A changed hash
requires checking the version and document again. Keep PDFs and raw database responses private. The search register contains public bibliographic metadata and review decisions.
