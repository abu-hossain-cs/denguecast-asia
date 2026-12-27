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
