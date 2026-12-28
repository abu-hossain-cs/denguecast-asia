# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["weasyprint==66.0"]
# ///
"""Typeset the two-page metadata-only options note."""

import re
import subprocess
from pathlib import Path

from weasyprint import HTML

root = Path(__file__).resolve().parent
source = (root / "MALAYSIA_OPTIONS.md").read_text()
css = (
    (root / "protocol.css")
    .read_text()
    .replace("STUDY PROTOCOL     /     V2.1", "OPTIONS     /     MALAYSIA")
    .replace(
        "AUTHORISED AMENDMENT     /     28 DEC 2026", "METADATA ONLY     /     29 DEC 2026"
    )
)
css += """
h1{font-size:21pt;border-top:3pt solid #13756c;padding-top:12pt;margin-bottom:14pt}
h2{font-size:14pt;margin-top:13pt;color:#12665d}
hr{break-after:page;height:0;border:none}
body{font-size:11.6pt;line-height:1.33}
table{font-size:10.1pt;line-height:1.29}
td{padding:8pt} th:first-child{width:21%}
h1+p{padding:9pt;background:#e5f2ef;font-family:"Liberation Sans";font-size:10pt}
"""
body = subprocess.check_output(
    ["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=source, text=True
)
body = re.sub(r"<colgroup>.*?</colgroup>", "", body, flags=re.S)
doc = HTML(
    string=f"<title>Malaysia | Options for 31 January 2027</title><style>{css}</style>" + body
).render()
if len(doc.pages) != 2:
    raise ValueError("Check text overflow")
doc.write_pdf(root / "MALAYSIA_OPTIONS.pdf")
