"""All new executable checks use invented values. No access to a release bundle."""

import io
from datetime import date

import numpy as np
import pandas as pd
import pytest

from denguecast import bd31 as v
from denguecast import bd31_audit as a
from denguecast.evaluate.scores import wis


def test_prefix_stops_without_lookahead():
    intended = b"date,region,test\n2025-12-31,FAKE,x\n"
    stream = io.BytesIO(intended + b"2026-01-01,FAKE,\xff")
    end = date(2025, 12, 31)
    assert a.bounded_prefix(stream, end, end, 1) == intended
    assert stream.tell() == len(intended)
    with pytest.raises(ValueError):
        a.bounded_prefix(stream, end, date(2026, 1, 1), 1)


def test_unexpected_date_fails_before_values():
    raw = b"date,region,test\n2026-01-01,"
    f = io.BytesIO(raw + b"FAKE,\xff")
    with pytest.raises(ValueError):
        a.bounded_prefix(f)
    assert f.tell() == len(raw)


def test_city_sum_requires_both():
    df = pd.DataFrame(
        {"date": pd.to_datetime(["2022-01-01"] * 2), "region": ["Dhaka", "Dhaka City"]}
    )
    for c in ("new_total_24h", "cum_admitted", "currently_admitted"):
        df[c] = [2.0, 3.0]
    d, _, _ = a.panels(df)
    assert d.shape == (1, 1) and d.iloc[0, 0] == 5
    df.loc[1, "new_total_24h"] = np.nan
    assert np.isnan(a.panels(df)[0].iloc[0, 0])


def test_calendar_does_not_compress():
    w = pd.DataFrame(
        {"SYN": np.arange(208)}, index=pd.date_range("2022-01-07", periods=208, freq="W-FRI")
    )
    y, past, season = a.grid(w, 2025, 4)
    assert len(y) == 44 and y.iloc[0, 0] == w.loc["2025-01-31", "SYN"]
    assert season.iloc[0, 0]
    changed = w.copy()
    changed.loc["2025-01-03":] = 999
    assert a.grid(changed, 2025, 4)[1].iloc[0, 0] == past.iloc[0, 0]
    changed.loc["2024-12-27"] = np.nan
    assert np.isnan(a.grid(changed, 2025, 4)[1].iloc[0, 0])
    with pytest.raises(ValueError):
        a.grid(w.iloc[1:].drop(w.index[3]), 2025, 1)
    with pytest.raises(ValueError):
        a.grid(w, 2026, 1)


def test_calendar_event_counts():
    w = pd.DataFrame(
        {"SYN": np.zeros(208)}, index=pd.date_range("2022-01-07", periods=208, freq="W-FRI")
    )
    w.loc["2025-01-10", :] = 4
    w.loc["2025-01-17", :] = 5
    w.loc["2025-01-24", :] = 10
    table = a.make_table(w, pd.Series([True], index=["SYN"]))
    assert len(table) == 24
    one = table[(table.window == 2025) & (table.lead == 1)].set_index("definition")
    assert one.loc["P75", "events"] == 2
    assert one.loc["Surge", "events"] == 1
    assert one.loc["P75", "non_events"] == 42
    assert table[table.window == 2024].grade_ceiling.isna().all()


def test_zeros_and_resets():
    d = pd.DataFrame({"SYN": 0.0}, index=pd.date_range("2022-12-23", periods=22))
    c = d + 12
    c.loc["2023-01-01":] = 18
    active = d + 1
    z = a.zero_checks(d, c, active)
    assert z["zero"].sum().iloc[0] == 3 and z["any_current"].sum().iloc[0] == 3
    assert not z["any_daily_rise"].any().any()
    assert not z["net_rise"].any().any()
    c.loc["2023-01-11":] = 20
    d.loc["2022-12-25"] = np.nan
    z = a.zero_checks(d, c, active)
    assert z["zero"].sum().iloc[0] == 2
    assert z["any_daily_rise"].sum().iloc[0] == 1
    assert z["net_rise"].sum().iloc[0] == 1


def test_cut_and_ties():
    assert v.fixed_cut([0] * 101) == 4
    assert v.fixed_cut(range(101)) == 75
    assert v.fixed_cut(range(101), 90) == 90
    with pytest.raises(ValueError):
        v.fixed_cut(range(51))
    with pytest.raises(ValueError):
        v.fixed_cut([np.nan] * 101)
    assert np.array_equal(v.surge_cut([[0] * 4, [8] * 4, [8, 8, 8, 9]]), [9, 11, 12])
    with pytest.raises(ValueError):
        v.surge_cut([2, 4, 3])


def test_log_quantiles_not_log_score():
    y = np.array([0, 19])
    q = np.stack([np.arange(23), np.arange(23) * 25])
    out = v.score(y, q, 4)
    assert np.allclose(out["log_wis"], wis(np.log1p(y), np.log1p(q))["wis"])
    assert np.allclose(out["raw_wis"], wis(y, q)["wis"])
    assert not np.allclose(out["log_wis"], np.log1p(out["raw_wis"]))
    assert np.array_equal(v.score([4, 5], np.repeat([[4], [5]], 23, axis=1), 4)["prob"], [0, 1])


