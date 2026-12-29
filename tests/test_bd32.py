"""Protocol-v3.2. All decisions, forecasts and labels below are invented."""

import csv
import io
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pytest

from denguecast import bd31
from denguecast import bd32 as v
from denguecast import bd32_gate as gate
from denguecast.bd32_synthetic import experiment

BASE = Path(__file__).resolve().parents[1]
SELECTION = BASE / "bd3/audit/selection.csv"


def panel(seed=19):
    rng = np.random.default_rng(seed)
    p = rng.random((44, 8, 4))
    return {
        "p": p,
        "events": (rng.random(p.shape) < p).astype(float),
        "volume": np.arange(8),
        "fraction": rng.random((8, 4)),
        "instability": rng.random(p.shape),
        "usable_refits": np.full(p.shape, 20),
    }


def test_error_definition_and_implied_probability():
    p = np.tile([0, 0.499, 0.5, 0.8], (2, 2, 1))
    x = v.benchmark_design(p, [13, 7], np.full((2, 4), 0.35))
    np.testing.assert_allclose(x[0, 0, :, 0], [0, 0.499, 0.5, 0.2])
    np.testing.assert_allclose(x[0, 0, 2], [0.5, 0, 1, 0, 13, 0.35])
    np.testing.assert_equal(v.wrong_decision(p, np.ones_like(p))[0, 0], [1, 1, 0, 0])
    p[:, 0] = np.nan
    assert np.isnan(v.wrong_decision(p, np.ones_like(p))[:, 0]).all()


@pytest.mark.parametrize("field", ["p", "volume", "fraction", "instability", "usable_refits"])
def test_invalid_input(field):
    a = panel()
    a[field].flat[0] = -1
    with pytest.raises(ValueError):
        v._fit_2025(v.DATES, **a)


def test_ineligible_dates_stop_before_labels():
    class Trap:
        def __array__(self, *args, **kwargs):
            pytest.fail("touched labels")

    for invalid in [v.DATES[1:], v.DATES[::-1], v.DATES[:-1] + (date(2026, 1, 2),)]:
        with pytest.raises(PermissionError):
            v.history(invalid, Trap())
        with pytest.raises(PermissionError):
            v._fit_2025(invalid, None, Trap(), None, None)


def test_entire_block_peers_lags_future_cannot_contribute():
    a = panel()
    e = v.wrong_decision(a["p"], a["events"])
    initial = v.history(v.DATES, e)
    for start in range(0, 44, 4):
        tampered = e.copy()
        tampered[start:] = 1 - e[start:]
        alt = v.history(v.DATES, tampered)
        for metric in ["crossfit", "peer"]:
            x, y = getattr(initial, metric), getattr(alt, metric)
            np.testing.assert_equal(x[: start + 4], y[: start + 4])
            for j in range(1, 4):
                np.testing.assert_equal(x[start], x[start + j])
    assert np.isnan(initial.crossfit[:8]).all()
    assert np.isnan(initial.crossfit[:12, :, 3]).all()
    assert np.isfinite(initial.crossfit[8, :, 0]).all()


def test_mature_window_manual_peer_and_own_exclusion():
    e = np.zeros((44, 5, 4))
    e[:3, 0, :] = 1
    e[3:8] = 1  # unavailable at start of third block
    h = v.history(v.DATES, e)
    # Lead 1 has exactly three known decisions at this block, lead 4 has none.
    m = 0.5 / (12 + 1)
    assert h.peer[8, 0, 0] == pytest.approx(m)
    assert h.crossfit[8, 0, 0] == pytest.approx((3 + 8 * m) / (3 + 8))
    assert h.peer[8, 1, 0] == pytest.approx(3.5 / 13)
    assert np.isnan(h.peer[8, 0, 3])
    assert np.isnan(v.history(v.DATES, e, maturity=90).crossfit[8]).all()


