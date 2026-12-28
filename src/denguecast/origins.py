"""Generate design dates only. No observation files or evaluation results are inputs."""

import csv
import io
from calendar import monthrange
from collections.abc import Iterator
from datetime import date, timedelta
from typing import NamedTuple

import yaml

from .holdout import PROJECT
from .vintages import check_policy

DAY = timedelta(days=1)


class Origin(NamedTuple):
    split: str
    country: str
    unit: str
    horizon: int
    issue_date: date
    target_start: date
    target_end: date
    fit_target_end_cap: date
    fit_label_as_of: date
    target_label_as_of: date
    selection_as_of: date | None
    calibration_target_end_cap: date | None
    calibration_label_as_of: date | None


def month_end(year: int, month: int) -> date:
    year_delta, index = divmod(month - 1, 12)
    year += year_delta
    return date(year, index + 1, monthrange(year, index + 1)[1])


def last_closed_period(unit: str, upper: date) -> date:
    if unit == "week":
        return upper - timedelta(days=(upper.weekday() - 5) % 7)
    if unit == "month":
        if upper == month_end(upper.year, upper.month):
            return upper
        return upper.replace(day=1) - DAY
    raise ValueError("Unknown calendar unit")


def targets(end: date, settings: dict) -> Iterator[tuple[str, str, int, date, date]]:
    if end.weekday() == 5:
        for h in settings["horizons_weeks"]:
            yield "MY", "week", h, end - timedelta(weeks=h), end - 6 * DAY
    if end == month_end(end.year, end.month):
        for h in settings["protocol"]["monthly_horizons"]:
            for country in ("MY", "BD"):
                yield (
                    country,
                    "month",
                    h,
                    month_end(end.year, end.month - h),
                    end.replace(day=1),
                )


def origins(settings: dict) -> Iterator[Origin]:
    """Enumerate candidate targets. Neither a calendar row nor a label date grants access."""
    plan = settings["protocol"]
    maturity = timedelta(days=plan["label_maturity_days"])
    years = plan["validation_years"]
    cal_start, cal_end = plan["calibration_start"], plan["calibration_end"]
    if not (
        check_policy(plan)
        and plan["weekly_end"] == "Saturday"
        and years == [2023, 2024]
        and plan["tuning_end"] == date(2024, 12, 31)
        and plan["tuning_as_of"] == plan["tuning_end"] + maturity
        and (cal_start, cal_end) == (date(2025, 1, 1), date(2025, 12, 31))
        and plan["calibration_as_of"] == cal_end + maturity
        and plan["calibration_cutoff"] == "prior_day"
        and maturity == 90 * DAY
    ):
        raise ValueError("Calendar inconsistent with protocol-v2.1")
    folds = [("validation", date(y, 1, 1), date(y, 12, 31)) for y in years]
    folds.append(("recalibration", cal_start, cal_end))
    for split, year in (("locked_test", 2026), ("prospective", 2027)):
        window = settings[split]
        if (window["start_date"], window["end_date"]) != (date(year, 1, 1), date(year, 12, 31)):
            raise ValueError("Evaluation window inconsistent with protocol-v2.1")
        folds.append((split, window["start_date"], window["end_date"]))
    for split, first, last in folds:
        bank = plan["training_windows"][min(first.year, cal_start.year)]
        cap, fit_as_of = bank["target_cap"], bank["label_cutoff"]
        for offset in range((last - first).days + 1):
            end = first + offset * DAY
            for country, unit, h, issue, start in targets(end, settings):
                if not cap + maturity <= fit_as_of < issue < start <= end:
                    raise ValueError("Training data unavailable before issue")
                selected = cal_cap = cal_as_of = None
                if split in {"locked_test", "prospective"}:
                    # Early 2026 forecasts precede complete 2025 label maturity.
                    selected = plan["tuning_as_of"]
                    cal_as_of = min(issue - DAY, plan["calibration_as_of"])
                    cal_cap = last_closed_period(unit, min(cal_end, cal_as_of - maturity))
                    if not (selected < issue and cal_start <= cal_cap <= cal_end):
                        raise ValueError("Invalid selection or adjustment cutoff")
                yield Origin(
                    split,
                    country,
                    unit,
                    h,
                    issue,
                    start,
                    end,
                    cap,
                    fit_as_of,
                    end + maturity,
                    selected,
                    cal_cap,
                    cal_as_of,
                )


def calendar_csv() -> str:
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(Origin._fields)
    out.writerows(origins(yaml.safe_load(PROJECT.read_text(encoding="utf-8"))))
    return stream.getvalue()


if __name__ == "__main__":
    print(calendar_csv(), end="")
