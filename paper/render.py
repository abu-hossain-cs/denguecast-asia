# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["weasyprint==66.0", "pyyaml==6.0.3"]
# ///
"""Build a typeset review PDF from the manuscript sections with Pandoc 3 and uv."""

import re
import subprocess
from pathlib import Path

import yaml
from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
TITLE = yaml.safe_load((ROOT.parent / "config/project.yaml").read_text())["paper_title"]


def section(name):
    s = (ROOT / "sections" / f"{name}.md").read_text().strip()
    return re.sub(r"^\*Draft for author review\..+?\*\n+", "", s, flags=re.M)


def sheet(code, source):
    return f"::: {{.sheet .{code}}}\n\n{source}\n\n:::"


def manuscript():
    first = "# " + TITLE + " {.title}\n\n" + section("00_abstract") + "\n\n"
    pages = [
        sheet("start", first + section("01_introduction")),
        sheet("related", section("02_related_work")),
    ]
    parts = re.split(
        r"\n\n(?=## (?:Surveillance eligibility|Forecast dist|Accuracy,|Transfer and))",
        section("04_methods"),
    )
    if len(parts) != 5:
        raise ValueError("Check manuscript pagination")
    for i, part in enumerate(parts):
        pages.append(sheet(f"method{i}", part))
    empty = "\n\n".join(section(n) for n in ("05_results", "06_discussion", "07_conclusion"))
    pages.append(sheet("limits", empty + "\n\n" + section("limitations")))
    pages.append(sheet("declarations", section("08_declarations")))
    pages.append(sheet("references", "# References\n\n::: {#refs}\n:::"))
    pages.append(sheet("checklist", (ROOT / "EPIFORGE.md").read_text()))
    return "\n\n".join(pages)


def build():
    proc = subprocess.run(
        [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "html5",
            "--citeproc",
            "--bibliography=references.bib",
            "--bibliography=methods.bib",
            "--fail-if-warnings",
            "--wrap=none",
            "-M",
            "link-citations=true",
        ],
        input=manuscript(),
        capture_output=True,
        cwd=ROOT,
        text=True,
    )
    if proc.returncode:
        raise ValueError(proc.stderr)
    if proc.stdout.count('class="csl-entry"') != 26:
        raise ValueError("Reconcile the bibliography with the source records")
    style = (ROOT / "print.css").read_text()
    html = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>{TITLE}</title><style>{style}</style></head><body>"
        + re.sub(r"<colgroup>.*?</colgroup>", "", proc.stdout, flags=re.S)
        + "</body></html>"
    )
    HTML(string=html).write_pdf(ROOT / "Manuscript.pdf")


if __name__ == "__main__":
    build()
