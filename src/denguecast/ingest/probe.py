"""Stage 1 CLI. A fresh run never overwrites a previous raw file or the reviewed evidence."""

import argparse
import csv
import json
import re
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import yaml

from .access import cds_sample, check_resource, fetch, tiny_request

RAW = Path("data/raw/probes")


def registry() -> tuple[dict, dict]:
    def read(name):
        return yaml.safe_load(Path(f"config/{name}.yaml").read_text(encoding="utf-8"))

    resources = read("probes")
    links = defaultdict(list)
    for country in ("malaysia", "bangladesh"):
        config = read(country)
        for source in config["sources"]:
            for name in source["probes"]:
                links[name].append((source["id"], config["country_code"]))
    if set(links) != set(resources) or any(not re.fullmatch("[a-z0-9_]+", k) for k in links):
        raise ValueError("Configured probes and resource registry do not agree")
    return resources, dict(links)


def run(directory: Path, *, with_cds: bool = False, only_cds: bool = False):
    resources, links = registry()
    selected = {} if only_cds else resources
    for name, spec in selected.items():
        check_resource(name, spec)
    directory.mkdir(parents=True, exist_ok=False)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda key: fetch(key, selected[key], directory), selected))
    if with_cds or only_cds:
        for cc in ("MY", "BD"):
            row = cds_sample(cc, directory)
            links[row["resource_id"]] = [(cc.lower() + "_cds", cc)]
            rows.append(row)
        (directory / "requests.json").write_text(
            json.dumps({cc: tiny_request(cc) for cc in ("MY", "BD")}, indent=2) + "\n",
            encoding="utf-8",
        )
    # One delayed retry for a transient failure on a checksum-pinned file.
    for previous in rows.copy():
        key = previous["resource_id"]
        if previous["http_status"] in (502, 503, 504) and selected.get(key, {}).get(
            "expected_sha256"
        ):
            time.sleep(1)
            rows.append(fetch(key, selected[key], directory))
    with (directory / "manifest.csv").open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=["source_id", "country", *rows[0]], lineterminator="\n"
        )
        writer.writeheader()
        for row in rows:
            for source, cc in links[row["resource_id"]]:
                writer.writerow({"source_id": source, "country": cc, **row})
            print(row["resource_id"], row["status"], row["http_status"], row["size_bytes"])
    return list({row["resource_id"]: row for row in rows}.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--with-cds", action="store_true", help="Also try one ERA5 request per country"
    )
    mode.add_argument(
        "--only-cds", action="store_true", help="Retry just the tiny CDS requests"
    )
    mode.add_argument("--recheck", metavar="RUN", help="Recheck a saved raw run offline")
    parser.add_argument("--run", default=datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ"))
    args = parser.parse_args()
    name = args.recheck or args.run
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        parser.error("Use a new run name containing letters, digits, _ or -")
    directory = RAW / name
    if args.recheck:
        from .inventory import inventory

        print(
            "Rechecked local files. Recorded access outcomes:", inventory(directory)["status"]
        )
        return
    print(f"Local evidence in {directory}", flush=True)
    rows = run(directory, with_cds=args.with_cds, only_cds=args.only_cds)
    if not args.only_cds:
        from .inventory import inventory

        inventory(directory)
    if any(row["status"] != "OK" for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
