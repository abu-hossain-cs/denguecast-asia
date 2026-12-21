"""Gate dated observations before opening a partition. The calendar contains no outcomes."""

import os
from collections.abc import Callable
from datetime import date
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[2] / "config" / "project.yaml"


class TestPeriodLocked(PermissionError):
    """Observation access was denied. Never retry by changing the environment."""


def _policy() -> tuple[date, date, bool]:
    try:
        config = yaml.safe_load(PROJECT.read_text(encoding="utf-8"))
        lock = config["locked_test"]
        start, end = lock["start_date"], lock["end_date"]
        valid = (
            type(start) is date
            and type(end) is date
            and (start, end) == (date(2027, 1, 1), date(2027, 12, 31))
            and lock["allowed_evaluations"] == 1
            and lock["status"] == "locked"
            and config["protocol"]["version"] == "protocol-v1"
        )
        approved = (
            lock["protocol_approved"] is True and config["protocol"]["approval"] == "approved"
        )
    except (KeyError, TypeError, OSError, yaml.YAMLError, UnicodeError) as exc:
        raise TestPeriodLocked("Unavailable or invalid test policy") from exc
    if not valid:
        raise TestPeriodLocked("Unrecognised test policy or dates")
    return start, end, approved


def guard_period(first: date, last: date) -> None:
    """Use inclusive observation dates, never issue dates. Unknown bounds fail closed."""
    if type(first) is not date or type(last) is not date or last < first:
        raise TestPeriodLocked("Expected ordered calendar dates")
    start, end, approved = _policy()
    if last < start:
        return
    if last > end:
        raise TestPeriodLocked("Dates beyond the registered study require a new policy")
    if not approved or os.environ.get("UNLOCK_TEST") != "1":
        raise TestPeriodLocked("Locked outcome window. Author approval and release required")


def read_partition[T](first: date, last: date, loader: Callable[[], T]) -> T:
    """Check trusted manifest limits before invoking a loader, even for mixed partitions."""
    guard_period(first, last)
    return loader()
