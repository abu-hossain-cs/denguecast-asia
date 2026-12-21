"""Offline checks against the public P06 bibliography. No articles or keys required."""

import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

import pytest

from denguecast.literature.__main__ import export
from denguecast.literature.matrix import FILENAME, PKG, REL, nodes, open_sheets
from denguecast.literature.metadata import (
    QUARTILE,
    bibliography,
    normalize,
    parse_list,
    public_link,
    resolve,
    verified,
)

BASE = Path(__file__).resolve().parents[1] / "paper" / "literature"
RECORDS = json.loads((BASE / "metadata.json").read_text(encoding="utf-8"))
FIRST = RECORDS[0]
DOI = FIRST["doi"]
MATRIX = BASE / FILENAME


def load(path):
    with ZipFile(path) as z:
        assert z.testzip() is None
        return {name: z.read(name) for name in z.namelist()}


def fake_crossref():
    d = FIRST["crossref"]
    return {
        "status": "ok",
        "message-type": "work",
        "message": {
            "DOI": DOI,
            "title": [d["title"]],
            "type": "journal-article",
            "container-title": [d["journal"]],
            "author": [{"family": "Lu", "given": "Xinyi"}],
            "published": {"date-parts": [[d["year"]]]},
        },
    }


def test_normalization_deduplication():
    text = f"# queue\n{DOI}\nhttps://doi.org/{DOI.upper()}\n doi: {DOI}\n"
    assert parse_list(text) == [DOI]
    for bad in ("", "paper title", "https://example.org/" + DOI, DOI + "?email=private"):
        with pytest.raises(ValueError):
            parse_list(bad)


def test_three_providers_and_no_secret_in_record(monkeypatch):
    monkeypatch.setenv("LITERATURE_EMAIL", "reader@example.org")
    monkeypatch.setenv("OPENALEX_API_KEY", "test-only")

    def get(url):
        u = urlsplit(url)
        qs = parse_qs(u.query)
        assert u.path.endswith(DOI)
        if u.netloc == "api.crossref.org":
            assert qs == {"mailto": ["reader@example.org"]}
            return fake_crossref()
        if u.netloc == "api.openalex.org":
            assert qs == {"api_key": ["test-only"]}
            return {
                "id": FIRST["openalex"]["id"],
                "doi": "https://doi.org/" + DOI,
                "publication_year": 2025,
                "title": FIRST["crossref"]["title"],
            }
        assert u.netloc == "api.unpaywall.org" and qs == {"email": ["reader@example.org"]}
        return {
            "doi": DOI,
            "is_oa": True,
            "best_oa_location": {"url_for_pdf": FIRST["pdf"]["url"]},
        }

    row = resolve(DOI, get)
    assert verified(row) and row["openalex"]["status"] == "DOI matched"
    assert row["unpaywall"]["candidate"] == FIRST["pdf"]["url"]
    assert "reader@" not in json.dumps(row) and "test-only" not in json.dumps(row)


def test_missing_email_and_mismatched_crossref(monkeypatch):
    monkeypatch.delenv("LITERATURE_EMAIL", raising=False)

    def get(url):
        assert "unpaywall" not in url
        if "crossref" in url:
            data = fake_crossref()
            data["message"]["DOI"] = RECORDS[1]["doi"]
            return data
        return {"doi": RECORDS[1]["doi"]}

    row = resolve(DOI, get)
    assert row["unpaywall"]["status"].startswith("NOT RUN")
    assert row["openalex"]["status"].startswith("UNVERIFIED")
    assert not verified(row)
    assert not bibliography([row])


def test_missing_crossref_fields_are_not_filled_from_secondary(monkeypatch):
    monkeypatch.delenv("LITERATURE_EMAIL", raising=False)

    def get(url):
        if "crossref" in url:
            data = fake_crossref()
            data["message"]["title"] = []
            return data
        return dict(FIRST["openalex"], doi=DOI, publication_year=2025)

    row = resolve(DOI, get)
    assert row["openalex"]["title"] and not verified(row)
    assert bibliography([row]) == ""


def test_candidate_links():
    assert public_link(None) is None
    assert public_link("file:///local") is None
    assert public_link("https://example.org/p.pdf?api_key=secret") is None
    assert public_link(FIRST["pdf"]["url"]) == FIRST["pdf"]["url"]


def test_crossref_only_bibliography_reproduces():
    assert all(verified(row) for row in RECORDS)
    assert [r["doi"] for r in RECORDS] == parse_list((BASE / "project_dois.txt").read_text())
    assert len({r["crossref"]["key"] for r in RECORDS}) == len(RECORDS)
    assert bibliography(RECORDS) == (BASE.parent / "references.bib").read_text(encoding="utf-8")
    assert bibliography([FIRST, FIRST]) == bibliography([FIRST])
    assert "year = {2025}" in bibliography([RECORDS[1]])
    assert RECORDS[1]["openalex"]["year"] == 2024


