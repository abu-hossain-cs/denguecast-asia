"""Eligibility depends on evidence and calendar support, never observed case values."""

from datetime import date, timedelta

import pytest
import yaml

from denguecast import eligibility as gate
from denguecast.origins import month_end

SETTINGS = yaml.safe_load(gate.PROJECT.read_text(encoding="utf-8"))


def test_actual_country_registers_are_closed():
    assert SETTINGS["data_gate"]["modelling_authorised"] is False
    assert SETTINGS["data_gate"]["stage_4_scope"] == ["acquisition", "checks", "pipeline_code"]
    with pytest.raises(gate.FittingBlocked):
        gate.require_fitting_clearance()
    for name in gate.COUNTRIES.values():
        path = gate.PROJECT.with_name(name + ".yaml")
        country = yaml.safe_load(path.read_text(encoding="utf-8"))
        for field in gate.FIELDS:
            assert country["data_gate"][field] == {"status": "UNVERIFIED", "evidence": None}


@pytest.fixture
def synthetic_scope(tmp_path, monkeypatch):
    project = {
        "protocol": {**SETTINGS["protocol"], "stage": 7},
        "data_gate": {
            "modelling_authorised": True,
            "participating_countries": ["MY", "BD"],
            "malaysia_only_decision": None,
        },
    }
    docs = {"project": project}
    for code, name in gate.COUNTRIES.items():
        docs[name] = dict(
            country_code=code,
            verification="VERIFIED",
            unit_decision={"modelling_authorised": True},
            reporting_delay_status="VERIFIED",
            reporting_delay_days=1,
            data_gate={
                field: {"status": "VERIFIED", "evidence": "synthetic-record"}
                for field in gate.FIELDS
            },
        )
    monkeypatch.setattr(gate, "PROJECT", tmp_path / "project.yaml")

    def check():
        for name, doc in docs.items():
            (tmp_path / (name + ".yaml")).write_text(yaml.safe_dump(doc))
        gate.require_fitting_clearance()

    return docs, check


@pytest.mark.parametrize("name", ["bangladesh", "malaysia"])
@pytest.mark.parametrize("field", gate.FIELDS)
def test_every_condition_needs_status_and_evidence(name, field, synthetic_scope):
    docs, check = synthetic_scope
    check()
    entry = docs[name]["data_gate"][field]
    for key, blocked in (("evidence", None), ("evidence", "UNVERIFIED"), ("status", "PENDING")):
        saved = entry[key]
        entry[key] = blocked
        with pytest.raises(gate.FittingBlocked, match=field):
            check()
        entry[key] = saved
    del docs[name]["data_gate"][field]
    with pytest.raises(gate.FittingBlocked):
        check()


def test_stage_four_never_fits_even_with_every_approval(synthetic_scope):
    docs, check = synthetic_scope
    docs["project"]["protocol"]["stage"] = 4
    with pytest.raises(gate.FittingBlocked, match="Stage 4"):
        check()


def test_unverified_delay_and_undocumented_fallback_block(synthetic_scope):
    docs, check = synthetic_scope
    docs["bangladesh"]["reporting_delay_days"] = None
    with pytest.raises(gate.FittingBlocked):
        check()
    docs["bangladesh"]["reporting_delay_basis"] = "record_vintages"
    check()
    docs["project"]["data_gate"]["participating_countries"] = ["MY"]
    with pytest.raises(gate.FittingBlocked):
        check()
    docs["project"]["data_gate"]["malaysia_only_decision"] = "synthetic-decision"
    docs["malaysia"]["data_gate"]["source"]["status"] = "PENDING"
    with pytest.raises(gate.FittingBlocked):
        check()


def test_two_bangladesh_history_scenarios():
    assert SETTINGS["protocol"]["minimum_prior_seasons"] == gate.MINIMUM_PRIOR_SEASONS == 3
    for start, counts in [(2020, [3, 4, 5, 6, 7]), (2022, [1, 2, 3, 4, 5])]:
        # Hypothetical availability, never evidence of any particular observation.
        years = range(start, 2028)
        assert [len(gate.prior_seasons(y, years)) for y in range(2023, 2028)] == counts
        assert [gate.meets_history_rule(y, years) for y in range(2023, 2028)] == [
            n >= 3 for n in counts
        ]
    assert not gate.meets_history_rule(2024, [2022, 2022, 2023, 2024, 2025])
    errors = {
        (y, h, b): 30
        for y in (2023, 2024)
        for h in (1, 2)
        for b in ("seasonal", "persistence", "historical")
    }
    assert gate.bangladesh_scope([2023, 2024], usable=True) == "exploratory"
    assert (
        gate.bangladesh_scope([2023, 2024], usable=True, training_errors=errors)
        == "conditional_transfer"
    )
    for key in errors:
        partial = {**errors, key: 29}
        assert (
            gate.bangladesh_scope([2023, 2024], usable=True, training_errors=partial)
            == "exploratory"
        )
    for available in ([], [2024, 2025], [2023], [2025, 2026]):
        assert (
            gate.bangladesh_scope(available, usable=True, training_errors=errors)
            == "exploratory"
        )
    assert gate.bangladesh_scope([], usable=False) == "malaysia_only"


def test_block_rules_require_two_separate_validation_folds():
    support = gate.supports_block_interval
    months = [month_end(y, m) for y in (2023, 2024) for m in range(1, 13)]
    assert support("validation", "month", months, SETTINGS)
    assert not support("validation", "month", months[:12] * 4, SETTINGS)
    assert not support("validation", "month", months[:-3], SETTINGS)
    assert not support("recalibration", "month", months, SETTINGS)
    assert not support("locked_test", "month", months, SETTINGS)
    assert SETTINGS["protocol"]["bootstrap"]["draws"] == 2000
    weeks = [date(2026, 1, 3) + timedelta(weeks=i) for i in range(52)]
    assert support("locked_test", "week", weeks[:40], SETTINGS)
    assert not support("locked_test", "week", weeks[:39], SETTINGS)
    assert not support("locked_test", "week", weeks[:19] + weeks[20:41], SETTINGS)
    future = [month_end(2027, m) for m in range(1, 13)]
    assert support("prospective", "month", future, SETTINGS)
    assert not support("prospective", "month", future[:9], SETTINGS)
