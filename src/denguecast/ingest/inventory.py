"""Rebuild structural evidence from a local Stage 1 manifest and its unmodified files."""

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from ..holdout import TestPeriodLocked, guard_period
from .indexes import catalogue, idengue, pdf_structure, release_audit, selangor
from .structure import daily_csv, dosm, spatial, workbook_keys


def checked(directory: Path) -> tuple[dict, dict]:
    paths = {}
    states = {}
    with (directory / "manifest.csv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            key = row["resource_id"]
            states[key] = row["status"]
            if row["status"] != "OK" or key in paths:
                continue
            captured = row.get("accessed_at_utc")
            if not captured:
                raise TestPeriodLocked("Missing archive date")
            ts = datetime.fromisoformat(captured)
            if ts.tzinfo is None:
                raise TestPeriodLocked("Unknown archive time zone")
            last = ts.astimezone(timezone(timedelta(hours=8))).date()
            # A legacy archive has no partition manifest. A post-2025 capture might
            # contain both development and protected outcomes, even after release.
            guard_period(date.min, last)
            path = directory / f"{key}.{row['format']}"
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest != row["sha256"] or path.stat().st_size != int(row["size_bytes"]):
                raise ValueError(f"File no longer matches manifest: {key}")
            paths[key] = path
    return paths, states


def publication_record(path: Path) -> dict:
    record = json.loads(path.read_text(encoding="utf-8"))
    text = record["description"]
    return {
        "doi": record["doi"]["id"],
        "version": record["version"],
        "published": record["publish_date"],
        "licence": record["data_licence"]["short_name"],
        "declared_rows": re.findall(r"(\d+) rows", text),
        "raw_source_links": len(record.get("related_links", [])),
    }


def inventory(directory: Path) -> dict:
    paths, states = checked(directory)
    out = {
        "unique_resources": len(states),
        "status": dict(Counter(states.values())),
        "unavailable": {k: v for k, v in states.items() if v != "OK"},
    }
    errors = {}

    def text(key):
        return paths[key].read_text(encoding="utf-8")

    def capture(name, func, *args):
        try:
            out[name] = func(*args)
        except TestPeriodLocked:
            raise
        except Exception as exc:
            # Unfamiliar formats must not silently become zero counts or raw data in logs.
            errors[name] = type(exc).__name__

    for key, path in paths.items():
        if path.suffix == ".pdf":
            capture(key, pdf_structure, path)
        elif key.startswith("catalogue_"):
            capture(key, catalogue, text(key))
        elif key in {"my_annual_record", "bd_monthly_record", "bd_daily_record"}:
            capture(key, publication_record, path)
        elif key.startswith("bd_daily_"):
            capture(key, daily_csv, path)
        elif key in {"heoc", "heoc_dynamic"}:
            out[key] = {
                "year_options": re.findall(r"\s*(\d{4})\s*</option", text(key)),
                "label_checks": [
                    label
                    for label in (
                        "By Year",
                        "By Month",
                        "By Date",
                        "Division & City corporation",
                        "last 24 hours",
                        "Admitted",
                        "Discharged",
                    )
                    if label.lower() in text(key).lower()
                ],
            }
    if "selangor_index" in paths:
        capture("selangor_index", selangor, text("selangor_index"))
    if "idengue_daily" in paths:
        capture("idengue_daily", idengue, text("idengue_daily"))
    if "idengue_about" in paths:
        out["idengue_about"] = {
            "mentions_daily_updates": "dikemaskini setiap hari" in text("idengue_about")
        }
    if "edengue_access" in paths:
        out["edengue_access"] = {
            "mentions_permission": "permission of the Ministry of Health Malaysia"
            in text("edengue_access"),
            "mentions_epidemiological_weeks": "aggregated by epidemiological week"
            in text("edengue_access"),
        }
    if {"dghs_archive", "dghs_recent"} <= paths.keys():
        extra = [text(k) for k in paths if k.startswith("dghs_dec")]
        capture("dghs", release_audit, text("dghs_archive"), text("dghs_recent"), extra)
    for key, cc in (("my_annual", "MY"), ("bd_monthly", "BD")):
        if key in paths:
            capture(key, workbook_keys, paths[key], cc)
    if "dosm_state" in paths:
        capture("dosm_state", dosm, paths["dosm_state"])
    if {"open_spatial", "open_provenance"} <= paths.keys():
        capture("open_spatial", spatial, paths["open_spatial"], paths["open_provenance"])
    if "open_licence" in paths:
        rights = json.loads(text("open_licence"))["data"]["attributes"]["rightsList"]
        out["open_licence"] = [r.get("rightsIdentifier") for r in rights]
    for key in ("mys_grid", "bgd_grid"):
        if key in paths:
            data = json.loads(text(key))["properties"]
            out[key] = {
                k: data[k]
                for k in (
                    "name",
                    "year",
                    "Release",
                    "Version",
                    "resolution",
                    "Digital Object Identifier (DOI)",
                    "projection:epsg",
                    "data:nodata_value",
                )
            }
            out[key]["cc_by_4"] = "CC-BY-4.0" in data["data:band_1"]
    if "era5_record" in paths:
        meta = json.loads(text("era5_record"))
        out["era5_record"] = {
            "doi": meta["sci:doi"],
            "licence": meta["license"],
            "catalogue_interval": meta["extent"]["temporal"]["interval"],
            "latency_text": re.findall(r"latency of about \d+ days", meta["description"]),
        }
    if "era5_fields" in paths:
        fields = json.loads(text("era5_fields"))
        groups = next(a for a in fields if a["name"] == "variable")["details"]["groups"]
        available = {k for group in groups for k in group["values"]}
        out["era5_fields"] = sorted(
            available
            & {
                "2m_dewpoint_temperature",
                "2m_temperature",
                "total_precipitation",
                "maximum_2m_temperature_since_previous_post_processing",
                "minimum_2m_temperature_since_previous_post_processing",
            }
        )
    out["parsing_errors"] = errors
    (directory / "structure.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if errors:
        raise ValueError(f"Check changed layouts in {', '.join(errors)}")
    return out
