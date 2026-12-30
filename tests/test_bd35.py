"""Synthetic-only controls for the v3.5 code. No study input in CI."""

import csv
import importlib
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

from denguecast import bd32, bd33, bd35

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def lib(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "bd35"))
    monkeypatch.syspath_prepend(str(ROOT / "bd34/run"))
    monkeypatch.setenv("D", str(tmp_path))
    return importlib.import_module("evaluate")


def planned():
    with (ROOT / "bd35/evidence/seasonal.csv").open() as f:
        return list(csv.DictReader(f))


def test_predeclared_grid(lib):
    from synthetic import verify

    rows = planned()
    verify(rows)
    assert len(rows) == 12
    assert all(float(r["mh_hi"]) < 0 for r in rows if float(r["signal"]) > 0)
    for bad in [
        rows[:-1],
        rows + rows[:1],
        [dict(rows[0], mh_hi="nan"), *rows[1:]],
        [dict(rows[0], primary="STOP"), *rows[1:]],
    ]:
        with pytest.raises(PermissionError):
            verify(bad)


def test_pooled_local_nonleakage_and_gaps():
    w = np.zeros((43, 64, 4))
    w[:, 1, 2] = 1
    w[:, 2, 2] = np.nan
    w[:, 3:, 3] = np.nan
    r, m, H = bd35.prior_rates(w)
    assert np.isclose(m[0, 2], 43.5 / (62 * 43 + 1))
    assert np.isclose(r[0, 2], 8 * m[0, 2] / 51)
    assert np.isnan(H[2, 2])
    assert np.allclose(H, bd33.history_term(r, m), equal_nan=True)
    w[:, 0, 2] = 1
    assert bd35.prior_rates(w)[1][0, 2] == m[0, 2]
    w[:, :, 3] = np.nan
    w[0, :8, 3] = 0
    assert np.isnan(bd35.prior_rates(w)[0][:, 3]).all()


@pytest.mark.parametrize("dim", [(42, 64, 4), (43, 64, 3), (44, 63, 4), (45, 64, 4)])
def test_no_compressed_axis(dim):
    with pytest.raises(ValueError):
        bd35.prior_rates(np.zeros(dim))


def test_same_history_in_first_and_last_issue(lib):
    rng = np.random.default_rng(5)
    f = rng.uniform(0.05, 0.75, size=(64, 4))
    v = rng.random(64)
    p = rng.random((44, 64, 4))
    y = rng.random(p.shape) < 0.4
    h = rng.random((43, 64, 4)) < 0.21
    pair = bd35.fit(p, y, v, f, h)
    assert pair.included.all()
    r, m, H = bd35.prior_rates(h)
    assert np.isclose(pair.mh.steps[0][1].mean_[-1], H.mean())
    assert np.allclose(pair.final_r, bd35.prior_rates(bd32.wrong_decision(p, y))[0])
    assert not pair.final_r.flags.writeable
    a = np.broadcast_to(p[:1], p.shape)
    later = pair.predict(a, v, f)
    assert np.allclose(later[1][0], later[1][-1])
    with pytest.raises(ValueError):
        bd35.fit(p, y, v, f, np.zeros((44, 64, 4)))
    with pytest.raises(ValueError):
        bd35.fit(p, p >= 0.5, v, f, h)


def test_rank_ties_and_repeated_calendar(lib):
    from inference import indices, rho

    a = np.array([0, 0, 5, 4, 3])
    b = np.array([1, 2, 2, 2, 3])
    assert rho(a, b) == pytest.approx(spearmanr(a, b).statistic)
    assert np.isnan(rho(a, a * 0))
    i, j, alt = indices()
    assert i.shape == (5000, 43) and j.shape == (5000, 44)
    assert not np.array_equal(j, alt)
    assert ((np.diff(i[:, :8], axis=1) % 43) == 1).all()


def test_original_and_new_warning_threshold(lib):
    from panels import rates, withholding

    r = np.random.default_rng(412)

    def gen(yr, n):
        t, d, h = np.indices((n, 64, 4)).reshape(3, -1)
        p = r.random(len(t))
        return pd.DataFrame(
            dict(
                j=t,
                a=d,
                district=d,
                lead=h + 1,
                model="ensemble",
                issue=t,
                target=t + 1 + h,
                prior_p75=0.4,
                pr_p75=p,
                event_p75=(p >= 0.5).astype(float),
                log_wis=0.0,
                raw_wis=0.0,
                brier_p75=0.1,
            )
        )

    before = gen(2024, 43)
    after = gen(2025, 44)
    prior = rates(before, 2024, np.ones(64, dtype=bool))
    _, old = withholding(after, 2025, prior)
    after["event_p75"] = 1 - after.event_p75
    newrows, new = withholding(after, 2025, prior)
    assert old.standard.equals(new.standard)
    assert newrows[5]["errors"] == newrows[5]["retained"] > 0


