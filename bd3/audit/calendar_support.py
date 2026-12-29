"""Calendar-only ceiling under the proposed rules. No outcome column is read."""

import csv
from datetime import date, timedelta
from pathlib import Path


def support(gaps):
    blocked = {d + timedelta(days=(4 - d.weekday()) % 7) for d in gaps}
    for start, stop in [
        (date(2024, 1, 5), date(2024, 10, 25)),
        (date(2025, 1, 3), date(2025, 10, 31)),
    ]:
        Fridays = [start + timedelta(weeks=i) for i in range((stop - start).days // 7 + 1)]
        for h in range(1, 5):
            history = season = 0
            for d in Fridays:
                target = d + timedelta(weeks=h)
                if target in blocked or any(
                    d - timedelta(weeks=k) in blocked for k in range(1, 5)
                ):
                    continue
                history += 1
                season += int(target - timedelta(weeks=52) not in blocked)
            yield [start.year, h, len(Fridays), history, season]


if __name__ == "__main__":
    folder = Path(__file__).parent
    with (folder / "gaps.csv").open() as f:
        missing = {date.fromisoformat(r["date"]) for r in csv.DictReader(f)}
    with (folder / "calendar_support.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "issue_year",
                "lead",
                "fridays",
                "complete_target_and_history",
                "also_seasonal_lag",
            ]
        )
        w.writerows(support(missing))
