"""v3.3 regression checks. All panel values and author decisions are synthetic."""

import csv
import io
import runpy
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pytest
from scipy.special import expit

from denguecast import bd32, bd32_gate, bd32_synthetic, bd33
from denguecast import bd33_synthetic as sim

ROOT = Path(__file__).resolve().parents[1]
NOW = ROOT / "bd33"
MANIFEST = ROOT / "bd3/audit/selection.csv"


def sample():
    rng = np.random.default_rng(732)
    p = rng.random((44, 9, 4))
    return dict(
        p=p,
        events=(rng.random(p.shape) < p).astype(float),
        volume=rng.random(9) * 200,
        fraction=rng.random((9, 4)),
        instability=rng.random(p.shape),
        usable_refits=np.full(p.shape, 20),
    )


def grid():
    with (NOW / "evidence/seasonal.csv").open() as f:
        return list(csv.DictReader(f))


def test_clips_both_rates_independently_and_preserves_sign():
    r = [0.0, 1.0, 0.00001, 0.5, 0.9999, 0.4, np.nan, 0.5]
    m = [1.0, 0.0, 0.001, 0.5, 0.999, 0.9, 0.3, np.nan]
    h = bd33.history_term(r, m)
    expected = [-2 * np.log(999), 2 * np.log(999), 0, 0, 0, np.log(2 / 27), np.nan, np.nan]
    np.testing.assert_allclose(h, expected, atol=1e-12)
    np.testing.assert_allclose(bd33.history_term(m, r), -h)
    assert r[:2] == [0, 1]


@pytest.mark.parametrize(
    ("r", "m"), [([0.1], [0.1, 0.4]), ([2], [0]), ([0], [-1]), ([0], [np.inf])]
)
def test_invalid_pair(r, m):
    with pytest.raises(ValueError):
        bd33.history_term(r, m)


def test_shared_log_odds_shift_cancels_away_from_clipping():
    x = np.linspace(-2, 2, 25)
    np.testing.assert_allclose(bd33.history_term(expit(x + 0.37), expit(x)), 0.37)


@pytest.mark.parametrize("strength", [4, 8, 16])
def test_same_m0_raw_sensitivity_rq3_and_masks(strength):
    a = sample()
    a["events"][8:15, 0:2] = np.nan
    a["usable_refits"][11:20, 6] = 15
    a["fraction"][4, 2] = np.nan
    old, h0, skip0 = bd32._fit_2025(bd32.DATES, **a, strength=strength)
    new, h, skip, rows = bd33._fit_2025(bd32.DATES, **a, strength=strength)
    assert not skip0 and not skip
    for key in ("crossfit", "peer", "final", "final_peer", "valid"):
        np.testing.assert_equal(getattr(h, key), getattr(h0, key))
    m = new["RQ2"]
    np.testing.assert_equal(m.included, old["RQ2"].included)
    np.testing.assert_equal(new["RQ3"].included, old["RQ3"].included)
    for left, right in [
        (m.benchmark, old["RQ2"].benchmark),
        (m.raw_sensitivity, old["RQ2"].augmented),
        (new["RQ3"].benchmark, old["RQ3"].benchmark),
        (new["RQ3"].augmented, old["RQ3"].augmented),
    ]:
        for i, key in [(0, "mean_"), (0, "scale_"), (1, "coef_"), (1, "intercept_")]:
            np.testing.assert_allclose(
                getattr(left[i], key), getattr(right[i], key), atol=1e-12
            )
    assert m.mh[0].mean_.size == 7
    np.testing.assert_allclose(m.mh[0].mean_[:-1], m.benchmark[0].mean_)
    raw = bd33.history_term(h.crossfit, h.peer)[m.included]
    assert m.mh[0].mean_[-1] == pytest.approx(raw.mean())
    assert raw.min() < 0 < raw.max()
    assert sum(k["rows"] for k in rows) == m.included.sum()


