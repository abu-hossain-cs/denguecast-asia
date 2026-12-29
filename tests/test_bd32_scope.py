"""Scope lock for the author's limited v3.2 amendment."""

import csv
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NOW = ROOT / "bd32"
OLD = (ROOT / "bd31/PROTOCOL-v3.1.md").read_text(encoding="utf-8")
NEW = (NOW / "PROTOCOL-v3.2.md").read_text(encoding="utf-8")


def test_only_listed_paragraphs_can_change():
    allowed = (
        "**Draft protocol-v3.1",
        "**Amendment disclosure.",
        "* **RQ2.",
        "* **RQ3.",
        "Use only the public",
        "| 3 Jan–31 Oct 2025",
        "| 2 Jan–30 Oct 2026",
        "**Feasibility gate.",
        "**Later test.",
        "**Synthetic diagnostic only.",
        "**Fairness.",
        "4. Predict ensemble decision error",
        "Use 0.05 for the single primary",
        "Archive the frozen analysis revision",
    )
    changed = [s for s in OLD.splitlines() if s and s not in NEW.splitlines()]
    assert len(changed) == len(allowed)
    assert all(s.startswith(allowed) for s in changed)
    for h in [4, 5]:

        def section(text, n):
            return text.split(f"### {n}.")[1].split("### ")[0]

        assert section(OLD, h) == section(NEW, h)


@pytest.mark.parametrize(
    "document",
    ["OSF.md", "Manuscript.md", "Results_shells.md", "PROTOCOL-v3.2.md", "README.md"],
)
def test_current_language(document):
    text = (NOW / document).read_text(encoding="utf-8")
    text = "\n".join(x for x in text.splitlines() if not x.startswith("**Synthetic diagnostic"))
    assert not re.search(r"\bgrad(?:e|es|ing)\b|\bA/B\b|গ্রেড", text, flags=re.I)


@pytest.mark.parametrize("document", ["OSF.md", "Manuscript.md", "PROTOCOL-v3.2.md"])
def test_common_specification_and_separation(document):
    text = (NOW / document).read_text(encoding="utf-8")
    for key in ("min(p, 1−p)", "M0", "MH", "MI", "C = 1", "2025", "volume", "instability"):
        assert key in text
    if document != "Manuscript.md":
        assert "UNLOCK 2026" in text
    else:
        for title in ["Abstract", "Results", "Discussion", "Conclusion"]:
            assert f"## {title}\n\n## " in text


def test_notebook_review_limits_and_evidence():
    with (NOW / "evidence/haque_index.csv").open() as f:
        audit = list(csv.DictReader(f))
    assert len({r["sha256"] for r in audit}) == 10
    assert sum(int(r["code_cells"]) for r in audit) == 128
    assert all(r["review_locators_1_based"] for r in audit)
    assert "full article remains unread" in (NOW / "NOVELTY.md").read_text().lower()


def test_full_simulation_file():
    with (NOW / "evidence/simulation.csv").open() as f:
        audit = list(csv.DictReader(f))
    assert len(audit) == 4 and all(r["source"] == "SYNTHETIC" for r in audit)
    assert all(int(r["replicates"]) == 500 for r in audit)
    assert float(audit[0]["mc_low"]) > -0.0005 and float(audit[0]["mc_high"]) < 0.0005
    assert float(audit[1]["mc_high"]) < 0 and float(audit[2]["mc_high"]) < 0


def test_three_slots_unchanged():
    before = next(line for line in OLD.splitlines() if line.startswith("Use 0.05"))
    assert (
        before.replace("partially pooled versus peer-only", "RQ2 augmented-minus-benchmark")
        in NEW
    )
