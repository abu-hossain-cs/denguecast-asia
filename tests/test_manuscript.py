"""The review draft stays separate from any evaluation outputs."""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
SECTION = PAPER / "sections"


def test_placeholder_sections_and_disclosure():
    for prefix, name in (
        ("00", "Abstract"),
        ("05", "Results"),
        ("06", "Discussion"),
        ("07", "Conclusion"),
    ):
        source = (SECTION / f"{prefix}_{name.lower()}.md").read_text(encoding="utf8")
        assert source.strip() == (
            f"# {name}\n\n**Placeholder.** Intentionally blank pending authorised "
            "evaluation and author review."
        )
    methods = (SECTION / "04_methods.md").read_text(encoding="utf8")
    assert "2026 outcomes already existed at registration" in methods
    assert "neither assembled nor scored" in methods
    assert "31 July 2024" in (SECTION / "limitations.md").read_text(encoding="utf8")
    assert (PAPER / "Manuscript.pdf").read_bytes().startswith(b"%PDF-")


def test_citation_inventory_and_checklist():
    bib = "\n".join(
        (PAPER / filename).read_text(encoding="utf8")
        for filename in ("references.bib", "methods.bib")
    )
    keys = re.findall(r"^@\w+\{([^,]+),", bib, re.M)
    draft = "\n".join(
        f.read_text(encoding="utf8")
        for f in SECTION.glob("*.md")
        if not f.name.startswith("03_")
    )
    assert len(set(keys)) == len(keys) == 26
    assert set(keys) == set(re.findall(r"@([\w-]+)", draft))
    checklist = (PAPER / "EPIFORGE.md").read_text(encoding="utf8")
    assert re.findall(r"^\| (\d+) \|", checklist, re.M) == [str(i) for i in range(1, 20)]
    assert "10.1371/journal.pmed.1003793" in checklist


def test_inventory_tracks_the_reviewed_export():
    record = json.loads((ROOT / "docs/evidence/part_a.json").read_text(encoding="utf8"))
    assert record["dataset"] == "SYNTHETIC_ONLY" and record["weekly_job"] is False
    assert record["years"] == [2023, 2024, 2025]
    assert record["reconstructed"] == {
        "baselines": 72,
        "family_selections": 40,
        "matched_ablations": 48,
        "ensembles": 24,
    }
    assert record["candidate_matrices"] == 8 * 3 * 44
    assert record["stress_task_year_checks"] == 8 * 2 * 6
    assert record["adjustment_date_checks_using_2025_vectors"] == 512
    payload = (ROOT / "site/demo/latest.json").read_bytes()
    assert hashlib.sha256(payload).hexdigest() == record["preview_sha256"]
