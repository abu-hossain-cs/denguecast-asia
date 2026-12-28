# Manuscript for author review

[Manuscript.pdf](Manuscript.pdf) contains the protocol-v2.1 study design expressed as planned methods. The public-facing demonstration has no role in scientific inference. Four sections are intentionally blank. The [reporting checklist](EPIFORGE.md) distinguishes drafted items from items that still require evidence.

| Pages | Material |
| --- | --- |
| 1–2 | Abstract placeholder, Introduction and Related Work |
| 3–7 | Design, sources, models, scores, alerts, transfer and explanations |
| 8–9 | Results, Discussion and Conclusion placeholders, planned limitations and declarations |
| 10–11 | References |
| 12 | EPIFORGE crosswalk |

Edit the [section files](sections/) to revise the draft. The earlier research gap memo remains a working note. Its argument is integrated into Related Work. The [screened bibliography](references.bib) contains 19 studies and the linked correction, with author verification pending. The [supplementary bibliography](methods.bib) contains four method references checked against Crossref and two papers checked against the NeurIPS proceedings. These six references support methods and are outside the screening denominator. No external registration, release identifier, authorship declaration or permission is assumed.

For a local rebuild use Pandoc 3, Liberation Sans and Serif, and uv. From the repository root run

```sh
uv run --script paper/render.py
```

The script uses Pandoc citeproc and WeasyPrint. It halts for bibliography warnings or a changed reference count. The checked PDF used Pandoc 3.1.11.1 and WeasyPrint 66.0. Inspect page breaks after changing fonts or text. The script reads only project metadata, bibliographies, manuscript text and layout files.
