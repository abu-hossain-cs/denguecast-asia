from pathlib import Path

import pytest
import yaml

from denguecast.eligibility import PROJECT
from denguecast.features.asof import Gap, Panel, synthetic_panel
from denguecast.history_support import scenarios, upper_bound

PLAN = yaml.safe_load(PROJECT.read_text(encoding="utf8"))["protocol"]


@pytest.mark.parametrize("lead", [1, 2])
def test_validation_eligibility_does_not_imply_baseline_support(lead):
    a = upper_bound(2020, 2023, lead, 8, PLAN)
    assert a["matching_target_months_per_division"] == 12
    assert a["max_pooled_errors"] == 0 and a["fewer_than_30_even_at_maximum"]
    assert upper_bound(2020, 2024, lead, 8, PLAN)["max_pooled_errors"] == 56
    assert upper_bound(2019, 2023, lead, 8, PLAN)["max_pooled_errors"] == 56
    assert upper_bound(2019, 2023, lead, 4, PLAN)["max_pooled_errors"] == 28
    assert upper_bound(2019, 2023, lead, 4, PLAN)["fewer_than_30_even_at_maximum"]
    assert upper_bound(2022, 2024, lead, 8, PLAN)["matching_target_months_per_division"] == 0


@pytest.mark.parametrize("start", [2018, 2019, 2020, 2022])
def test_calendar_ceiling_against_a_shortened_synthetic_panel(start):
    panel = synthetic_panel("BD", "month", "SYN-BD-0")
    panel = Panel(
        "BD",
        panel.area,
        "month",
        [r for r in panel.entries if r.end.year >= start],
        panel.delay,
    )
    for year in PLAN["validation_years"]:
        for lead in (1, 2):
            total = 0
            for i, entry in enumerate(panel.entries):
                if entry.end > PLAN["training_windows"][year]["target_cap"]:
                    break
                try:
                    panel.snapshot(i, lead)
                except Gap:
                    continue
                total += 1
            assert total == upper_bound(start, year, lead, 1, PLAN)["max_pooled_errors"]


def test_scenario_report_and_validation_boundaries():
    path = Path(__file__).resolve().parents[1] / "docs/evidence/bangladesh_calendar.csv"
    assert scenarios() == path.read_text(encoding="utf8")
    for year in (2025, 2026, 2027):
        with pytest.raises(ValueError):
            upper_bound(2019, year, 1, 8, PLAN)
