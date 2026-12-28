"""Protocol v2.1. All dates are local. This module never retrieves observations."""

from dataclasses import dataclass
from datetime import date, timedelta

from denguecast.eligibility import documented

DAY = timedelta(days=1)
DESCRIPTION = "retrospective hindcasts using final data with simulated information cutoffs"
WEATHER_DAYS = 7
MATURITY = 90
POLICY = {
    "prefer_dated": True,
    "weather_min_local_days": WEATHER_DAYS,
    "case_delay": "agency_documented",
    "fixed_delay_only_without_vintages": True,
    "label_fallback": "agency_final_only_without_day_90_version",
    "prospective_dated_only": True,
    "extra_case_periods": [1, 2],
    "report_as": DESCRIPTION,
}


def check_policy(plan):
    return (
        plan.get("version") == "protocol-v2.1"
        and plan.get("availability") == POLICY
        and plan.get("label_maturity_days") == MATURITY
        and plan.get("minimum_prior_seasons") == 3
        and plan.get("minimum_baseline_errors") == 30
    )


@dataclass(frozen=True)
class Final:
    """References to verified sources, never a substitute for checking a country's gate."""

    value: object
    source: str
    delay_record: str | None = None
    absence_record: str | None = None


@dataclass(frozen=True)
class Choice:
    value: object
    effective: date
    method: str
    evidence: Final | None = None
    vintage: date | None = None

    @property
    def reporting(self):
        return DESCRIPTION if self.evidence is not None else "dated vintage"


def provenance(trace):
    """Summarise a snapshot ledger without copying observed values into reports."""
    if not trace:
        raise ValueError("No release ledger")
    counts = {}
    simulated = False
    for (_, _, _, kind, _), record in trace.items():
        mode = record.method
        counts.setdefault(kind, {})
        counts[kind][mode] = counts[kind].get(mode, 0) + 1
        simulated |= record.evidence is not None
    return {"report_as": DESCRIPTION if simulated else "dated vintages", "counts": counts}


def _dated(end, versions, cutoff):
    # A suppressed release (value None) is a dated record. Do not fill over it.
    seen = set()
    latest = None
    for d, value in versions:
        if type(d) is not date or d < end or d in seen:
            raise ValueError("Invalid or ambiguous local effective date")
        seen.add(d)
        if d <= cutoff and (latest is None or d > latest.effective):
            latest = Choice(value, d, "dated", vintage=d)
    return latest


def _evidenced(final):
    return (
        isinstance(final, Final)
        and final.value is not None
        and documented(final.source)
        and documented(final.absence_record)
    )


def _historical(target):
    # Stream follows the target, including early 2027 issues scheduled in 2026.
    if type(target) is not date or target.year > 2027:
        raise ValueError("No registered stream")
    return target.year <= 2026


def predictor(kind, end, versions, issue, *, target, agency_days=None, final=None):
    """Versions use effective dates. Apply the larger of release and delay constraints."""
    historical = _historical(target)
    if kind not in ("cases", "weather") or issue >= target:
        raise ValueError("Invalid predictor or issue")
    if agency_days is not None and (type(agency_days) is not int or agency_days < 0):
        raise ValueError("Invalid agency delay")
    delay = max(WEATHER_DAYS if kind == "weather" else 0, agency_days or 0)
    floor = end + delay * DAY
    if issue < floor:
        return None
    versions = tuple(versions)
    if versions:
        # A late release is evidence of unavailability. Never simulate an earlier one.
        choice = _dated(end, versions, issue)
        if choice is None:
            return None
        return Choice(
            choice.value, max(floor, choice.effective), "dated", vintage=choice.vintage
        )
    if (
        not historical
        or not _evidenced(final)
        or not documented(final.delay_record)
        or (kind == "cases" and agency_days is None)
    ):
        return None
    return Choice(final.value, floor, "fixed-delay", final)


def label(end, versions, cutoff, *, target, agency_final=None):
    """Apply the fold cutoff, then freeze by day 90. Never promote a label to a lag."""
    historical = _historical(target)
    if target < end:
        raise ValueError("Label after evaluation target")
    maturity = end + MATURITY * DAY
    if cutoff < maturity:
        return None
    choice = _dated(end, versions, maturity)
    if choice is not None:
        return Choice(choice.value, maturity, "dated-label", vintage=choice.vintage)
    if historical and _evidenced(agency_final):
        return Choice(agency_final.value, maturity, "agency-final-label", agency_final)
    return None
