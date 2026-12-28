# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["weasyprint==66.0"]
# ///
"""Build the 11-section registration copy with Pandoc 3 and embedded fonts."""

import re
import subprocess
from pathlib import Path
from urllib.parse import urljoin

from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/abu-hossain-cs/denguecast-asia/blob/protocol-v2.1/docs/"


def build():
    source = (ROOT / "PROTOCOL.md").read_text(encoding="utf8")
    sections = re.split(r"(?m)(?=^## )", source)
    if len(sections) != 12:
        raise ValueError("Reconcile the registration sections")
    blocks = []
    for i, chapter in enumerate(sections[1:], 1):
        if i == 1:
            chapter = sections[0] + chapter
        blocks.append(f"::: {{.chapter .page{i}}}\n\n{chapter.strip()}\n\n:::")
    body = subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "html5", "--fail-if-warnings", "--wrap=none"],
        check=True,
        input="\n\n".join(blocks),
        text=True,
        capture_output=True,
    ).stdout
    body = re.sub(r"<colgroup>.*?</colgroup>", "", body, flags=re.S)
    body = re.sub(r'href="([^"]+)"', lambda m: 'href="' + urljoin(BASE, m[1]) + '"', body)
    css = (ROOT / "protocol.css").read_text(encoding="utf8")
    html = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        "<title>DengueCast Asia | Study protocol v2.1</title>"
        f"<style>{css}</style></head><body>{body}</body></html>"
    )
    document = HTML(string=html).render()
    if len(document.pages) != 11:
        raise ValueError(f"Review pagination. Expected 11 pages, got {len(document.pages)}")
    document.write_pdf(ROOT / "PROTOCOL.pdf")


if __name__ == "__main__":
    build()
