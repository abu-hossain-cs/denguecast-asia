"""Synthetic tests of bounded development, with no access to study outcomes."""

import io
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def dev(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "bd34" / "run"))
    monkeypatch.setenv("D", str(tmp_path))
    import forecast
    import intake
    import metrics
    import reliability
    import stability

    return SimpleNamespace(f=forecast, i=intake, m=metrics, r=reliability, s=stability)


@pytest.mark.parametrize("stamp", [b"2026-01-01", b"2025-02-29", b"2021-12-31", b"YYYY-MM-DD"])
def test_leading_date_must_pass_before_reading_other_fields(dev, stamp):
    stream = io.BytesIO(stamp + b",NEVER_READ")
    with pytest.raises(ValueError):
        dev.i.bounded_date(stream, "synthetic", 1)
    assert stream.tell() == 11
    stream = io.BytesIO(b"2025-12-31,")
    assert dev.i.bounded_date(stream, "synthetic", 1)[1].year == 2025


def panel(dev):
    arr = np.broadcast_to(np.arange(208)[:, None], (208, 64)).astype(float).copy()
    y = pd.DataFrame(arr, index=dev.f.F, columns=[f"A{i}" for i in range(64)])
    return y, {"temp": arr.copy()}


def test_no_future_lag_or_maturity_leak(dev):
    f = dev.f
    y, wx = panel(dev)
    for h in range(1, 5):
        a, x = f.build(y, wx, 2025, h)
        mask = ~a.train
        ix = a[mask].index[0]
        origin = f.F.get_loc(a.issue[ix])
        assert a.target[ix] - a.issue[ix] == pd.Timedelta(weeks=h)
        assert np.isclose(x.lag1[ix], np.log1p(origin - 1))
        assert x.temp2[ix] == origin - 2
        assert a.seasonal[ix] == origin + h - 52
        assert a.target[a.train].max() == pd.Timestamp("2024-11-29")
        assert not a.loc[mask, "issue"].dt.month.gt(10).any()
        b, z = f.build(y, wx, 2025, h, 2, 90)
        j = b[~b.train].index[0]
        assert z.temp2[j] == origin - 4 and b.persistence[j] == origin - 3
        assert b.target[b.train].max() == pd.Timestamp("2024-10-04")
        assert b.target[b.train].max() + pd.Timedelta(days=91) < b.issue[j] + pd.Timedelta(
            hours=7
        )
    y.iloc[origin:] = 1000
    wx["temp"][origin - 1 :] = 1000
    c, t = f.build(y, wx, 2025, 4)
    assert x.loc[ix].equals(t.loc[ix])
    assert c.obs[ix] != a.obs[ix] and c.p75[ix] == a.p75[ix]


def test_reject_non_development_and_do_not_compress_gap(dev):
    y, wx = panel(dev)
    with pytest.raises(ValueError):
        dev.f.build(y, wx, 2026, 1)
    y.loc["2024-12-27", "A0"] = np.nan
    a, _ = dev.f.build(y, wx, 2025, 1)
    assert a.loc[(a.a == 0) & ~a.train, "lag_ok"].head(5).tolist() == [False] * 4 + [True]


def test_same_block_draws_with_unequal_gaps(dev):
    rng = np.random.default_rng(10)
    a, b = rng.random((2, 44, 3, 4))
    a[4:11, 0, 2] = np.nan
    b[:22, 2, 1] = np.nan
    fast, local = dev.m.pair(a, b, local=True)
    slow = dev.f.bd31.paired(a, b, dev.f.bd31.block_indices(44))
    assert fast[0]["cells"] == 11
    assert np.allclose(slow["interval"], [fast[0]["lower"], fast[0]["upper"]])
    assert np.allclose(slow["ratio_ci"], [fast[0]["ratio_lower"], fast[0]["ratio_upper"]])
    assert local[9]["p"] is None
    assert np.isnan(dev.m.pair(a, b, k=12)[0][0]["lower"])
    assert np.isnan(dev.m.pair(a, a)[0][0]["lower"])


def test_conditional_rates_do_not_borrow_own_events(dev):
    r, m = dev.r.pp(np.array([4, 2, 0]), np.array([6, 12, 0]))
    assert np.isclose(m[0], 2.5 / 13)
    assert np.isclose(r[0], (4 + 8 * m[0]) / 14)
    assert np.isnan(r[1:]).all()


def test_abstention_uses_strict_prior_support(dev):
    events = np.tile((np.arange(26) % 2)[:, None], (1, 4)).astype(float)
    actions = events.copy()
    actions[:, 0] = 0
    vol = np.array([True, True, True, False])
    mask = np.ones_like(actions, dtype=bool)
    mask[:2, 1] = False
    result = dev.r.policy(dev.r.ests(events, actions, mask), vol)
    assert all(np.array_equal(x, [False, False, True, False]) for x in result)


def test_wrong_sign_counts_and_refit_floor(dev):
    val = np.array([[2.0, 1.0, 0.0], [0.0, 2.0, 0.0]])
    reps = np.tile(val, (20, 1, 1))
    reps[:6, 0, 0] *= -1
    reps[:5, 1, :] = np.nan
    stat = dev.s.summarise(val, reps)
    assert np.isclose(stat["instability"][0], 0.3)
    assert np.isnan(stat["instability"][1])
    assert np.allclose(dev.s.weights(2)[3, 0], [0.5, 0.5])
    assert np.allclose(dev.s.weights(2)[0, 3], [-0.5, -0.5])


def test_stable_nb2_maximum(dev):
    rng = np.random.default_rng(43)
    x = np.column_stack([np.ones(300), rng.normal(size=300)])
    y = rng.poisson(np.exp(x @ [1.4, 0.3]))
    beta = dev.f.likelihood(x, y, 0.1, np.zeros(2))
    mu = np.exp(x @ beta)
    assert np.max(np.abs(x.T @ ((y - mu) / (1 + 0.1 * mu)))) < 1e-4
