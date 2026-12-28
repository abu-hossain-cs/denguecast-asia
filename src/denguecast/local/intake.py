"""Offline aggregate preflight. No counts or input names are returned, even on failure."""

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from datetime import date
from pathlib import Path
from xml.parsers import expat
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
LIMIT = 16 * 1024 * 1024
FIELDS = {"area_id", "period_end", "cases", "period_start", "release_date"}
REQUIRED = {"area_id", "period_end", "cases"}
NAMES = (
    r"(?:agency|aggregate|official|agency_data|moh|dghs|my|bd|data|sheet1|synthetic)"
    r"(?:[_ -](?:weekly|monthly|aggregate|data|my|bd|20(?:[01]\d|2[0-5])))*"
)
AREAS = {f"MY-{i:02}" for i in range(1, 17)} | {f"BD-{c}" for c in "ABCDEFGH"}


class Unsafe(ValueError):
    """No exception from parsing is printed."""


def require(ok):
    if not ok:
        raise Unsafe()


def header(items):
    cols = [v.strip().lower() for v in items]
    require(len(set(cols)) == len(cols) and REQUIRED <= set(cols) <= FIELDS)
    return cols


def review(row, metadata, fixture):
    if metadata:
        dates = {}
        for key, s in row.items():
            require(re.fullmatch(r"20[0-9]{2}-[01][0-9]-[0-3][0-9]", s))
            dates[key] = date.fromisoformat(s)
            require(dates[key] < date(2026, 1, 1))
        end = dates["period_end"]
        require(dates.get("period_start", end) <= end <= dates.get("release_date", end))
    else:
        # No conversion, output, statistics or logging of the measure.
        area = row["area_id"]
        require(area in AREAS or (fixture and re.fullmatch("SYN-(MY|BD)-[0-9]", area)))
        require(re.fullmatch(r"(?:0|[1-9][0-9]{0,5}|NA)", row["cases"]))


def csv_pass(path, meta, fixture):
    with path.open("rb") as stream:
        line = stream.readline(257)
        require(len(line) <= 256 and line.endswith(b"\n"))
        cols = header(line.decode("utf-8-sig").rstrip("\r\n").split(","))
        positions = {
            i: k for i, k in enumerate(cols) if (k not in ("area_id", "cases")) == meta
        }
        n = 0
        while raw := stream.readline(1025):
            require(len(raw) <= 1024 and b'"' not in raw and b"\x00" not in raw)
            # Locate delimiters without decoding the protected fields.
            raw = raw.rstrip(b"\r\n")
            offsets = [-1, *[m.start() for m in re.finditer(b",", raw)], len(raw)]
            require(len(offsets) == len(cols) + 1)
            review(
                {
                    k: raw[offsets[i] + 1 : offsets[i + 1]].decode("ascii")
                    for i, k in positions.items()
                },
                meta,
                fixture,
            )
            n += 1
        require(n > 0)


def xml(z, part, start, finish=lambda tag: None, chars=lambda s: None):
    p = expat.ParserCreate(namespace_separator="|")
    p.StartDoctypeDeclHandler = lambda *_: require(False)
    p.ExternalEntityRefHandler = lambda *_: 0
    p.StartElementHandler = lambda name, attrs: start(name.split("|")[-1], attrs)
    p.EndElementHandler = lambda name: finish(name.split("|")[-1])
    p.CharacterDataHandler = chars
    with z.open(part) as f:
        p.ParseFile(f)


def sheet(z, meta, fixture):
    # Collect only shared string positions for selected cells in this pass.
    def scan(resolve=None, collect=False):
        refs = set()
        cols = []
        ix = 0
        current = {}
        key = None
        kind = ""
        value = None
        capture = False

        def start(tag, a):
            nonlocal ix, key, kind, value, capture
            require(
                tag not in ("f", "mergeCell", "hyperlink", "drawing", "oleObject", "extLst")
            )
            if tag == "row":
                ix += 1
                require(a.get("r") == str(ix) and a.get("hidden", "0") == "0")
            if tag == "col":
                require(a.get("hidden", "0") == "0")
            if tag == "c":
                ref = a["r"]
                require(re.fullmatch("[A-E]" + str(ix), ref))
                key = ord(ref[0]) - 65
                require(key == len(current))
                kind = a.get("t", "n")
                require(kind in ("n", "d", "s", "inlineStr", "str"))
                chosen = ix == 1 or (cols[key] not in ("area_id", "cases")) == meta
                value = [] if chosen else None
            if tag in ("t", "v"):
                capture = True

        def chars(s):
            if capture and value is not None:
                require(len(value) < 128 and len(s) < 128)
                value.append(s)

        def finish(tag):
            nonlocal value, capture, cols
            if tag in ("t", "v"):
                capture = False
            if tag == "c":
                text = None
                if value is not None:
                    text = "".join(value)
                    if kind == "s":
                        require(text.isdigit())
                        ident = int(text)
                        if resolve is None or (collect and ix > 1):
                            refs.add(ident)
                        else:
                            text = resolve[ident]
                current[key] = text
                value = None
            if tag == "row":
                if ix == 1:
                    if resolve is None and refs:
                        raise NeedHeader(refs)
                    cols = header(current.values())
                else:
                    require(len(cols) == len(current))
                    if resolve is not None and not collect:
                        review(
                            {cols[i]: v for i, v in current.items() if v is not None},
                            meta,
                            fixture,
                        )
                current.clear()

        xml(z, "xl/worksheets/sheet1.xml", start, finish, chars)
        require(ix >= 2)
        return refs

    class NeedHeader(Exception):
        pass

    def resolve_refs(indices):
        if not indices:
            return {}
        result = {}
        i = -1
        inside = False

        def start(tag, a):
            nonlocal i, inside
            if tag == "si":
                i += 1
            if tag == "t":
                inside = True

        def finish(tag):
            nonlocal inside
            if tag == "t":
                inside = False

        def chars(s):
            if inside and i in indices:
                result[i] = result.get(i, "") + s
                require(len(result[i]) < 128)

        xml(z, "xl/sharedStrings.xml", start, finish, chars)
        return result

    # Resolve header first. Only its referenced strings are retained.
    try:
        refs = scan()
    except NeedHeader as exc:
        header_refs = resolve_refs(exc.args[0])

        refs = scan(header_refs, collect=True)
        scan({**header_refs, **resolve_refs(refs)})
    else:
        scan(resolve_refs(refs))


