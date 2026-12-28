"""Fictional predictor/label boundaries. Later years appear as schedule metadata only."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from denguecast.evaluate.secondary import LEADS, compare
from denguecast.features.asof import Gap, synthetic_panel
from denguecast.origins import DAY, origins
from denguecast.vintages import DESCRIPTION, Final, label, predictor, provenance

ROOT = Path(__file__).resolve().parents[1]
D = date(2023, 12, 31)
T = date(2024, 3, 31)
F = Final(13, "synthetic final", "synthetic agency rule", "fixture lacks vintages")


@pytest.mark.parametrize(
    ("kind", "delay", "floor"),
    [("weather", None, 7), ("weather", 2, 7), ("weather", 10, 10), ("cases", 11, 11)],
)
def test_delay_floors_and_dated_precedence(kind, delay, floor):
    def use(day, versions=()):
        return predictor(kind, D, versions, D + day * DAY, target=T, agency_days=delay, final=F)

    assert use(floor - 1) is None
    assert use(floor - 1, [(D, 4)]) is None
    a = use(floor)
    assert a.effective == D + floor * DAY and a.value == 13 and a.reporting == DESCRIPTION
    assert use(floor, [(D + 20 * DAY, 9)]) is None
    versions = [(D + 20 * DAY, 9), (D + DAY, 0), (D + 15 * DAY, 4)]
    assert use(floor, versions).value == 0
    assert use(19, versions).value == 4
    assert use(20, versions).value == 9
    assert use(20, [(D, None)]).value is None
    assert use(20, versions).evidence is None


@pytest.mark.parametrize("field", ["delay_record", "absence_record", "source"])
def test_no_fixed_rule_without_documentation(field):
    f = replace(F, **{field: "pending"})
    for kind in ["weather", "cases"]:
        assert predictor(kind, D, (), T - DAY, target=T, agency_days=8, final=f) is None
    assert predictor("cases", D, (), T - DAY, target=T, final=F) is None


def test_label_cutoff_latest_in_window_and_suppression():
    m = D + 90 * DAY

    def choose(versions, cut=m):
        return label(D, versions, cut, target=T, agency_final=F)

    assert choose([], m - DAY) is None
    assert choose([(m, 9)], m - DAY) is None
    assert choose([(m, 9), (D, 1), (m + DAY, 7)], m + 20 * DAY).value == 9
    assert choose([(D, None)]).value is None
    assert choose([(m + DAY, 19)]).value == 13
    assert choose([]).effective == m and choose([]).reporting == DESCRIPTION
    assert label(D, (), m, target=T) is None
    assert label(D, (), m, target=T, agency_final=replace(F, source="")) is None
    with pytest.raises(ValueError):
        choose([(D, 1), (D, 2)])


def test_late_version_does_not_become_a_lag_via_label_path():
    versions = [(D + 91 * DAY, 17)]
    assert label(D, versions, D + 90 * DAY, target=T, agency_final=F).value == 13
    assert predictor("cases", D, versions, T - DAY, target=T, agency_days=9, final=F) is None


def test_early_prospective_issue_forbids_every_fallback():
    # Only fictional 2023 inputs. Evaluate a date-policy decision, never issue predictions.
    target = date(2027, 1, 2)
    issue = date(2026, 11, 7)
    for kind in ["cases", "weather"]:
        assert predictor(kind, D, (), issue, target=target, agency_days=7, final=F) is None
        assert predictor(kind, D, [(D, 8)], issue, target=target, agency_days=7).value == 8
    assert label(D, (), issue, target=target, agency_final=F) is None
    assert label(D, [(D, 8)], issue, target=target, agency_final=F).value == 8


def test_synthetic_snapshot_mixed_sources_and_provenance():
    p = synthetic_panel("MY", "week", "SYN-A")
    i = p.ends.index(date(2024, 4, 6))
    ref = p.snapshot(i, 1)
    pos = p.ends.index(ref["case_end"])
    e = p.entries[pos]
    p.entries[pos] = replace(
        e,
        versions=(),
        published=None,
        final_cases=F,
        final_weather=replace(F, value=(17, 12, 22, 8, 60)),
    )
    trace = {}
    row = p.snapshot(i, 1, audit=trace)
    assert row["persistence"] == 13 and row["temp_lag0"] == 17
    assert provenance(trace)["report_as"] == DESCRIPTION
    assert provenance(trace)["counts"]["cases"]["fixed-delay"] == 1
    assert sum(r.reporting == DESCRIPTION for r in trace.values()) == 2
    assert all(r.effective <= ref["issue"] for r in trace.values())
    assert p.snapshot(i, 1, extra=1)["case_end"] == e.end - 7 * DAY
    assert p.snapshot(i, 1, extra=2)["case_end"] == e.end - 14 * DAY
    p.entries[pos] = replace(
        p.entries[pos],
        weather_versions=((e.end + DAY, (5, 3, 8, 1, 64)), (ref["issue"] + DAY, (77,) * 5)),
    )
    assert p.snapshot(i, 1)["temp_lag0"] == 5
    p.entries[pos] = replace(e, versions=((ref["issue"] + DAY, 9),), final_cases=F)
    assert p.snapshot(i, 1, extra=1)["case_end"] == e.end - 14 * DAY
    with pytest.raises(ValueError):
        p.snapshot(i, 1, extra=-1)
    p.entries[pos - 2] = replace(p.entries[pos - 2], versions=(), final_cases=None)
    with pytest.raises(Gap):
        p.snapshot(i, 1)


@pytest.mark.parametrize(
    ("key", "bad"),
    [
        ("weather_min_local_days", 6),
        ("prospective_dated_only", False),
        ("extra_case_periods", [1]),
        ("case_delay", "guess"),
    ],
)
def test_calendar_forbids_policy_drift(key, bad):
    settings = yaml.safe_load((ROOT / "config/project.yaml").read_text())
    settings["protocol"]["availability"][key] = bad
    with pytest.raises(ValueError):
        list(origins(settings))


def _losses():
    rows = []
    for year in (2023, 2024):
        for k in range(52):
            end = date(year, 1, 7 if year == 2023 else 6) + 7 * k * DAY
            for lead in LEADS:
                weight = (k + 1) * lead
                rows.append(
                    dict(
                        country="MY",
                        unit="week",
                        area="SYN-A",
                        lead=lead,
                        end=end,
                        y=3,
                        candidate=weight * lead,
                        reference=weight,
                    )
                )
    return pd.DataFrame(rows)


def test_ratio_of_means_then_equal_weighting_with_shared_draws():
    data = _losses()
    data.loc[0, "candidate"] = 99999
    obj = compare(data.iloc[[0, *range(2, len(data))]])
    assert obj["common_state_weeks"] == 103 and obj["excluded_lead_rows"] == 3
    assert obj["summary"]["relative"] == np.mean(LEADS)
    assert obj["summary"]["interval"] == [np.mean(LEADS)] * 2
    assert set(obj["leads"]) == set(LEADS)
    # Nonproportional losses distinguish ratio of sums from mean of pointwise ratios.
    data.loc[0, "candidate"] = 8
    pair = compare(data)["leads"][1]["folds"][2023]
    assert pair["relative"] == pytest.approx(1 + 7 / sum(range(1, 53)))


def test_comparison_rejects_misalignment_and_suppresses_undefined_ratio():
    data = _losses()
    for wrong in [
        data[data.lead != 4],
        data.assign(country="BD"),
        pd.concat([data, data.iloc[:1]]),
    ]:
        with pytest.raises(ValueError):
            compare(wrong)
    data.loc[0, "y"] = 8
    with pytest.raises(ValueError):
        compare(data)
    result = compare(_losses().assign(reference=0))["summary"]
    assert result["relative"] is None and result["suppressed"] == "zero reference"


def test_authorised_text_and_site_scope():
    for path in (
        "docs/PROTOCOL.md",
        "docs/OSF_REGISTRATION.md",
        "paper/sections/01_introduction.md",
        "paper/sections/04_methods.md",
        "paper/sections/limitations.md",
        "site/demo/app.js",
    ):
        assert DESCRIPTION in (ROOT / path).read_text(encoding="utf8")
    assert {
        p.name for p in (ROOT / "site/demo").iterdir() if not p.name.startswith(".git")
    } == {"index.html", "style.css", "latest.json", "app.js", ".nojekyll"}


def test_label_keeps_vintage_date_distinct_from_maturity():
    version = label(D, [(D + DAY, 0)], T, target=T, agency_final=F)
    assert version.vintage == D + DAY and version.effective == D + 90 * DAY
    assert label(D, (), T, target=T, agency_final=F).vintage is None


def test_current_review_fingerprints():
    import hashlib

    names = set()
    for line in (ROOT / "docs/FINGERPRINTS.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
        names.add(name)
    assert {
        "docs/PROTOCOL.pdf",
        "docs/forecast_origins.csv",
        "docs/PROTOCOL.md",
        "docs/OSF_REGISTRATION.md",
        "paper/Manuscript.pdf",
        "site/demo/latest.json",
    } <= names
