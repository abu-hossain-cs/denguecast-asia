"""Append to empty review slots without rebuilding the workbook or touching reader notes."""

from pathlib import Path
from xml.dom.minidom import parseString
from zipfile import ZIP_DEFLATED, ZipFile

from .metadata import QUARTILE, normalize, public_link, verified

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
SLOTS = range(8, 108)
FILENAME = "literature_matrix.xlsx"


def nodes(root, tag):
    return root.getElementsByTagNameNS(NS, tag)


def strings(node):
    return "".join(n.data for n in node.childNodes if n.nodeType == n.TEXT_NODE)


def element(doc, name):
    prefix = doc.documentElement.prefix
    return doc.createElementNS(NS, f"{prefix}:{name}" if prefix else name)


class Sheet:
    """Only the preformatted cells in the supplied P06 template can be populated."""

    def __init__(self, parts, path, shared):
        self.path = path
        self.relpath = str(Path(path).parent.as_posix()) + "/_rels/" + Path(path).name + ".rels"
        self.xml = parseString(parts[path])
        self.shared = shared
        self.cells = {c.getAttribute("r"): c for c in nodes(self.xml, "c")}
        self.rels = parseString(
            parts.get(self.relpath, f'<Relationships xmlns="{PKG}"/>'.encode())
        )

    def value(self, addr):
        cell = self.cells.get(addr)
        if cell is None:
            return ""
        if cell.getAttribute("t") == "inlineStr":
            return "".join(map(strings, nodes(cell, "t")))
        value = "".join(map(strings, nodes(cell, "v")))
        if cell.getAttribute("t") == "s" and value:
            return self.shared[int(value)]
        return value

    def put(self, addr, value):
        cell = self.cells.get(addr)
        if cell is None or self.value(addr) or nodes(cell, "f"):
            raise ValueError(f"Expected an empty template cell at {addr}. Source unchanged.")
        for child in list(cell.childNodes):
            cell.removeChild(child)
        cell.setAttribute("t", "n" if isinstance(value, int) else "inlineStr")
        if isinstance(value, int):
            target = cell.appendChild(element(self.xml, "v"))
        else:
            group = cell.appendChild(element(self.xml, "is"))
            target = group.appendChild(element(self.xml, "t"))
        target.appendChild(self.xml.createTextNode(str(value)))
        cell.parentNode.setAttribute("ht", "90")
        cell.parentNode.setAttribute("customHeight", "1")

    def link(self, addr, url):
        if not public_link(url):
            raise ValueError("Unsafe or temporary URL")
        root = self.xml.documentElement
        groups = nodes(root, "hyperlinks")
        if groups:
            group = groups[0]
        else:
            after = {
                "printOptions",
                "pageMargins",
                "pageSetup",
                "headerFooter",
                "drawing",
                "rowBreaks",
                "colBreaks",
                "extLst",
                "tableParts",
            }
            anchor = next((c for c in root.childNodes if c.localName in after), None)
            group = root.insertBefore(element(self.xml, "hyperlinks"), anchor)
        uid = f"P06Link{addr}"
        if any(node.getAttribute("ref") == addr for node in nodes(root, "hyperlink")):
            raise ValueError(f"Existing link at {addr}")
        item = group.appendChild(element(self.xml, "hyperlink"))
        item.setAttribute("ref", addr)
        item.setAttribute("xmlns:r", REL)
        item.setAttributeNS(REL, "r:id", uid)
        rel = self.rels.documentElement.appendChild(self.rels.createElement("Relationship"))
        rel.setAttribute("Id", uid)
        rel.setAttribute("Target", url)
        rel.setAttribute("Type", REL + "/hyperlink")
        rel.setAttribute("TargetMode", "External")

    def save(self, parts):
        parts[self.path] = self.xml.toxml(encoding="UTF-8")
        if self.rels.documentElement.childNodes:
            parts[self.relpath] = self.rels.toxml(encoding="UTF-8")


def open_sheets(parts):
    book = parseString(parts["xl/workbook.xml"])
    rels = parseString(parts["xl/_rels/workbook.xml.rels"])
    targets = {
        r.getAttribute("Id"): r.getAttribute("Target")
        for r in rels.getElementsByTagNameNS(PKG, "Relationship")
    }
    shared = []
    if "xl/sharedStrings.xml" in parts:
        table = parseString(parts["xl/sharedStrings.xml"])
        shared = ["".join(map(strings, nodes(si, "t"))) for si in nodes(table, "si")]
    result = {}
    for sheet in nodes(book, "sheet"):
        name = sheet.getAttribute("name")
        path = targets[sheet.getAttributeNS(REL, "id")]
        result[name] = Sheet(
            parts, path.lstrip("/") if path.startswith("/") else "xl/" + path, shared
        )
    return result


def free_slot(sheet, columns):
    for i in SLOTS:
        if all(not sheet.value(f"{col}{i}") for col in columns):
            return i
    raise ValueError("No free review slot in the 100-record template. Source unchanged.")


def fill(sheet, row, values):
    for col, val in values.items():
        sheet.put(f"{col}{row}", val)


def append_records(source, output, records):
    with ZipFile(source) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    tabs = open_sheets(parts)
    matrix, log, pdf = (tabs[s] for s in ("Literature_Matrix", "Screening_Log", "PDF_Tracker"))
    known = {normalize(v) for r in SLOTS if (v := matrix.value(f"L{r}"))}
    serial = max((int(matrix.value(f"B{i}") or 0) for i in SLOTS), default=0)
    added = 0
    for row in records:
        if not verified(row) or row["doi"] in known:
            continue
        meta = row["crossref"]
        key = meta["key"]
        if any(log.value(f"C{i}") == key for i in SLOTS):
            raise ValueError("Conflicting BibTeX key. Check the source copy.")
        serial += 1
        r = free_slot(matrix, "BCDEFGHIJKLM")
        fill(
            matrix,
            r,
            {
                "B": serial,
                "C": meta["title"],
                "D": meta["year"],
                "E": meta["publisher"] or "UNVERIFIED",
                "F": meta["journal"] + "\n" + QUARTILE,
                "L": row["doi"],
                "M": "UNVERIFIED",
            },
        )
        matrix.link(f"L{r}", "https://doi.org/" + row["doi"])
        s = free_slot(log, "BCDEFGHI")
        kind = (
            "Correction"
            if meta["title"].lower().startswith(("correction:", "erratum:"))
            else "Paper"
        )
        fill(
            log,
            s,
            {
                "B": serial,
                "C": key,
                "D": kind,
                "E": "Not screened",
                "F": "Unread",
                "I": "DOI import",
            },
        )
        p = free_slot(pdf, "BCDEFGHI")
        candidate = row["unpaywall"].get("candidate") or row["openalex"].get("candidate")
        fill(
            pdf,
            p,
            {
                "B": serial,
                "C": key,
                "D": "Candidate only" if candidate else "UNVERIFIED",
                "H": row["openalex"].get("license") or "UNVERIFIED",
            },
        )
        if candidate:
            pdf.put(f"E{p}", "Check link")
            pdf.link(f"E{p}", candidate)
        known.add(row["doi"])
        added += 1
    if added:
        for tab in (matrix, log, pdf):
            tab.save(parts)
        book = parseString(parts["xl/workbook.xml"])
        for settings in nodes(book, "calcPr"):
            settings.setAttribute("fullCalcOnLoad", "1")
        parts["xl/workbook.xml"] = book.toxml(encoding="UTF-8")
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as z:
        for name, blob in parts.items():
            z.writestr(name, blob)
    return added
