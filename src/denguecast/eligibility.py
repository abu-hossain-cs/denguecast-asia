"""Protocol-v2.1 policy checks. This module never loads observations or fits an estimator."""

from collections.abc import Iterable
from datetime import date
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[2] / "config" / "project.yaml"
COUNTRIES = {"MY": "malaysia", "BD": "bangladesh"}
FIELDS = ("source", "case_definition", "reporting_delay", "reuse_permission")
MINIMUM_PRIOR_SEASONS = 3
MINIMUM_BASELINE_ERRORS = 30


class FittingBlocked(PermissionError):
    """Country evidence or explicit post-Stage-4 fitting clearance is missing."""


def documented(value: object) -> bool:
    return isinstance(value, str) and value.strip().casefold() not in {
        "",
        "unverified",
        "pending",
        "unknown",
        "tbd",
        "none",
        "n/a",
        "null",
    }


def _country_ready(code: str, country: dict) -> None:
    if country["country_code"] != code:
        raise FittingBlocked("Wrong country record")
    for name in FIELDS:
        item = country["data_gate"][name]
        if item["status"] != "VERIFIED" or not documented(item["evidence"]):
            raise FittingBlocked(f"{code} lacks verified {name} evidence")
    if country["reporting_delay_status"] != "VERIFIED":
        raise FittingBlocked(f"{code} reporting delay not verified")
    # Absence of a constant is legitimate only with documented per-record publication dates.
    delay = country["reporting_delay_days"]
    if not (
        (type(delay) is int and delay >= 0)
        or (delay is None and country.get("reporting_delay_basis") == "record_vintages")
    ):
        raise FittingBlocked(f"{code} missing delay rule")
    if not (
        country["verification"] == "VERIFIED"
        and country["unit_decision"]["modelling_authorised"] is True
    ):
        raise FittingBlocked(f"{code} modelling permission missing")


def require_fitting_clearance() -> None:
    """Check the entire registered design. A caller cannot omit the other country."""
    from .vintages import check_policy

    try:
        project = yaml.safe_load(PROJECT.read_text(encoding="utf-8"))
        plan, gate = project["protocol"], project["data_gate"]
        if (
            not check_policy(plan)
            or plan["approval"] != "approved"
            or type(plan["stage"]) is not int
            or plan["stage"] <= 4
            or gate["modelling_authorised"] is not True
        ):
            raise FittingBlocked("Fitting prohibited until explicitly authorised after Stage 4")
        codes = gate["participating_countries"]
        if codes != ["MY", "BD"] and not (
            codes == ["MY"] and documented(gate["malaysia_only_decision"])
        ):
            raise FittingBlocked("Unapproved change to country scope")
        for code in codes:
            path = PROJECT.with_name(COUNTRIES[code] + ".yaml")
            _country_ready(code, yaml.safe_load(path.read_text(encoding="utf-8")))
    except FittingBlocked:
        raise
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as exc:
        raise FittingBlocked("Incomplete or unreadable evidence register") from exc


def prior_seasons(target_year: int, eligible_slot_years: Iterable[int]) -> tuple[int, ...]:
    """Input is the verified, available year set for ONE area and matching seasonal slot."""
    return tuple(
        sorted({y for y in eligible_slot_years if type(y) is int and 0 < y < target_year})
    )


def meets_history_rule(target_year: int, eligible_slot_years: Iterable[int]) -> bool:
    return len(prior_seasons(target_year, eligible_slot_years)) >= MINIMUM_PRIOR_SEASONS


def bangladesh_scope(
    eligible_validation_years: Iterable[int], *, usable: bool, training_errors=None
) -> str:
    """Require both season-eligible folds and baseline support at both monthly leads.

    Each count is the number of eligible historical errors for one fold, lead and
    baseline. Absence of counts never passes. Calendar maxima are not evidence.
    """
    if not usable:
        return "malaysia_only"
    if not {2023, 2024} <= set(eligible_validation_years) or training_errors is None:
        return "exploratory"
    for year in (2023, 2024):
        for lead in (1, 2):
            for model in ("seasonal", "persistence", "historical"):
                n = training_errors.get((year, lead, model))
                if type(n) is not int or n < MINIMUM_BASELINE_ERRORS:
                    return "exploratory"
    return "conditional_transfer"


def supports_block_interval(
    split: str, unit: str, paired_dates: Iterable[date], settings: dict
) -> bool:
    """Calendar support only. Variation and finite-score checks belong to the future scorer."""
    years = {"validation": (2023, 2024), "locked_test": (2026,), "prospective": (2027,)}
    if split not in years or unit not in {"week", "month"}:
        return False
    rule = settings["protocol"]["bootstrap"]
    if (
        rule["method"] != "paired_circular_within_year"
        or rule["validation_years_required"] != 2
    ):
        return False
    periods = set(paired_dates)
    if any(type(d) is not date or d.year not in years[split] for d in periods):
        return False
    # Never stitch two short runs together over a missing observation or a year boundary.
    block = rule["block_lengths"][unit]
    for year in years[split]:
        blocks = run = 0
        previous = None
        for d in sorted(day for day in periods if day.year == year):
            if (unit == "week" and d.weekday() != 5) or (
                unit == "month" and date.fromordinal(d.toordinal() + 1).day != 1
            ):
                return False
            if previous and (
                (unit == "week" and (d - previous).days != 7)
                or (unit == "month" and d.month - previous.month != 1)
            ):
                run = 0
            run += 1
            if run == block:
                blocks += 1
                run = 0
            previous = d
        if blocks < rule["minimum_blocks_per_year"]:
            return False
    return True
