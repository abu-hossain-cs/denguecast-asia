"""The offline registration/author gate has no network client or implicit release."""

import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

TAG = "protocol-v3.5"
ROOT = Path(__file__).resolve().parents[1]


def check(ok):
    if not ok:
        raise PermissionError("Reserved evaluation sealed. Missing or invalid evidence.")


def timestamp(s):
    t = datetime.fromisoformat(s)
    check(t.utcoffset() is not None)
    return t.astimezone(UTC)


def verify_record(reg, author, revision, now):
    """Validate separately recorded evidence. An OSF page is not fetched or authenticated."""
    try:
        check(
            bool(
                re.fullmatch(
                    r"https://osf[.]io/[a-z0-9]{5,8}(?:/overview)?/?", reg["registration_url"]
                )
            )
        )
        check(
            reg["registration_url"].split("/")[3]
            not in {
                "draft",
                "xxxxx",
                "abcde",
                "example",
                "project",
                "confirm",
                "admin",
                "search",
                "login",
                "register",
                "settings",
            }
        )
        check(reg["protocol"] == TAG and author["protocol"] == TAG)
        check(
            reg["registration_verified"] is True and reg["independent_review_complete"] is True
        )
        check(bool(re.fullmatch("[0-9a-f]{40}", revision)))
        check(reg["revision"] == author["revision"] == revision)
        check(author["author_message"] == "UNLOCK 2026")
        check(author["registration_url"] == reg["registration_url"])
        check(timestamp(reg["registered_at"]) < timestamp(author["author_message_at"]) <= now)
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError) as exc:
        raise PermissionError("Reserved evaluation sealed. Evidence unreadable.") from exc


def read_receipt(path):
    check(not path.is_symlink() and path.is_file() and path.stat().st_size <= 8192)

    def unique(items):
        check(len(dict(items)) == len(items))
        return dict(items)

    return json.loads(path.read_text(), object_pairs_hook=unique)


def locked_revision():
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(ROOT), *args], text=True, stderr=subprocess.DEVNULL
        ).strip()

    commit = git("rev-parse", "HEAD")
    check(commit == git("rev-parse", f"{TAG}^{{commit}}"))
    check(
        not git(
            "status",
            "--porcelain",
            "--untracked-files=all",
            "--",
            "bd35",
            "bd34/run",
            "src",
            "pyproject.toml",
            "uv.lock",
        )
    )
    return commit


def authorize(root):
    try:
        reg = read_receipt(root / "registration.json")
        author = read_receipt(root / "author_release.json")
        revision = locked_revision()
        verify_record(reg, author, revision, datetime.now(UTC))
        return revision
    except (ValueError, TypeError, OSError, subprocess.SubprocessError) as exc:
        raise PermissionError("Reserved evaluation sealed. No outcome read.") from exc


def dispatch(mode, root, dry_run, reserved):
    if mode == "dry-run":
        return dry_run(root)
    check(mode == "reserved")
    revision = authorize(root)
    return reserved(root, revision)
