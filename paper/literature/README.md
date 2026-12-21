# P06 literature review

[Open the reading list](READING_LIST.md) for direct, free PDFs or
[download the Excel workbook](https://raw.githubusercontent.com/abu-hossain-cs/denguecast-asia/main/paper/literature/literature_matrix.xlsx).
The initial queue contains 12 papers and one correction from the P06 guide,
the data-source review and a publisher's correction notice. All begin unread.
It is a starting set for screening. The researcher runs the database searches,
reads the papers, selects the closest studies and approves the gap.

## Working in the workbook

Start with a local copy. The first sheet has 12 fields. The amber cells are
editable review fields. The top row of counts updates from the other tabs.
Use the same serial number and BibTeX key for a given work throughout.

| Tab | What to record |
| --- | --- |
| Search_Log | Adapt the proposed searches to each database. Save the exact query, date, filters, hit count, exported count and search ID after running it. A blank count means unknown. Use **No access** when appropriate. |
| Literature_Matrix | Open the DOI in column L or the free PDF in M. Summarise the question, methods, results and limitations in G–J. Add page or table locators. The initial remarks in K are reading prompts. |
| Screening_Log | Enter the screening decision in E and reading status in F. Select **Read in full** only when you have read the entire paper. Record the date in G, rationale in H and search ID in I. Column J counts unique paper keys. A repeated key must be resolved before it counts. |
| Closest_Competitors | The five starting keys are suggestions based on titles. Replace them with the five most comparable studies after full reading. Fill E–K with evidence and source locations. Distinguish “not reported” from “not done”. Clear the old evidence if you change a key. The completion count checks that all fields are filled, leaving the scientific judgement to you. |
| Research_Gap_Matrix | Test each question against contrary evidence. In D15 write one paragraph covering what is known, the unresolved question and the proposed contribution. Record supporting keys and pages in E15. Only the researcher may set C15 to **Approved** after editing the paragraph. |
| XAI_Literature | Record the forecast being explained, lag groups, effect shapes, transfer, seasonal stability and individual alerts as applicable. Describe associations without causal language. |
| PDF_Tracker | Track access separately from reading. Match the title and DOI on the document. Record the date, SHA-256 and access conditions. The OpenAlex licence label is a lead. Check the original notice before any reuse. |

The guide's initial target is 15–20 full reads, followed by a broader review.
The checkpoint requires at least 15, a substantiated five-study comparison
and the researcher's edited, approved gap. A verified DOI or a working link
does not satisfy a reading requirement. Do not claim priority without a
documented search. Follow the [decision rules](../../docs/DECISION_RULES.md)
if an equivalent transfer evaluation with WIS already exists.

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
requires checking the version and document again. Keep PDFs and database
exports private. Only public metadata, links and checksums belong in this
repository.

## Writing and scope

The two [manuscript outlines](../sections/) mark missing evidence with
`[NEEDS SOURCE]`. After a full read, use the exact key in column C of
`Screening_Log` for citations. Attach page references to notes. Verify
the citation against the paper before replacing a placeholder.

Malaysia state–week and Bangladesh division–month remain conditional units
for source verification. Do not convert monthly totals to artificial weeks,
equate admissions with all cases or assume that forecast horizons align.
See [country evidence](../../docs/DATA_FEASIBILITY.md). No protocol or
modelling decisions follow from this workbook.
