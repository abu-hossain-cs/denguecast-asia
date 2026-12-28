import numpy as np
import pandas as pd
import pytest

from denguecast.evaluate.transfer import apply_map, compare, overlap
from denguecast.explain.analysis import examples, probability_shap, stability
from denguecast.features.asof import assemble


def test_fixed_threshold_additivity():
    bg = pd.DataFrame({"case1": [0.0, 1.0, 2.0], "rain_g1": [0.5, 1.0, 2.0]})
    target = pd.Series({"case1": 4.0, "rain_g1": 2.0})

    def predict(x):
        return np.tile(x.sum(axis=1).to_numpy()[:, None], (1, 23))

    d = probability_shap(bg, target, predict, 5)
    assert d["probability"] == 1
    assert sum(d["contributions"].values()) == pytest.approx(1 - d["base"])
    assert set(d["contributions"]) == {"History", "Precipitation"}


def test_comparable_transfers_and_ties():
    x = pd.DataFrame({"t": [1.0, 2.0, 3.0]})
    assert overlap(x, x + 2) == {"t": 2 / 3}
    assert np.all(apply_map(np.array([-4, 2]), (0, 1)) == np.array([0, 2]))
    with pytest.raises(ValueError):
        apply_map(x, None)
    df, _ = assemble("MY", "month", 1, areas=2)
    with pytest.raises(ValueError, match="Shared training"):
        compare(df, df)
    a = pd.Series([1, 1, 3, 4, 5, 6])
    assert stability(a, a)["ties"]
    assert "suppressed" in stability(a * 0, a)
    independent = df.iloc[:6].copy().assign(p=0.5, threshold=1, y=2)
    ex = dict(examples(independent))
    assert len(ex["true"]) == 3 and ex["true"].end.is_monotonic_increasing
    assert not len(ex["false"]) and not len(ex["miss"])


def test_synthetic_receipt_rejects_invalid_banks(tmp_path):
    from denguecast.evaluate.receipt import check_matrix, fixture

    q = np.ones((1, 23))
    check_matrix(q, 1)
    for value in [np.nan, -1, 2]:
        q[0, 5] = value
        with pytest.raises(ValueError):
            check_matrix(q, 1)
    path = tmp_path / "missing-label.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="Unmarked"):
        fixture(path)


def test_model_identity_cannot_be_checked_by_quantile_order_alone():
    from denguecast.evaluate.bank_audit import check_composition, search_again
    from denguecast.models.experiment import SPECS

    winners = {n: n + "_0" for n in SPECS}
    candidates = {tag: np.full((1, 23), float(i + 1)) for i, tag in enumerate(winners.values())}
    selected = {name: candidates[tag].copy() for name, tag in winners.items()}
    for name in ("lgb", "glm"):
        selected["matched_dry_" + name] = selected["dry_" + name].copy()
    selected["ensemble"] = (selected["lgb"] + selected["dlnm"] + selected["glm"]) / 3
    check_composition(candidates, selected, winners)
    for name in ("lgb", "matched_dry_glm", "ensemble"):
        with pytest.raises(ValueError):
            check_composition(candidates, {**selected, name: selected[name] + 1}, winners)
    with pytest.raises(ValueError, match="family"):
        check_composition(candidates, selected, {**winners, "glm": "dlnm_0"})
    with pytest.raises(ValueError, match="exactly two"):
        search_again({2023: None, 2024: None, 2025: None}, {})


def test_alert_example_rules_cover_three_outcomes_and_exact_threshold_ties():
    forecasts = pd.DataFrame(
        {
            "area": ["SYN-X"] * 11,
            "end": range(11),
            "issue": range(-1, 10),
            "threshold": [2] * 11,
            "y": [3, 3, 3, 3, 2, 2, 1, 1, 3, 3, 3],
            "p": [0.5, 0.99, 0.7, 0.99, 0.99, 0.5, 0.94, 0.1, 0.1, 0.2, 0.05],
        }
    )
    classes = dict(examples(forecasts))
    assert classes["true"].end.tolist() == [1, 3, 2]
    assert classes["false"].end.tolist() == [4, 6, 5]
    assert classes["miss"].end.tolist() == [10, 8, 9]