def test_frozen_application_on_fresh_matched_inputs():
    a = sample()
    a["events"][:, 3, 1] = np.nan
    pairs, h, _, _ = bd33._fit_2025(bd32.DATES, **a)
    m = pairs["RQ2"]
    with pytest.raises(ValueError):
        m.final_m[0, 0] = 0.2
    p = np.random.default_rng(415).uniform(size=(11, 9, 4))
    v, f = a["volume"], a["fraction"]
    b, new, raw = m.predict(p, v, f)
    x = bd32.benchmark_design(p, v, f)
    z = bd33.history_term(h.final, h.final_peer)
    ok = np.broadcast_to(np.isfinite(z), p.shape)
    for score in [b, new, raw]:
        np.testing.assert_equal(np.isfinite(score), ok)
    assert not ok[:, 3, 1].any()
    for model, term, result in [(m.mh, z, new), (m.raw_sensitivity, h.final, raw)]:
        feature = np.broadcast_to(term, p.shape)
        mat = np.column_stack((x[ok], feature[ok]))
        np.testing.assert_allclose(result[ok], model.predict_proba(mat)[:, 1])
    h.final[:] = 0
    h.final_peer[:] = 1
    np.testing.assert_equal(np.array(m.predict(p, v, f)), np.array([b, new, raw]))


def test_maturity_and_cutoff_for_each_half_of_contrast():
    e = np.zeros((44, 9, 4))
    e[0, 0, 0] = 1
    cutoff = datetime.combine(bd32.DATES[8], time(7), tzinfo=bd32.DHAKA)
    t = np.full(e.shape, cutoff - timedelta(seconds=1), object)
    left = bd32.history(bd32.DATES, e, receipts=t)
    t[0, 0, 0] = cutoff
    right = bd32.history(bd32.DATES, e, receipts=t)
    h1 = bd33.history_term(left.crossfit, left.peer)
    h2 = bd33.history_term(right.crossfit, right.peer)
    assert h1[8, 0, 0] > h2[8, 0, 0]
    assert left.peer[8, 1, 0] > right.peer[8, 1, 0]
    assert np.isnan(h1[:8]).all() and np.isnan(h1[:12, :, 3]).all()
    later = bd32.history(bd32.DATES, e, maturity=90)
    assert np.isnan(bd33.history_term(later.crossfit, later.peer)[:12]).all()


def test_future_and_own_block_do_not_enter_term():
    a = sample()
    e = bd32.wrong_decision(a["p"], a["events"])

    def feature(y):
        h = bd32.history(bd32.DATES, y)
        return bd33.history_term(h.crossfit, h.peer)

    original = feature(e)
    for k in range(0, 44, 4):
        changed = e.copy()
        changed[k:] = 1 - changed[k:]
        np.testing.assert_equal(original[: k + 4], feature(changed)[: k + 4])


def test_block_accounting_independent_of_model_success():
    a = sample()
    a["p"][18:22, 1, 3] = np.nan
    a["fraction"][2, 1] = np.nan
    pairs, _, _, rows = bd33._fit_2025(bd32.DATES, **a)
    assert len(rows) == 44
    wrong = bd32.wrong_decision(a["p"], a["events"])
    for r in rows:
        i = 4 * (r["block"] - 1)
        s = np.s_[i : i + 4, :, r["lead"] - 1]
        mask = pairs["RQ2"].included[s]
        assert r["rows"] == r["wrong"] + r["correct"] == mask.sum()
        assert r["wrong"] == wrong[s][mask].sum()
        assert r["scheduled"] == sum(
            r[k] for k in ("unavailable", "without_history", "missing_m0", "rows")
        )
        if i < 8 or (i == 8 and r["lead"] == 4):
            assert r["rows"] == 0
    a["events"] = a["p"] >= 0.5
    no_fit, _, sparse, flow = bd33._fit_2025(bd32.DATES, **a)
    assert "RQ2" not in no_fit and "RQ2" in sparse
    assert len(flow) == 44 and sum(r["wrong"] for r in flow) == 0


def test_unapproved_calendar_stops_before_labels():
    class Unread:
        def __array__(self, *args, **kwargs):
            pytest.fail("Labels accessed")

    with pytest.raises(PermissionError):
        bd33._fit_2025(bd32.DATES[:-1] + (date(2026, 1, 2),), None, Unread(), None, None)


def test_calendar_phase():
    c = sim.calendar_effect(1).ravel()
    assert bd32.DATES[c.argmin()].month == 2 and bd32.DATES[c.argmax()].month == 8
    assert c.min() < -0.999 and c.max() == 1
    np.testing.assert_allclose(sim.calendar_effect(0.25).ravel(), c / 4)


@pytest.mark.parametrize("s", [0, 1])
def test_original_seed_replicates_zero_seasonality(s):
    for seed in [7, 36]:
        old = bd32_synthetic.replicate(seed, s)
        new = sim.replicate(seed, 0, s)
        np.testing.assert_allclose(new[[0, 2]], old[:2], atol=1e-12)


