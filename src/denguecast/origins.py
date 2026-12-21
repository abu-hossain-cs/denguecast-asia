"""Emit only the prespecified calendar. No access to observations or outcome counts."""

import csv
import io
from calendar import monthrange
from datetime import date, timedelta

import yaml

from .holdout import PROJECT


def month_end(year: int, month: int) -> date:
    year_delta, index = divmod(month - 1, 12)
    year += year_delta
    return date(year, index + 1, monthrange(year, index + 1)[1])


def origins(settings: dict):
    plan, lock = settings["protocol"], settings["locked_test"]
    if plan["weekly_end"] != "Saturday":
        raise ValueError("Reconcile the week convention before generating origins")
    folds = [
        (
            "validation",
            date(y, 1, 1),
            min(date(y, 12, 31), plan["tuning_end"]),
            date(y - 1, 9, 30),
        )
        for y in plan["validation_years"]
    ]
    folds.extend(
        [
            (
                "calibration",
                plan["calibration_start"],
                plan["calibration_end"],
                plan["tuning_end"],
            ),
            ("locked_test", lock["start_date"], lock["end_date"], plan["tuning_end"]),
        ]
    )
    for role, first, last, fit_end in folds:
        for offset in range((last - first).days + 1):
            end = first + timedelta(days=offset)
            if end.weekday() == 5:
                for h in settings["horizons_weeks"]:
                    yield (
                        role,
                        "MY",
                        "week",
                        h,
                        end - timedelta(weeks=h),
                        end - timedelta(days=6),
                        end,
                        fit_end,
                    )
            if end == month_end(end.year, end.month):
                for h in plan["monthly_horizons"]:
                    for country in ("MY", "BD"):
                        yield (
                            role,
                            country,
                            "month",
                            h,
                            month_end(end.year, end.month - h),
                            end.replace(day=1),
                            end,
                            fit_end,
                        )


def calendar_csv() -> str:
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(
        [
            "split",
            "country",
            "unit",
            "horizon",
            "issue_date",
            "target_start",
            "target_end",
            "fit_target_end_cap",
        ]
    )
    out.writerows(origins(yaml.safe_load(PROJECT.read_text(encoding="utf-8"))))
    return stream.getvalue()


if __name__ == "__main__":
    print(calendar_csv(), end="")