def test_maturity_uses_target_and_any_later_release(lib):
    from panels import maturity

    t, d, h = np.indices((43, 64, 4)).reshape(3, -1)
    dt = pd.date_range("2024-01-05", periods=43, freq="W-FRI")[t]
    q = pd.DataFrame(
        dict(
            j=t,
            a=d,
            lead=h + 1,
            issue=dt,
            target=dt + pd.to_timedelta((h + 1) * 7, unit="d"),
            obs=2.0,
            district=d,
            model="ensemble",
            event_p75=0.0,
            p75=4,
        )
    )
    assert sum(x["late"] for x in maturity(q, 2024)) == 0
    q["later_receipt"] = pd.NaT
    q.loc[0, "later_receipt"] = pd.Timestamp("2025-01-03 07:00")
    assert maturity(q, 2024)[0]["late"] == 1
    q.loc[0, "later_receipt"] = pd.Timestamp("2025-01-03 06:59")
    assert maturity(q, 2024)[0]["late"] == 0


def sample_records():
    ref = "0" * 40
    reg = dict(
        protocol="protocol-v3.5",
        registration_url="https://osf.io/t3st7/",
        revision=ref,
        registration_verified=True,
        independent_review_complete=True,
        registered_at="2024-02-01T00:00:00Z",
    )
    msg = dict(
        protocol=reg["protocol"],
        registration_url=reg["registration_url"],
        revision=ref,
        author_message="UNLOCK 2026",
        author_message_at="2024-02-01T00:01:00Z",
    )
    return reg, msg, ref, datetime(2025, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize(
    "value",
    [
        "",
        "unlock 2026",
        "UNLOCK 2026 ",
        "UNLOCK 2026\n",
        "UNLOCK TEST",
        "please UNLOCK 2026",
        None,
    ],
)
def test_exact_release_only(lib, value):
    import gate

    r, m, k, now = sample_records()
    gate.verify_record(r, m, k, now)
    m["author_message"] = value
    with pytest.raises(PermissionError):
        gate.verify_record(r, m, k, now)


@pytest.mark.parametrize(
    "url",
    [
        "https://osf.io/",
        "http://osf.io/x1234/",
        "https://osf.io.evil/x1234/",
        "https://osf.io/xxxxx/",
        None,
        "",
        "https://osf.io/draft/",
    ],
)
def test_registration_required(lib, url):
    import gate

    r, m, k, now = sample_records()
    r["registration_url"] = m["registration_url"] = url
    with pytest.raises(PermissionError):
        gate.verify_record(r, m, k, now)


def test_must_follow_registration_and_review(lib):
    import gate

    r, m, k, now = sample_records()
    for wrong in [
        dict(r, revision="f" * 40),
        dict(r, registered_at=m["author_message_at"]),
        dict(r, independent_review_complete=False),
        dict(r, registration_verified=False),
    ]:
        with pytest.raises(PermissionError):
            gate.verify_record(wrong, m, k, now)


def test_no_outcome_access_on_denial(lib, tmp_path, monkeypatch):
    import gate

    def crash(*args, **kwargs):
        pytest.fail("Disallowed read")

    monkeypatch.setattr(lib, "load", crash)
    monkeypatch.setattr(lib, "frozen", crash)
    with pytest.raises(PermissionError):
        gate.dispatch("reserved", tmp_path, crash, crash)
    with pytest.raises(PermissionError):
        lib.reserved(tmp_path, "x")
    assert gate.dispatch("dry-run", tmp_path, lambda p: True, crash)
    assert not (tmp_path / "reserved-analysis").exists()


def test_holm_preserves_four_members(lib):
    original = dict(zip(lib.FAMILY, [0.04, 0.01, np.nan, 0.02], strict=True))
    assert "ensemble_persistence" not in original and "tree_persistence" in original
    out = lib.holm(original)
    assert out[2]["adjusted"] is None
    assert out[1]["adjusted"] == pytest.approx(0.04)
    with pytest.raises(ValueError):
        lib.holm({})


def test_synthetic_features_no_lookahead(lib, tmp_path):
    import later

    v = np.broadcast_to(np.arange(len(later.F))[:, None], (len(later.F), 64)).astype(float)
    w = pd.DataFrame(v, index=later.F)
    before, x = later.build(w, {}, 2026, 4)
    h = before[~before.train]
    assert len(h) == 44 * 64 and h.j.nunique() == 44
    assert before.loc[before.train, "target"].max() == pd.Timestamp("2025-11-28")
    assert h.target.max() == pd.Timestamp("2026-11-27")
    w.loc[h.issue.min() :] = 9999
    after, z = later.build(w, {}, 2026, 4)
    idx = h.index[:64]
    assert z.loc[idx].equals(x.loc[idx])
    assert not before.loc[idx, "obs"].equals(after.loc[idx, "obs"])


def test_synthetic_later_warning_and_holm_path(lib, tmp_path, monkeypatch):
    # Fictional panel, no protected source or true time series is read.
    import metrics

    def fast(n, k=8):
        q = np.random.default_rng(77).integers(0, n, (80, n))
        return np.eye(n)[q].sum(1)

    monkeypatch.setattr(metrics, "freq", fast)
    z = np.random.default_rng(7)
    t, d, h = np.indices((44, 64, 4)).reshape(3, -1)
    x = pd.DataFrame(
        dict(
            j=t,
            a=d,
            district=d,
            lead=h + 1,
            issue=t,
            target=t + 1 + h,
            model="ensemble",
            pr_p75=z.random(len(t)),
            prior_p75=0.3,
            event_p75=z.integers(0, 2, len(t)),
        )
    )
    info = x[["issue", "district", "lead"]].assign(
        instability=z.random(len(t)), valid_refits=20
    )

    def reg(k):
        return dict(mean=np.zeros(k), scale=np.ones(k), beta=np.ones(k) / 10, intercept=-1.0)

    pars = dict(
        models={
            k: reg(6 if k.startswith("M0") else 7)
            for k in [
                "M0",
                "M0_same_year",
                "MH",
                "MI",
                "raw_previous",
                "MH_same_year",
                "M0_RQ3",
            ]
        }
    )
    prior = dict(r=np.full((64, 4), 0.15), m=np.full((64, 4), 0.12), H=np.full((64, 4), 0.1))
    prior.update(n=np.full((64, 4), 30), wrong=np.full((64, 4), 4))
    pars["models"].update(MH_strength_4=reg(7), MH_strength_16=reg(7))
    lib.warning_battery(x, 2026, info, pars, np.ones(64), prior, tmp_path)
    results = pd.read_csv(tmp_path / "warning_brier.csv")
    assert len(results) == 105 and (results.matched > 0).all()
    with pytest.raises(ValueError):
        lib.warning_battery(x, 2025, info, pars, np.ones(64), prior, None)


def test_clocks_and_amendment_disclosures():
    import re

    folder = ROOT / "bd35"
    for f in folder.glob("*.md"):
        s = f.read_text()
        assert "equivalent" not in s.lower()
        for url in re.findall(r"\]\((.+?)\)", s):
            if "://" not in url:
                assert (folder / url).is_file(), (f, url)
    for name in ["OSF.md", "Manuscript.md", "DEVELOPMENT.md"]:
        s = (folder / name).read_text()
        assert "did not demonstrate an improvement" in s
        assert "8,512" in s and "3,547" in s
        assert "2024" in s and "2025" in s
    assert "2025 → 2026" in (folder / "Results_shells.md").read_text()


def test_malformed_receipts_do_not_reach_inputs(lib, tmp_path):
    import gate

    f = tmp_path / "registration.json"
    f.write_text('{"protocol":"draft","protocol":"protocol-v3.5"}')
    with pytest.raises(PermissionError):
        gate.authorize(tmp_path)
    f.write_text("{}")
    (tmp_path / "author_release.json").symlink_to(f)
    with pytest.raises(PermissionError):
        gate.authorize(tmp_path)


def test_unmatched_alerts_refused(lib):
    from development import comparisons

    v = pd.DataFrame(
        [dict(model="ensemble", issue=0, district="fiction", lead=1, pr_p75=0.5, obs=2)]
    )
    with pytest.raises(ValueError, match="Unpaired alerts"):
        comparisons(v)


def test_deployment_never_updates_from_outcomes(lib):
    from panels import withholding

    j, d, h = np.indices((44, 64, 4)).reshape(3, -1)
    t = pd.DataFrame(
        dict(
            model="ensemble",
            j=j,
            a=d,
            lead=h + 1,
            district=d,
            issue=j,
            target=j + h + 1,
            pr_p75=0.55,
            event_p75=0,
            log_wis=1,
            raw_wis=2,
            brier_p75=0.3,
        )
    )
    ok = np.repeat((np.arange(64) % 2 == 0)[:, None], 4, axis=1)
    history = dict(standard=ok, strict=ok)
    a, rows = withholding(t, 2025, history)
    b, changed = withholding(t.assign(event_p75=1), 2025, history)
    assert a[5]["districts_losing_all"] == b[5]["districts_losing_all"] == 32
    assert a[5]["errors"] > 0 and b[5]["errors"] == 0
    assert rows.standard.equals(changed.standard)
