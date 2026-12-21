"""Import DOI metadata into a new copy. Never set the researcher's reading status."""

import argparse
import json
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from .matrix import FILENAME, append_records
from .metadata import bibliography, parse_list, resolve, verified


def export(source, output, lookups):
    if output.exists():
        raise ValueError("Output already exists. Choose a new directory.")
    previous = json.loads((source / "metadata.json").read_text(encoding="utf-8"))
    if not all(verified(item) for item in previous):
        raise ValueError("Check the original Crossref metadata. No files replaced.")
    catalog = {row["doi"]: row for row in previous}
    for row in lookups:
        if verified(row):
            catalog.setdefault(row["doi"], row)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        bundle = Path(tmp) / "review"
        bundle.mkdir()
        added = append_records(source / FILENAME, bundle / FILENAME, lookups)
        if added != len(catalog) - len(previous):
            raise ValueError("Metadata and workbook disagree. Check the source pair.")
        for name, rows in (("metadata", list(catalog.values())), ("lookups", lookups)):
            (bundle / f"{name}.json").write_text(
                json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
        (bundle / "references.bib").write_text(bibliography(catalog.values()), encoding="utf-8")
        bundle.rename(output)
    return added


def main():
    parser = argparse.ArgumentParser(
        description="Add one DOI per line to a copy of the P06 matrix."
    )
    parser.add_argument("dois", type=Path, help="UTF-8 file with DOIs or doi.org links")
    parser.add_argument("--source", type=Path, default=Path("paper/literature"))
    parser.add_argument("--out", required=True, type=Path, help="New directory to create")
    args = parser.parse_args()
    try:
        if args.out.exists():
            raise ValueError("Output already exists. Choose a new directory.")
        ids = parse_list(args.dois.read_text(encoding="utf-8-sig"))
        results = []
        for doi in ids:
            row = resolve(doi)
            results.append(row)
            print(doi, *(row[k]["status"] for k in ("crossref", "openalex", "unpaywall")))
            time.sleep(0.25)
        added = export(args.source, args.out, results)
    except (OSError, ValueError, BadZipFile, KeyError) as exc:
        parser.error(str(exc))
    failures = sum(not verified(item) for item in results)
    print(f"Added {added}. Unverified Crossref records skipped {failures}. See lookups.json.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
