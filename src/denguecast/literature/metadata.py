"""Resolve supplied identifiers only. Keep registry records separate from reading decisions."""

import hashlib
import html
import json
import os
import re
import time
import unicodedata
from datetime import UTC, datetime
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import quote, unquote, urlencode, urlsplit
from urllib.request import Request, urlopen

URLS = {
    "crossref": "https://api.crossref.org/works/",
    "openalex": "https://api.openalex.org/works/https://doi.org/",
    "unpaywall": "https://api.unpaywall.org/v2/",
}
QUARTILE = "TO VERIFY (SJR/JCR)"
AGENT = "DengueCast-Asia/0.1 (https://github.com/abu-hossain-cs/denguecast-asia)"


def normalize(value: str) -> str:
    """Accept bare DOIs and doi.org URLs. Do not infer missing suffixes."""
    value = value.strip()
    if re.match(r"^https?://(?:dx\.)?doi\.org/", value, re.I):
        value = unquote(urlsplit(value).path[1:])
    value = re.sub(r"^doi:\s*", "", value, flags=re.I).lower()
    if not re.fullmatch(r"10\.\d{4,9}/[-._;()/:a-z0-9+]+", value):
        raise ValueError("Unsupported DOI syntax. Supply one bare DOI per line.")
    return value


def parse_list(text):
    items = {}
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            items[normalize(line)] = None
        except ValueError as exc:
            raise ValueError(f"Line {number}. {exc}") from exc
    if not items:
        raise ValueError("No DOIs supplied.")
    return list(items)


def request_json(url):
    with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=30) as response:
        return json.loads(response.read(8_000_000))


def clean(text):
    if not isinstance(text, str):
        raise ValueError("Missing text field")
    return " ".join(html.unescape(re.sub("<[^>]*>", "", text)).split())


def crossref_record(payload, doi):
    if payload["status"] != "ok" or payload["message-type"] != "work":
        raise ValueError("No Crossref work")
    work = payload["message"]
    if normalize(work["DOI"]) != doi:
        raise ValueError("DOI mismatch")
    if work["type"] not in ("journal-article", "proceedings-article"):
        raise ValueError("Not a journal or proceedings paper")
    year = work["published"]["date-parts"][0][0]
    title = clean(work["title"][0])
    journal = clean(work["container-title"][0])
    authors = []
    for author in work["author"]:
        if author.get("family"):
            name = ", ".join(clean(author[k]) for k in ("family", "given") if author.get(k))
        else:
            name = clean(author["name"])
        if not name:
            raise ValueError("Missing author")
        authors.append(name)
    if not (authors and title and journal and type(year) is int and 1000 <= year <= 9999):
        raise ValueError("Incomplete record")
    family = unicodedata.normalize("NFKD", authors[0].split(",")[0]).lower()
    stem = re.sub("[^a-z]", "", family)[:14] or "paper"
    tag = hashlib.sha256(doi.encode()).hexdigest()[:6]
    return {
        "doi": doi,
        "key": f"{stem}{year}-{tag}",
        "title": title,
        "type": work["type"],
        "year": year,
        "journal": journal,
        "publisher": clean(work.get("publisher", "")),
        "authors": authors,
        "volume": clean(work.get("volume", "")),
        "issue": clean(work.get("issue", "")),
        "pages": clean(work.get("page") or work.get("article-number", "")),
    }


def public_link(url):
    """Accept public HTTPS leads, never save contact or temporary credential parameters."""
    if not isinstance(url, str):
        return None
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        return None
    if re.search(
        r"email|mailto|token|key|signature|credential|auth|expires", parts.query, re.I
    ):
        return None
    return url


def secondary(source, payload, doi):
    if normalize(payload["doi"]) != doi:
        raise ValueError("Provider DOI mismatch")
    if source == "openalex":
        location = payload.get("best_oa_location") or {}
        venue = (payload.get("primary_location") or {}).get("source") or {}
        return {
            "id": public_link(payload["id"]),
            "title": clean(payload["title"]),
            "year": payload["publication_year"],
            "venue": venue.get("display_name"),
            "license": location.get("license"),
            "candidate": public_link(location.get("pdf_url")),
            "retracted": payload.get("is_retracted"),
        }
    location = payload.get("best_oa_location") or {}
    candidate = None
    if payload.get("is_oa") is True:
        candidate = public_link(location.get("url_for_pdf")) or public_link(location.get("url"))
    return {"candidate": candidate, "is_oa": payload.get("is_oa")}


def resolve(doi, get=request_json):
    doi = normalize(doi)
    contact = os.getenv("LITERATURE_EMAIL", "").strip()
    key = os.getenv("OPENALEX_API_KEY", "").strip()
    if contact and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", contact):
        raise ValueError("Check LITERATURE_EMAIL in the local environment.")
    result = {"doi": doi, "checked_utc": datetime.now(UTC).isoformat(timespec="seconds")}
    for source, base in URLS.items():
        params = {}
        if source == "unpaywall":
            if not contact:
                result[source] = {"status": "NOT RUN (no LITERATURE_EMAIL)"}
                continue
            params["email"] = contact
        elif source == "openalex" and key:
            params["api_key"] = key
        elif source == "crossref" and contact:
            params["mailto"] = contact
        url = base + quote(doi, safe="/") + ("?" + urlencode(params) if params else "")
        for attempt in range(3):
            try:
                raw = get(url)
                if source == "crossref":
                    record = crossref_record(raw, doi)
                else:
                    record = secondary(source, raw, doi)
                result[source] = {"status": "DOI matched", **record}
                break
            except HTTPError as exc:
                result[source] = {"status": f"UNVERIFIED (HTTP {exc.code})"}
                if exc.code not in (429, 500, 502, 503, 504):
                    break
            except (OSError, HTTPException):
                result[source] = {"status": "UNVERIFIED (network)"}
            except (ValueError, KeyError, TypeError, AttributeError, IndexError):
                result[source] = {"status": "UNVERIFIED (record or DOI)"}
                break
            if attempt < 2:
                time.sleep(2 ** (attempt + 1))
    return result


def verified(row):
    data = row["crossref"]
    return data["status"] == "DOI matched" and data.get("doi") == normalize(row["doi"])


def tex(text):
    escaped = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(escaped.get(ch, "\\" + ch if ch in "{}&_%#$" else ch) for ch in str(text))


def bibliography(rows):
    """OpenAlex, PDF checks and human notes never supply fields for citations."""
    entries = {}
    for row in rows:
        if not verified(row):
            continue
        data = row["crossref"]
        kind = "article" if data["type"] == "journal-article" else "inproceedings"
        key = data["key"]
        fields = {
            "author": " and ".join(tex(a) for a in data["authors"]),
            "title": "{" + tex(data["title"]) + "}",
            "journal" if kind == "article" else "booktitle": tex(data["journal"]),
            "year": data["year"],
            "publisher": tex(data["publisher"]),
            "volume": tex(data["volume"]),
            "number": tex(data["issue"]),
            "pages": re.sub(r"(?<=\d)[–-](?=\d)", "--", tex(data["pages"])),
            "doi": data["doi"],
            "url": "https://doi.org/" + data["doi"],
        }
        body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields.items() if v)
        entry = f"@{kind}{{{key},\n{body}\n}}\n"
        if key in entries and entries[key] != entry:
            raise ValueError("BibTeX key collision. Resolve before exporting.")
        entries[key] = entry
    return "\n".join(entries.values())
