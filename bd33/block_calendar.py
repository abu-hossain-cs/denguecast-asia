"""Only schedule arithmetic. No data, rates, estimated error counts or outcome reader."""

import csv
import sys
from datetime import datetime, time, timedelta

from denguecast.bd32 import BLOCK, DATES, DHAKA


def calendar():
    for k in range(0, len(DATES), BLOCK):
        cutoff = datetime.combine(DATES[k], time(7), tzinfo=DHAKA)
        for lead in range(1, 5):
            n = sum(
                datetime.combine(d + timedelta(days=lead * 7 + 29), time(), tzinfo=DHAKA)
                < cutoff
                for d in DATES[:k]
            )
            yield dict(
                type="SCHEDULE ONLY",
                block=1 + k // BLOCK,
                first_issue=DATES[k].isoformat(),
                last_issue=DATES[k + BLOCK - 1].isoformat(),
                lead=lead,
                max_prior_mature_issues=n,
                possible_rows_at_most=64 * BLOCK if n else 0,
                development_rows="",
                wrong_decisions="",
            )


if __name__ == "__main__":
    rows = list(calendar())
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