def test_receipts_block_edge_and_freeze():
    e = np.zeros((44, 6, 4))
    e[0, 0, 0] = 1
    cutoff = datetime.combine(v.DATES[8], time(7), v.DHAKA)
    r = np.full(e.shape, cutoff - timedelta(seconds=1), dtype=object)
    before = v.history(v.DATES, e, receipts=r)
    r[0, 0, 0] = cutoff
    at = v.history(v.DATES, e, receipts=r)
    assert before.crossfit[8, 0, 0] > at.crossfit[8, 0, 0]
    assert before.peer[8, 1, 0] > at.peer[8, 1, 0]
    r[0, 0, 0] = v.FREEZE
    r[:, 2, 0] = None
    late = v.history(v.DATES, e, receipts=r)
    assert not late.valid[0, 0, 0] and np.isnan(late.final[2, 0])
    assert late.final[0, 0] < before.final[0, 0]
    r[0, 0, 0] = cutoff.replace(tzinfo=None)
    with pytest.raises(ValueError):
        v.history(v.DATES, e, receipts=r)


def test_v31_rates_retained_and_leads_separate():
    a = panel()
    e = v.wrong_decision(a["p"], a["events"])
    e[:, 0, 0] = np.nan
    a["events"][:, 0, 0] = np.nan
    for strength in (4, 8, 16):
        h = v.history(v.DATES, e, strength=strength)
        for j in range(4):
            anchor = bd31.reliability(
                a["events"][:, :, j],
                a["p"][:, :, j] >= 0.5,
                v.DATES,
                j + 1,
                volume=[True] * 8,
                strength=strength,
            )
            np.testing.assert_allclose(h.final[:, j], anchor["error"])
            np.testing.assert_allclose(h.final_peer[:, j], anchor["peer_error"])


def test_paired_design_and_independent_explanation_support():
    a = panel()
    a["usable_refits"][:, 1, 2] = 15
    a["usable_refits"][:, 2, 2] = 16
    a["instability"][0, 0] = np.nan
    pairs, h, skipped = v._fit_2025(v.DATES, **a)
    assert not skipped and len(pairs) == 2
    b = v.benchmark_design(a["p"], a["volume"], a["fraction"])
    for q, pair in pairs.items():
        x = b[pair.included]
        np.testing.assert_allclose(pair.benchmark[0].mean_, x.mean(axis=0))
        np.testing.assert_allclose(pair.augmented[0].mean_[:6], x.mean(axis=0))
        assert pair.augmented[0].mean_.size == 7
        z = h.crossfit if q == "RQ2" else a["instability"]
        assert pair.augmented[0].mean_[-1] == pytest.approx(z[pair.included].mean())
        assert pair.benchmark[-1].alpha == pair.augmented[-1].alpha == 1.0
    np.testing.assert_equal(pairs["RQ2"].included, np.isfinite(h.crossfit))
    assert not pairs["RQ3"].included[:, 1, 2].any()
    assert pairs["RQ3"].included[:, 2, 2].all()
    assert not pairs["RQ3"].included[0, 0].any()
    assert pairs["RQ2"].included[-1, 1, 2]


def test_missing_feature_removes_both_predictions():
    a = panel()
    pairs, h, _ = v._fit_2025(v.DATES, **a)
    x = v.benchmark_design(a["p"][:3], a["volume"], a["fraction"])
    r = np.broadcast_to(h.final, x.shape[:-1]).copy()
    r[0, 1, 2] = np.nan
    x[2, 1, 0] = np.nan
    b, aug = pairs["RQ2"].predict(x, r)
    np.testing.assert_equal(np.isnan(b), np.isnan(aug))
    assert np.isnan(b).sum() == 2
    assert np.nanmin(aug) >= 0 and np.nanmax(aug) <= 1


def test_no_sparse_warning_fit():
    a = panel()
    a["events"] = a["p"] >= 0.5
    pairs, _, skipped = v._fit_2025(v.DATES, **a)
    assert not pairs and set(skipped) == {"RQ2", "RQ3"}