@pytest.mark.parametrize("name,val", [("persistence", 4), ("mean4", 2.5), ("seasonal", 9)])
def test_centres_on_raw_scale_and_log_residuals(name, val):
    y = v.benchmark_centre(name, [4, 3, 2, 1], 9)
    assert y == val
    q = v.benchmark(y, [9] * 30, [4] * 30)
    assert np.allclose(q, (1 + val) * 2 - 1)
    with pytest.raises(ValueError):
        v.benchmark(y, [5] * 29, [4] * 29)


def test_dependence_and_interval_suppression():
    with pytest.raises(ValueError):
        v.block_indices(44, length=12)
    ix = v.block_indices(44, 500)
    assert np.all(np.diff(ix[:, :8], axis=1) % 44 == 1)
    assert np.array_equal(ix, v.block_indices(44, 500))
    y = np.arange(44) % 2
    alert = np.arange(44) % 3 == 0
    out = v.alert_intervals(y, alert, ix)
    assert out["false_share"]["den"] == alert.sum()
    assert out["false_positive_rate"]["den"] == 22
    assert out["sensitivity"]["wilson"][0] < out["sensitivity"]["value"]
    assert out["sensitivity"]["block"] is not None
    assert v.alert_intervals(y, np.zeros_like(y), ix)["false_share"]["value"] is None
    assert v.alert_intervals(y, y, ix)["sensitivity"]["block"] is None


def test_equal_district_lead_weights_missing_pairs():
    a = np.ones((44, 2, 4))
    a[:, 1, :] = 3
    a[:10, 1, :] = np.nan
    b = np.full_like(a, 4.0)
    out = v.paired(a, b, v.block_indices(44, 100))
    assert out["ratio"] == pytest.approx(0.5)
    assert out["difference"] == pytest.approx(-2)
    assert out["interval"] is None
    assert np.all(out["paired"][1] == 34)


def test_weather_decision():
    ix = v.block_indices(44, 300)
    y = np.ones((44, 4, 4))
    better = y * 0.8 + np.arange(44)[:, None, None] / 1000
    bs = y * 0.1
    assert v.choose_weather(better, y, bs, bs, ix)
    assert not v.choose_weather(better, y, bs + 0.01, bs, ix)
    assert not v.choose_weather(better, y * 0, bs, bs, ix)
    assert not v.choose_weather(0.95 * y, y, bs, bs, ix)
    bad = better.copy()
    bad[:5, :, 2] = np.nan
    assert not v.choose_weather(bad, y, bs, bs, ix)


@pytest.mark.parametrize(
    "events,n,expected",
    [
        (8, 25, "A"),
        (7, 33, "withhold"),
        (26, 33, "withhold"),
        (8, 24, "withhold"),
        (25, 33, "A"),
    ],
)
def test_candidate_support(events, n, expected):
    y = (np.arange(n) < events).astype(float)
    assert v.grade_diagnostic(y, y, np.ones(n)).item() == expected
    assert v.grade_diagnostic(y, y, np.ones(n), volume=False).item() == "withhold"


def test_candidate_b_and_no_call():
    y = (np.arange(33) < 8).astype(float)
    p = np.where(np.arange(33) < 5, 0.65, 0.12)
    assert v.grade_diagnostic(y, p, np.ones(33)).item() == "B"
    assert v.grade_diagnostic(y, p * 0, np.ones(33)).item() == "withhold"


def test_partial_pool_avoids_self_and_missing():
    r = v.pooled_rate([1, 3, 0], [1, 10, 0])
    assert r[0] == pytest.approx((1 + 8 * 3.5 / 11) / 9)
    assert np.isnan(r[1]) and np.isnan(r[2])
    with pytest.raises(ValueError):
        v.pooled_rate([9], [5])


def test_reliability_uses_only_known_pairs_and_abstains():
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    dates = [date(2025, 1, 3) + timedelta(weeks=i) for i in range(44)]
    x = np.tile(np.arange(44)[:, None] % 4 == 0, (1, 4)).astype(float)
    x[-16:, 1] = np.nan
    d = v.reliability(x, x, dates, 4, volume=[True, True, True, False])
    assert d["strict"].tolist() == [True, False, True, False]
    assert d["n"].tolist() == [44, 28, 44, 44]
    cutoff = datetime(2026, 1, 2, 7, tzinfo=ZoneInfo("Asia/Dhaka"))
    release = np.full_like(x, cutoff - timedelta(hours=1), dtype=object)
    release[:, 2] = cutoff
    d = v.reliability(x, x, dates, 1, volume=[True] * 4, released=release)
    assert not d["retain"][2] and np.isnan(d["error"][2]) and np.isnan(d["peer_error"][2])
    with pytest.raises(ValueError):
        v.reliability(x, x, dates[1:] + [date(2026, 1, 2)], 1, volume=[True] * 4)


def test_reliability_peer_changes_by_lead_support():
    from datetime import timedelta

    dates = [date(2025, 1, 3) + timedelta(weeks=i) for i in range(44)]
    x = np.tile(np.arange(44)[:, None] % 2, (1, 2))
    pred = x.copy()
    pred[:, 1] = 1 - x[:, 1]
    d = v.reliability(x, pred, dates, 1, volume=[True, True])
    assert d["peer_error"][0] == pytest.approx(44.5 / 45)
    assert d["peer_error"][1] == pytest.approx(0.5 / 45)
    assert d["error"][0] < d["error"][1]
    assert d["retain"].tolist() == [True, False]
