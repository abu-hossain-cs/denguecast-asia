"""Fetch only registered public objects. Log metadata, never response bodies or secrets."""

import hashlib
import json
import os
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

import yaml

from ..holdout import TestPeriodLocked, guard_period

CDS = "https://cds.climate.copernicus.eu/api"
COLLECTION = "reanalysis-era5-single-levels"
PUBLIC_QUERY = {"q", "filters", "page", "page_size"}
CC = "https://creativecommons.org/licenses/by/4.0/"
LIMIT = 80 * 1024 * 1024


def public_url(url: str) -> str:
    """Drop userinfo, fragments and transient download signatures."""
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ValueError("Expected an HTTPS endpoint")
    query = [(k, v) for k, v in parse_qsl(parts.query) if k in PUBLIC_QUERY]
    domain = parts.hostname
    if parts.port:
        domain += f":{parts.port}"
    return urlunsplit(("https", domain, quote(parts.path, safe="/%._-"), urlencode(query), ""))


def validate_format(data: bytes, fmt: str) -> None:
    """A 200 with an HTML error page is not a CSV, PDF or spreadsheet."""
    if not data:
        raise ValueError("Empty response")
    prefixes = {"pdf": b"%PDF-", "zip": b"PK\x03\x04", "xlsx": b"PK\x03\x04", "grib": b"GRIB"}
    if fmt in prefixes and not data.startswith(prefixes[fmt]):
        raise ValueError("Unexpected file header")
    if fmt == "json":
        json.loads(data)
    if fmt in ("html", "text", "csv"):
        html = b"<html" in data[:4096].lower() or b"<!doctype html" in data[:4096].lower()
        if (fmt == "html") != html:
            raise ValueError("Unexpected HTML content")
    if fmt == "csv" and b"," not in data.partition(b"\n")[0]:
        raise ValueError("CSV expected")


def blank(name: str, spec: dict) -> dict:
    return {
        "resource_id": name,
        "source_url": public_url(spec["url"]),
        "final_url": "",
        "accessed_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "http_status": "",
        "relative_path": "",
        "format": spec["format"],
        "size_bytes": "",
        "sha256": "",
        "licence": spec.get("licence", "UNVERIFIED"),
        "licence_url": CC if spec.get("licence") == "CC BY 4.0" else "",
        "redistribution_status": "LOCAL_ONLY",
        "status": "PENDING",
    }


def check_resource(name: str, spec: dict) -> None:
    """Never let a checksum, download date or issue date stand in for coverage."""
    if name in {"idengue_daily", "idengue_trends", "heoc", "heoc_dynamic"}:
        raise TestPeriodLocked("Live feeds require separate release-bounded ingestion")
    if spec["format"] not in {"csv", "xlsx", "pdf", "zip"} or name in {
        "dosm_state",
        "bbs_pocketbook",
        "open_provenance",
    }:
        return
    try:
        first, last = (
            date.fromisoformat(str(spec[k])) for k in ("observation_start", "observation_end")
        )
    except (KeyError, ValueError) as exc:
        raise TestPeriodLocked("Missing verified observation bounds") from exc
    guard_period(first, last)


def fetch(name: str, spec: dict, directory: Path, *, location: str | None = None) -> dict:
    check_resource(name, spec)
    row = blank(name, spec)
    req = Request(
        location or row["source_url"],
        headers={
            "User-Agent": "DengueCast-Asia/0.1 (research metadata checks)",
            "Accept-Encoding": "identity",
        },
    )
    try:
        with urlopen(req, timeout=50) as res:
            row.update(http_status=res.status, final_url=public_url(res.url))
            data = res.read(LIMIT + 1)
            if len(data) > LIMIT:
                row["status"] = "SIZE_LIMIT"
                return row
    except HTTPError as exc:
        row.update(http_status=exc.code, final_url=public_url(exc.url), status="HTTP_ERROR")
        exc.close()
        return row
    except (OSError, ValueError) as exc:
        row["status"] = "NETWORK_" + type(exc).__name__
        return row
    digest = hashlib.sha256(data).hexdigest()
    path = directory / f"{name}.{spec['format']}"
    with path.open("xb") as out:
        out.write(data)
    row.update(sha256=digest, size_bytes=len(data), relative_path=path.as_posix(), status="OK")
    try:
        validate_format(data, spec["format"])
    except ValueError:
        row["status"] = "FORMAT_MISMATCH"
    if spec.get("expected_sha256", digest) != digest:
        row["status"] = "CHECKSUM_MISMATCH"
    return row


def tiny_request(country: str) -> dict:
    """One historical hour on a small box. No country averages or surveillance data."""
    return {
        "product_type": ["reanalysis"],
        "variable": ["2m_temperature", "2m_dewpoint_temperature", "total_precipitation"],
        "year": ["2010"],
        "month": ["01"],
        "day": ["01"],
        "time": ["00:00"],
        "area": {"MY": [3.25, 101.5, 3.0, 101.75], "BD": [24.0, 90.25, 23.75, 90.5]}[country],
        "data_format": "grib",
        "download_format": "unarchived",
    }


def cds_sample(country: str, directory: Path) -> dict:
    """Use credentials only with the official CDS endpoint and keep signed URLs private."""
    name = country.lower() + "_era5_sample"
    spec = {
        "url": f"{CDS}/retrieve/v1/processes/{COLLECTION}/execution",
        "format": "grib",
        "licence": "CC BY 4.0",
    }
    row = blank(name, spec)
    try:
        key = os.environ.get("CDSAPI_KEY")
        path = Path.home() / ".cdsapirc"
        if not key and path.is_file():
            settings = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            key = settings.get("key")
        if not key:
            row["status"] = "BLOCKED_NO_CDS_KEY"
            return row
        import cdsapi

        client = cdsapi.Client(
            url=CDS, key=key, quiet=True, progress=False, retry_max=1, timeout=60
        )
        result = client.retrieve(COLLECTION, tiny_request(country))
        return fetch(name, spec, directory, location=result.location)
    except Exception as exc:
        # Messages from client libraries may contain signed URLs or credential fragments.
        row["status"] = "CDS_" + type(exc).__name__
        row["http_status"] = getattr(getattr(exc, "response", None), "status_code", "")
        return row