def test_independent_control_checks():
    rows = grid()
    sim.verify_grid(rows)
    assert len(rows) == 12
    assert all(float(row["mh_delta"]) > 0 for row in rows if float(row["signal"]) == 0)
    assert all(float(row["mh_hi"]) < 0 for row in rows if float(row["signal"]) > 0)
    assert len([r for r in rows if float(r["signal"]) > 0 and float(r["raw_delta"]) > 0]) == 3
    assert not sim.control(0, -0.0001, -0.00001)
    assert not sim.control(0.3, -0.0001, 0)
    assert not sim.control(0, -0.001, 0.001)


@pytest.mark.parametrize(
    "fault", ["absent", "seed", "failed", "missing", "duplicate", "nan", "short"]
)
def test_grid_rejections_precede_source(fault):
    g = grid()
    if fault == "absent":
        g = None
    elif fault == "missing":
        g.pop()
    elif fault == "duplicate":
        g[-1] = g[0]
    elif fault == "nan":
        g[2]["mh_lo"] = "NaN"
    elif fault == "short":
        g[1]["repeats"] = "499"
    elif fault == "seed":
        g[1]["seed"] = "9"
    else:
        g[4]["primary"] = "STOP"

    def fail():
        pytest.fail("Panel accessed")

    with pytest.raises(PermissionError, match="seasonal|scenario|replicate|Seasonal"):
        bd33.development_warnings(None, MANIFEST, bd32.DATES, fail, controls=g)


def test_worksheet_gate_block_and_locators(tmp_path):
    checker = runpy.run_path(str(NOW / "review_status.py"))["report"]

    def fail():
        pytest.fail("The source panel must not load")

    with pytest.raises(PermissionError, match="Author check"):
        bd33.development_warnings(None, MANIFEST, bd32.DATES, fail, controls=grid())
    with MANIFEST.open() as data:
        rows = [
            [r["id"], r["district"], r["date"], "0", "0", "Agree", "synthetic"]
            for r in csv.DictReader(data)
        ]
    f = tmp_path / "fiction.csv"

    def write():
        stream = io.StringIO()
        csv.writer(stream).writerows([bd32_gate.COLUMNS, *rows])
        f.write_bytes(stream.getvalue().encode())

    rows[15][5] = "Disagree"
    write()
    assert checker(f)[0]
    rows[18][5] = "Disagree"
    write()
    assert not checker(f)[0] and "Disagree IDs 16, 19" in checker(f)[1]
    with pytest.raises(PermissionError, match="two or more"):
        bd33.development_warnings(f, MANIFEST, bd32.DATES, fail, controls=grid())
    rows[18][5] = "Unclear"
    rows[2][1] = "Unexpected"
    write()
    result, notes = checker(f)
    assert not result and any("ID 19 " in t for t in notes) and any("ID 3 " in t for t in notes)
    with pytest.raises(PermissionError, match="invalid"):
        bd33.development_warnings(f, MANIFEST, bd32.DATES, fail, controls=grid())


def test_calendar_file_no_fabricated_results():
    with (NOW / "evidence/block_calendar.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 44
    assert all(not r["development_rows"] and not r["wrong_decisions"] for r in rows)
    assert all(int(r["possible_rows_at_most"]) == 0 for r in rows[:8])
    assert [int(r["max_prior_mature_issues"]) for r in rows[8:12]] == [3, 2, 1, 0]


def test_untouched_protocol_text():
    old = (ROOT / "bd32/PROTOCOL-v3.2.md").read_text().splitlines()
    new = (NOW / "PROTOCOL-v3.3.md").read_text().splitlines()
    removed = [i for i, x in enumerate(old, 1) if x not in new]
    assert removed == [5, 7, 98, 100]
    extras = [s for s in new if s not in old]
    assert len(extras) == 6
    assert all(
        s.startswith(
            (
                "**Protocol-v3.3",
                "**Amendment disclosure.",
                "**RQ2 history term.",
                "**Fit and freeze.",
                "**Forward cross-fitting",
                "**Sensitivity and limits.",
            )
        )
        for s in extras
    )
    assert old[7:97] == new[7:97]
    assert old[103:] == new[107:]


@pytest.mark.parametrize(
    "filename", ["Manuscript.md", "OSF.md", "Results_shells.md", "PROTOCOL-v3.3.md"]
)
def test_alignment(filename):
    s = (NOW / filename).read_text()
    assert "logit(c(r)) − logit(c(m))" in s and "0.001" in s and "0.999" in s
    assert "one development year cannot fully separate" in s.lower()
    assert "sensitivity" in s.lower() and "M0" in s
