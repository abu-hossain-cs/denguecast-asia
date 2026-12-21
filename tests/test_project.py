"""Check the proposed design and repository without accessing observations."""

from importlib import import_module
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def read_yaml(relative_path: str) -> dict:
    return yaml.safe_load((ROOT / relative_path).read_text(encoding="utf-8"))


PROJECT = read_yaml("config/project.yaml")


def test_package_can_be_imported():
    for name in ("ingest", "process", "features", "models", "evaluate", "explain", "forecast"):
        assert import_module(f"denguecast.{name}").__name__ == f"denguecast.{name}"


def test_horizons_and_quantiles():
    expected = [0.01, 0.025, *(i / 100 for i in range(5, 100, 5)), 0.975, 0.99]
    assert PROJECT["horizons_weeks"] == [1, 2, 4, 8]
    assert PROJECT["quantiles"] == expected


def test_outbreak_rule_uses_prior_seasons():
    rule = PROJECT["outbreak"]
    assert rule["comparison"] == ">"
    assert rule["reference"] == "historical_mean_plus_sd_multiple"
    assert rule["group_by"] == ["country", "area_id", "epi_week"]
    assert rule["sd_multiple"] == 2
    assert rule["past_seasons_only"] is True


def test_forecast_and_scoring_policy():
    # This verifies settings only. Stage 5 must independently test actual features.
    rule = PROJECT["forecast_date"]
    assert rule["cases_cutoff"] == "as_of_minus_reporting_delay"
    assert rule["climate_cutoff"] == "as_of"
    assert rule["require_available_at_issue"] is True
    assert rule["future_observations"] == "forbidden"
    validation = PROJECT["validation"]
    assert validation["primary_metric"] == "relative_wis"
    assert validation["reference_model"] == "seasonal_naive"
    assert validation["model_selection"] == "validation_only"


def test_held_out_period_defaults_to_locked():
    # This is a configuration check. No data reader exists in Stage 0.
    lock = PROJECT["locked_test"]
    assert lock["status"] == "locked"
    assert lock["allowed_evaluations"] == 1
    if not lock["protocol_approved"]:
        assert lock["start_date"] is None and lock["end_date"] is None
    else:
        assert lock["start_date"] <= lock["end_date"]


@pytest.mark.parametrize(("key", "code"), [("malaysia", "MY"), ("bangladesh", "BD")])
def test_country_config_distinguishes_candidates_from_evidence(key, code):
    config = read_yaml(f"config/{key}.yaml")
    assert config["country_code"] == code
    candidates = config["sources"]
    assert len({s["id"] for s in candidates}) == len(candidates)
    assert {s["kind"] for s in candidates} >= {"cases", "climate", "population"}
    assert all(s["candidate"] and s["status"] for s in candidates)
    if config["reporting_delay_status"] == "UNVERIFIED":
        assert config["reporting_delay_days"] is None
    if config["verification"] == "UNVERIFIED":
        assert config["approved_unit"] is None


def test_site_carries_research_disclaimer():
    disclaimer = (
        "Research tool. Not an official health warning. For official advice follow "
        "the Ministry of Health Malaysia or DGHS Bangladesh."
    )
    assert PROJECT["disclaimer"] == disclaimer
    assert disclaimer in (ROOT / "site/index.qmd").read_text(encoding="utf-8")
