from dataclasses import replace
from datetime import date

import pytest

from denguecast.features.asof import (
    Gap,
    Panel,
    assemble,
    eligible_weather,
    fictional,
    synthetic_panel,
)
from denguecast.origins import DAY


def demo():
    return synthetic_panel("MY", "week", "SYN-MY-0")


def test_invariance_to_future_revisions_and_weather():
    p = demo()
    i = len(p.entries) - 10
    before = p.snapshot(i, 4)
    edited = []
    for e in p.entries:
        versions = tuple((d, v if d <= before["issue"] else 999999) for d, v in e.versions)
        weather = e.weather if e.published <= before["issue"] else (9999,) * 5
        edited.append(replace(e, versions=versions, weather=weather))
    after = Panel("MY", p.area, "week", edited, p.delay).snapshot(i, 4)
    assert before == after
    assert before["case_age"] >= p.delay and before["weather_age"] >= 7
    assert before["rain_g1"] == pytest.approx(sum(before[f"rain_lag{k}"] for k in range(1, 5)))
    assert before["case_end"] < before["issue"] < before["end"]


def test_interior_holes_and_delay():
    p = demo()
    i = len(p.entries) - 6
    row = p.snapshot(i, 2)
    assert p.snapshot(i, 2, extra=2)["case_end"] == row["case_end"] - 14 * DAY
    j = p.ends.index(row["case_end"]) - 2
    e = p.entries[j]
    p.entries[j] = replace(e, versions=((e.end, None),))
    with pytest.raises(Gap):
        p.snapshot(i, 2)
    p.entries[j] = replace(e, published=row["issue"] + DAY)
    with pytest.raises(Gap):
        p.snapshot(i, 2)


def test_calendar_slots_maturity_and_exclusions():
    p = demo()
    i = next(i for i, e in enumerate(p.entries) if e.end.year == 2022 and e.slot == 53)
    with pytest.raises(Gap):
        p.snapshot(i, 1)
    q = synthetic_panel("BD", "month", "SYN-BD-1")
    j = q.ends.index(date(2024, 2, 29))
    snap = q.snapshot(j, 2)
    assert snap["issue"] == date(2023, 12, 31)
    assert snap["rain_g2"] == snap["rain_lag2"]
    assert snap["history_n"] == 14
    assert q.snapshot(j, 2, exclude=(2020, 2021))["history_n"] == 12
    with pytest.raises(Gap):
        q.snapshot(q.ends.index(date(2022, 2, 28)), 1, exclude=(2020, 2021))
    df, _ = assemble("BD", "month", 2, areas=1)
    row = df[df.end == q.ends[j]].iloc[0]
    assert row.y == q.entries[j].versions[1][1]
    with pytest.raises(PermissionError):
        fictional(df.assign(dataset="external"))
    with pytest.raises(PermissionError):
        fictional(df.assign(end=date(2026, 1, 1)))


def test_release_evidence_and_future_population():
    d = date(2022, 1, 1)
    assert eligible_weather(d, None, proof=True) is None
    assert eligible_weather(d, d, proof=False) is None
    assert eligible_weather(d, d + 5 * DAY, proof=True) == d + 7 * DAY
    assert eligible_weather(d, d + 80 * DAY, proof=True) == d + 81 * DAY
    p = demo()
    p.entries[-1] = replace(p.entries[-1], pop_date=p.ends[-1])
    with pytest.raises(Gap):
        p.snapshot(len(p.ends) - 1, 2)