def links(sheet):
    by_id = {
        r.getAttribute("Id"): r.getAttribute("Target")
        for r in sheet.rels.getElementsByTagNameNS(PKG, "Relationship")
    }
    return {
        h.getAttribute("ref"): by_id[h.getAttributeNS(REL, "id")]
        for h in nodes(sheet.xml, "hyperlink")
    }


def test_matrix_and_verified_pdf_links():
    tabs = open_sheets(load(MATRIX))
    assert list(tabs) == [
        "Literature_Matrix",
        "Search_Log",
        "Screening_Log",
        "Closest_Competitors",
        "Research_Gap_Matrix",
        "XAI_Literature",
        "PDF_Tracker",
    ]
    m, s, p = (tabs[n] for n in ("Literature_Matrix", "Screening_Log", "PDF_Tracker"))
    assert [m.value(col + "7") for col in "BCDEFGHIJKLM"] == [
        "Serial No.",
        "Title",
        "Year",
        "Publisher",
        "Journal/Conference and Quartile",
        "Problem Statement",
        "Methodology/Tools",
        "Results",
        "Research Gap",
        "Remarks/Relevance",
        "Official DOI link",
        "Verified free full-text link",
    ]
    ml, pl = links(m), links(p)
    for r, row in enumerate(RECORDS, 8):
        c = row["crossref"]
        assert m.value(f"C{r}") == c["title"] and m.value(f"D{r}") == str(c["year"])
        assert s.value(f"C{r}") == p.value(f"C{r}") == c["key"]
        assert m.value(f"F{r}") == c["journal"] + "\n" + QUARTILE
        assert normalize(m.value(f"L{r}")) == row["doi"]
        assert ml[f"L{r}"] == "https://doi.org/" + row["doi"]
        assert ml[f"M{r}"] == pl[f"E{r}"] == row["pdf"]["url"]
        assert p.value(f"G{r}") == row["pdf"]["sha256"]
        assert re.fullmatch("[0-9a-f]{64}", row["pdf"]["sha256"])
    assert s.value("D20") == "Correction"


def test_drafts_only_cite_papers_read_in_full():
    log = open_sheets(load(MATRIX))["Screening_Log"]
    allowed = {
        log.value(f"C{r}") for r in range(8, 108) if log.value(f"F{r}") == "Read in full"
    }
    for name in ("01_introduction.md", "02_related_work.md"):
        draft = (BASE.parent / "sections" / name).read_text(encoding="utf-8")
        assert set(re.findall(r"@([A-Za-z0-9_-]+)", draft)) <= allowed
        if not allowed:
            assert "[NEEDS SOURCE]" in draft


def test_append_to_edited_copy_without_inventing_access(tmp_path):
    # Simulate a smaller catalogue by removing the correction from a disposable copy.
    src = tmp_path / "source"
    src.mkdir()
    parts = load(MATRIX)
    tabs = open_sheets(parts)
    for name, cols in [
        ("Literature_Matrix", "BCDEFGHIJKLM"),
        ("Screening_Log", "BCDEFGHI"),
        ("PDF_Tracker", "BCDEFGHI"),
    ]:
        tab = tabs[name]
        for col in cols:
            cell = tab.cells[f"{col}20"]
            for child in list(cell.childNodes):
                cell.removeChild(child)
        for link in list(nodes(tab.xml, "hyperlink")):
            if link.getAttribute("ref").endswith("20"):
                uid = link.getAttributeNS(REL, "id")
                for rel in list(tab.rels.getElementsByTagNameNS(PKG, "Relationship")):
                    if rel.getAttribute("Id") == uid:
                        rel.parentNode.removeChild(rel)
                link.parentNode.removeChild(link)
        if name == "Screening_Log":
            tab.put("H8", "Preserve this note")
        tab.save(parts)
    with ZipFile(src / FILENAME, "w") as z:
        for name, data in parts.items():
            z.writestr(name, data)
    (src / "metadata.json").write_text(json.dumps(RECORDS[:-1]))
    out = tmp_path / "batch"
    row = {k: v for k, v in RECORDS[-1].items() if k != "pdf"}
    assert export(src, out, [row, FIRST, row]) == 1
    after = open_sheets(load(out / FILENAME))
    assert after["Screening_Log"].value("H8") == "Preserve this note"
    assert after["Screening_Log"].value("F20") == "Unread"
    assert after["Screening_Log"].value("D20") == "Correction"
    assert after["PDF_Tracker"].value("D20") == "Candidate only"
    assert after["Literature_Matrix"].value("M20") == "UNVERIFIED"
    assert links(after["Literature_Matrix"])["L20"] == "https://doi.org/" + row["doi"]
    assert "M20" not in links(after["Literature_Matrix"])
    assert (out / "references.bib").read_bytes() == (
        BASE.parent / "references.bib"
    ).read_bytes()
    with pytest.raises(ValueError, match="already exists"):
        export(src, out, [FIRST])