def xlsx_pass(path, meta, fixture):
    with ZipFile(path) as z:
        names = z.namelist()
        require(len(names) <= 32 and len(names) == len(set(names)))
        require(sum(i.file_size for i in z.infolist()) < 4 * LIMIT)
        allowed = (
            r"(?:\[Content_Types\].xml|_rels/.rels|docProps/(?:app|core).xml|"
            r"xl/(?:worksheets/sheet1.xml|workbook.xml|styles.xml|theme/theme1.xml|"
            r"sharedStrings.xml|_rels/workbook.xml.rels))"
        )
        require(all(re.fullmatch(allowed.replace(".", "\\."), n) for n in names))
        count = []

        def workbook(tag, a):
            if tag == "sheet":
                count.append(1)
                require(
                    a.get("state", "visible") == "visible"
                    and re.fullmatch(NAMES, a["name"], re.I)
                )
            require(tag not in ("externalReference", "definedName"))

        xml(z, "xl/workbook.xml", workbook)
        require(len(count) == 1)
        sheet(z, meta, fixture)


def screen(path, *, fixture=False):
    require(re.fullmatch(NAMES, path.stem, re.I))
    reader = {".csv": csv_pass, ".xlsx": xlsx_pass}[path.suffix.lower()]
    reader(path, True, fixture)
    reader(path, False, fixture)


def private(path):
    require(not str(path).startswith(("//", "\\\\")))
    p = Path(path).resolve()
    require(not p.is_relative_to(ROOT))
    require(not any((q / ".git").exists() for q in [p, *p.parents]))
    require(
        not any(
            x.casefold().startswith(
                (
                    "onedrive",
                    "dropbox",
                    "icloud",
                    "google drive",
                    "googledrive",
                    "mobile documents",
                    "cloudstorage",
                )
            )
            for x in p.parts
        )
    )
    return p


def intake(source, store):
    """Quarantine by default. Copy once into a private work area. Original stays sealed."""
    store = private(store)
    store.mkdir(exist_ok=True, mode=0o700, parents=True)
    require(store.stat().st_mode & 0o077 == 0)
    folder = Path(tempfile.mkdtemp(dir=store, prefix="sealed-"))
    result = {"status": "QUARANTINED", "authorises_fitting": False}
    try:
        require(not source.is_symlink())
        source = private(source)
        require(stat.S_ISREG(source.stat().st_mode) and 0 < source.stat().st_size <= LIMIT)
        suffix = source.suffix.lower()
        dest = folder / ("aggregate" + (suffix if suffix in (".csv", ".xlsx") else ".sealed"))
        h = hashlib.sha256()
        with source.open("rb") as src, dest.open("xb") as out:
            os.chmod(dest, 0o600)
            while buf := src.read(65536):
                h.update(buf)
                out.write(buf)
                require(out.tell() <= LIMIT)
        require(re.fullmatch(NAMES, source.stem, re.I))
        screen(dest)
        result.update(status="METADATA_SCREENED_ONLY", sha256=h.hexdigest())
    except Exception:
        pass
    (folder / "receipt.json").write_text(json.dumps(result))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--vault", type=Path, required=True)
    args = parser.parse_args()
    try:
        reply = intake(args.file, args.vault)
        print(reply["status"])
        raise SystemExit(0 if reply["status"] == "METADATA_SCREENED_ONLY" else 2)
    except Exception:
        print("QUARANTINED OR REFUSED")
        raise SystemExit(2) from None