def test_conditional_null_and_positive_control():
    null, peer, signal, _ = experiment(repeats=24)
    assert abs(null["delta"]) < 0.0005
    assert peer["delta"] < -0.001
    assert signal["mc_high"] < 0 and signal["negative_share"] >= 0.9


def sheet(bad=0):
    with SELECTION.open() as src:
        return [
            [
                r["id"],
                r["district"],
                r["date"],
                "0",
                "0",
                "Disagree" if int(r["id"]) <= bad else "Agree",
                "synthetic mock",
            ]
            for r in csv.DictReader(src)
        ]


def as_bytes(rows):
    s = io.StringIO()
    csv.writer(s).writerows([gate.COLUMNS, *rows])
    return s.getvalue().encode("utf-8-sig")


@pytest.mark.parametrize("n", [0, 1, 2, 9])
def test_review_boundary(n, tmp_path):
    f = tmp_path / "example.csv"
    f.write_bytes(as_bytes(sheet(n)))
    if n < 2:
        assert gate.require_review(f, SELECTION).disagreements == n
    else:
        with pytest.raises(PermissionError, match="Stop"):
            gate.require_review(f, SELECTION)


@pytest.mark.parametrize("fault", ["Pending", "Unclear", "missing", "duplicate", "late", "id"])
def test_incomplete_or_unmatched_review(fault):
    a = sheet()
    if fault == "missing":
        a.pop()
    elif fault == "duplicate":
        a[1] = a[0]
    elif fault == "late":
        a[9][2] = "2026-01-02"
    elif fault == "id":
        a[10][1] = "other"
    else:
        a[-1][5] = fault
    with pytest.raises(ValueError):
        gate.inspect_review(as_bytes(a), SELECTION.read_bytes())


def test_gate_runs_before_data_access(tmp_path):
    def trap():
        pytest.fail("Loaded development panel")

    f = tmp_path / "bad.csv"
    f.write_bytes(as_bytes(sheet(2)))
    for missing in [None, tmp_path / "absent", f]:
        with pytest.raises(PermissionError):
            v.development_warnings(missing, SELECTION, v.DATES, trap)
    f.write_bytes(as_bytes(sheet()))
    with pytest.raises(PermissionError):
        v.development_warnings(f, SELECTION, v.DATES[::-1], trap)
    with pytest.raises(ValueError):
        gate.inspect_review(f.read_bytes(), SELECTION.read_bytes() + b"extra")


def test_covariates_ignore_late_immature_and_nontraining_targets():
    first = datetime.combine(v.DATES[0], time(7), tzinfo=v.DHAKA)
    d = [date(2024, 11, 22) + timedelta(weeks=i) for i in range(6)]
    w = np.repeat(np.array([1, 3, 900, 900, 900, 900])[:, None], 3, axis=1)
    e = np.ones((6, 3, 4))
    e[0] = 0
    e[1, 0, 0] = np.nan
    r = np.full((6, 3), first - timedelta(seconds=1), object)
    r[1, 1] = first
    r[:, 2] = None
    volume, f = v.training_summaries(d, w, e, receipts=r)
    np.testing.assert_equal(volume, [2, 1, np.nan])
    np.testing.assert_equal(f[0], [0, 0.5, 0.5, 0.5])
    assert (f[1] == 0).all() and np.isnan(f[2]).all()
    with pytest.raises(PermissionError):
        v.training_summaries([date(2025, 1, 3)], None, None)


def test_warning_difference_orientation_and_coverage():
    a = panel()
    e = v.wrong_decision(a["p"], a["events"])
    b = np.full_like(e, 0.5)
    b[:21, 0, 0] = np.nan
    r = v.error_contrast(0.1 + 0.8 * e, b, e, bd31.block_indices(44, draws=100))
    assert not r["eligible"][0, 0] and r["paired"][0, 0] == 23
    assert r["difference"] == pytest.approx(-0.24)
    assert r["interval"] is None
