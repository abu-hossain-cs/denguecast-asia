import numpy as np
import pandas as pd
import pytest

from denguecast.evaluate.rolling import choose, folds, reference, rolling
from denguecast.evaluate.scores import (
    Q,
    alert_metrics,
    blocks,
    episodes,
    exceed,
    paired,
    repair,
    wis,
)
from denguecast.features.asof import assemble
from denguecast.origins import DAY, month_end


def test_wis_hand_values():
    v = np.array([Q * 100])
    assert wis([50], v)["wis"][0] == pytest.approx(
        sum(a * (100 - 200 * a) for a in Q[:11]) / 11.5
    )
    assert wis([7], np.full((1, 23), 10))["wis"][0] == 3
    s = wis([5], v)
    assert s["coverage90"][0] and not s["coverage50"][0]
    assert s["width50"][0] == 50 and s["under"][0] == 0
    assert repair(v[:, ::-1])[1].all()
    with pytest.raises(ValueError):
        wis([1], v[:, ::-1])


def test_plateaus_and_empty_denominators():
    flat = np.full((2, 23), 3)
    assert list(exceed(flat, [3, 2])) == [0, 1]
    assert exceed(np.array([Q * 100]), [45])[0] == pytest.approx(0.55)
    prob = alert_metrics([1, 2], [1, 1], [0.5, 0.8])
    assert prob["fpr"] == 1 and prob["false_alert_share"] == 0.5
    assert prob["brier"] == pytest.approx(0.145)
    assert alert_metrics([1], [1], [0])["sensitivity"] is None


def test_paired_and_missing_episode_breaks():
    dates = [month_end(y, m) for y in (2023, 2024) for m in range(1, 13)]
    x = blocks(dates, "month", draws=30)
    assert (x[:, :12] < 12).all() and (x[:, 12:] >= 12).all()
    g = pd.DataFrame({"end": dates, "candidate": np.arange(24), "reference": 2 * np.arange(24)})
    assert paired(g, "month")["relative"] == [0.5, 0.5]
    with pytest.raises(ValueError):
        blocks(dates, "month", years=(2025,))
    df = pd.DataFrame(
        [
            dict(
                area="SYN-A",
                end=dates[i],
                issue=dates[i].replace(day=1) - DAY,
                lead=1,
                p=0.7 if i == 0 else 0.1,
                y=2,
                threshold=1,
                unit="month",
            )
            for i in (0, 1, 3)
        ]
    )
    assert episodes(df) == dict(episodes=2, missed=1, descriptive=True, median_advance_days=1)


def test_rolling_cap_ref_and_validation_only_selection():
    df, _ = assemble("MY", "month", 1, areas=2)
    for fold in folds(df):
        assert fold.train.end.max() == month_end(fold.year - 1, 7)
        with pytest.raises(ValueError):
            reference(fold.train[:12], fold.held, "seasonal")

    def compare(train, x, year):
        assert "y" not in x
        return {n: reference(train, x, "seasonal") for n in ("dlnm", "lgb", "ensemble")}

    bank = rolling(df, compare)
    assert choose(bank) == "seasonal"
    bank[2025] = None
    assert choose(bank) == "seasonal"
    with pytest.raises(ValueError):
        list(folds(df.assign(mature=df.end)))


def test_exact_ties_and_malformed_pairs():
    from datetime import date

    q = np.ones((1, 23))
    bank = {
        year: (
            pd.DataFrame({"end": [date(year, 1, 31)], "y": [1]}),
            {"seasonal": q * 5, "dlnm": q * 3, "lgb": q, "ensemble": q},
        )
        for year in (2023, 2024)
    }
    assert choose(bank) == "ensemble"
    for _, records in bank.values():
        records["dlnm"] = q
    assert choose(bank) == "dlnm"
    for y in ([np.nan], [], [1, 2], [-1]):
        with pytest.raises(ValueError):
            alert_metrics(y, [2], [0.8])


def test_joint_draws_weight_lead_ratios_equally():
    from datetime import date

    from denguecast.evaluate.scores import weekly_summary

    rows = pd.DataFrame(
        [
            dict(
                area="SYN-MY-1",
                country="MY",
                unit="week",
                lead=h,
                end=start + 7 * i * DAY,
                reference=h * (1 + i),
                candidate=h * h * (1 + i),
            )
            for h in (1, 2, 4, 8)
            for start in (date(2023, 1, 7), date(2024, 1, 6))
            for i in range(52)
        ]
    )
    out = weekly_summary(rows, draws=20)
    assert out["relative"] == 3.75 and out["interval"] == [3.75, 3.75]
    assert "suppressed" in weekly_summary(rows.iloc[1:])
    with pytest.raises(ValueError):
        weekly_summary(rows[rows.lead < 8])


def test_synthetic_bank_rejects_unknown_year_before_io(tmp_path):
    from denguecast.models.experiment import collect

    with pytest.raises(PermissionError):
        collect(tmp_path, ("MY", "week", 4), 2026)
    folder = tmp_path / "MY-week-4"
    folder.mkdir()
    (folder / "audit.json").write_text("{}")
    with pytest.raises(PermissionError):
        collect(tmp_path, ("MY", "week", 4), 2023)
