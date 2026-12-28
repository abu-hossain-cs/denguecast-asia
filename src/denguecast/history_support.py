"""Calendar upper bounds for Bangladesh. No case files, gate changes or model fitting."""

import csv
import io

import yaml

from denguecast.eligibility import PROJECT, meets_history_rule
from denguecast.origins import DAY, month_end


def upper_bound(start: int, validation: int, lead: int, areas: int, plan: dict) -> dict:
    """Assume complete monthly histories and prompt release, separately for each lead."""
    if (
        validation not in plan["validation_years"]
        or lead not in plan["monthly_horizons"]
        or not 1 <= areas <= 8
        or not 1900 <= start <= validation
    ):
        raise ValueError("Expected a development calendar scenario")
    fit = plan["training_windows"][validation]
    cap = fit["target_cap"]
    label_limit = fit["label_cutoff"]

    def supports(year, month):
        # All the earlier observations for this same month are assumed released
        # on the following day. Under real delays and gaps support can decrease.
        issue = month_end(year, month - lead)
        eligible = (y for y in range(start, year) if month_end(y, month) + DAY <= issue)
        return meets_history_rule(year, eligible)

    possible = sum(
        supports(y, m)
        for y in range(start, cap.year + 1)
        for m in range(1, 13)
        if month_end(y, m) <= cap
        and month_end(y, m) + plan["label_maturity_days"] * DAY <= label_limit
    )
    covered = sum(supports(validation, m) for m in range(1, 13))
    return dict(
        assumption="CALENDAR_UPPER_BOUND_ONLY",
        first_full_year=start,
        divisions=areas,
        lead_months=lead,
        validation_year=validation,
        training_cap=cap.isoformat(),
        matching_target_months_per_division=covered,
        max_seasonal_errors_per_division=possible,
        max_pooled_errors=possible * areas,
        fewer_than_30_even_at_maximum=possible * areas < 30,
    )


def scenarios():
    plan = yaml.safe_load(PROJECT.read_text(encoding="utf8"))["protocol"]
    rows = [
        upper_bound(start, year, h, 8, plan)
        for start in (2018, 2019, 2020, 2022)
        for year in plan["validation_years"]
        for h in plan["monthly_horizons"]
    ]
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


if __name__ == "__main__":
    print(scenarios(), end="")
