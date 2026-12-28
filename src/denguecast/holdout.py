"""Reject protected observation windows before any loader or legacy probe runs."""

import os
from collections.abc import Callable
from datetime import date

import yaml

from .eligibility import PROJECT, FittingBlocked, documented, require_fitting_clearance
from .vintages import check_policy


class TestPeriodLocked(PermissionError):
    """Observation access was denied. Never retry by changing the environment."""


def _policy() -> dict:
    try:
        config = yaml.safe_load(PROJECT.read_text(encoding="utf-8"))
        lock, future = config["locked_test"], config["prospective"]
        valid = (
            check_policy(config["protocol"])
            and lock["design"] == "retrospective"
            and (lock["start_date"], lock["end_date"]) == (date(2026, 1, 1), date(2026, 12, 31))
            and lock["allowed_evaluations"] == 1
            and lock["status"] == "locked"
            and future["design"] == "secondary_prospective"
            and (future["start_date"], future["end_date"])
            == (date(2027, 1, 1), date(2027, 12, 31))
            and future["status"] == "closed"
            and future["backfill"] is False
            and future["require_preissue_archive"] is True
        )
    except (KeyError, TypeError, OSError, yaml.YAMLError, UnicodeError, ValueError) as exc:
        raise TestPeriodLocked("Unavailable or invalid test policy") from exc
    if not valid:
        raise TestPeriodLocked("Unrecognised test policy or dates")
    return config


def guard_period(first: date, last: date) -> None:
    """Guard inclusive observation dates. Never substitute the issue date for a target."""
    if type(first) is not date or type(last) is not date or last < first:
        raise TestPeriodLocked("Expected ordered calendar dates")
    config = _policy()
    lock = config["locked_test"]
    if last < lock["start_date"]:
        return
    if first < lock["start_date"] or last > lock["end_date"]:
        # 2027 requires its own prospective archive and release path. No test override.
        raise TestPeriodLocked("Mixed, prospective or out-of-study partition")
    if not (
        config["protocol"].get("approval") == "approved"
        and config["protocol"].get("stage") == 11
        and lock.get("protocol_approved") is True
        and documented(lock.get("release_record"))
        and os.environ.get("UNLOCK_TEST") == "1"
    ):
        raise TestPeriodLocked("2026 retrospective outcomes are locked")
    try:
        require_fitting_clearance()
    except FittingBlocked as exc:
        raise TestPeriodLocked("Country evidence gate is closed") from exc


def read_partition[T](first: date, last: date, loader: Callable[[], T]) -> T:
    """Verify trusted manifest coverage before invoking a loader, even for mixed partitions."""
    guard_period(first, last)
    return loader()
