"""All examples, including the protected-stream test, are invented structural fixtures."""

import importlib.util
import os
import zipfile
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

from denguecast import bd3 as b

F = date(2024, 1, 5)
ISSUE = b.origin(F, 1)[0]


def logs():
    return {
        (F - timedelta(weeks=j), v): [(None, 7, x)]
        for j in range(1, 9)
        for v, x in (("weather", (26, 12, 66)), ("admission", (j,)))
    }


def test_issue():
    assert b.origin(F, 4)[1] == date(2024, 2, 2)
    assert ISSUE.hour == 7 and ISSUE.utcoffset() == timedelta(hours=6)
    with pytest.raises(ValueError):
        b.origin(date(2024, 1, 6), 1)
    with pytest.raises(ValueError):
        b.origin(F, 5)


def test_data_grace():
    assert b.available(F, "weather").date() == date(2024, 1, 13)
    assert b.available(F, "admission").date() == date(2024, 1, 8)
    assert b.available(F, "label", ISSUE).date() == date(2024, 2, 3)
    assert b.available(F, "label", ISSUE + timedelta(days=40)) == ISSUE + timedelta(days=40)
    with pytest.raises(ValueError):
        b.available(F, "weather", ISSUE.replace(tzinfo=None))


def test_leakage():
    d = logs()
    x = b.snapshot(d, F, True)
    d[(F, "admission")] = [(None, 7, (999,))]
    d[(F - timedelta(days=7), "weather")] = [(None, 7, (99, 99, 99))]
    d[(F - timedelta(days=7), "admission")].append((ISSUE, 7, (99,)))
    assert x == b.snapshot(d, F, True)
    assert b.snapshot(d, F, True, strict=True) is None
    assert b.snapshot(d, F, True, extra=2)["lag1"] == pytest.approx(np.log(4))
    assert b.snapshot(d, F, False, extra=1)["lag1"] == pytest.approx(np.log(3))


def test_vintages_and_strict():
    d = logs()
    for k in d:
        d[k] = [(ISSUE - timedelta(days=2), 7, d[k][0][2])]
    assert b.snapshot(d, F, True, strict=True)
    k = (F - timedelta(days=14), "admission")
    d[k].append((ISSUE - timedelta(days=1), 7, (12,)))
    assert b.snapshot(d, F, True, strict=True)["lag2"] == pytest.approx(np.log(13))
    d[k].append((ISSUE - timedelta(days=1), 7, (15,)))
    with pytest.raises(ValueError):
        b.snapshot(d, F, True)


@pytest.mark.parametrize("days,value", [(6, 2), (7, -1), (7, 2.5), (7, np.nan)])
def test_missing_week(days, value):
    d = logs()
    d[(F - timedelta(days=7), "admission")] = [(None, days, (value,))]
    assert b.snapshot(d, F, True) is None


def test_missing_weather():
    d = logs()
    del d[(F - timedelta(days=14), "weather")]
    assert b.snapshot(d, F, True) is None
    assert not set(b.snapshot(d, F, False)) - {"lag1", "lag2", "lag3", "lag4"}


def test_eligibility():
    assert b.supported([5] * 10 + [1] * 20 + [0] * 126)
    assert not b.supported([5] * 9 + [1] * 21 + [0] * 126)
    assert b.threshold([0] * 52) == 4
    assert b.threshold([5] * 51) is None


def test_grades():
    y = [0] * 25 + [5] * 5
    dates = [date(2025, 1, 10) + timedelta(weeks=i) for i in range(30)]
    q = np.repeat(np.array(y)[:, None], 23, axis=1)

    def g(enabled=True):
        return b.grade(
            y, 4, q, 0.2, support=enabled, ends=dates, freeze=b.origin(date(2026, 1, 2), 1)[0]
        )

    assert g() == "A"
    assert g(False) == b.LOW
    q[27:29] = 0
    assert g() == "B"
    q[25:] = 0
    assert g() == b.LOW
    dates[-1] = date(2025, 12, 26)
    with pytest.raises(PermissionError):
        g()


def test_abstention_and_weather():
    assert b.retain(0.98, 0.999, 0, [0.9] * 4)
    for x in [
        (0.982, 0.99, 0, [1] * 4),
        (0.9, 1.0, 0, [1] * 4),
        (0.9, None, 0, [1] * 4),
        (0.96, 0.98, 0.01, [1] * 4),
        (0.92, 0.93, 0, [1, 1, 1, 0.89]),
    ]:
        assert not b.retain(*x)
    r = list(b.selective([1, 0, 1], [0.65, 0.30, 0.92], ["A", "B", b.LOW], ["X", "X", "Y"]))
    assert r[1]["lost"] == 1 and r[1]["withheld_events"] == 1 and r[-1]["kept"] == 0
    assert r[0]["missed_all"] == 0 and r[1]["missed_all"] == 1


def test_multiplicity():
    with pytest.raises(ValueError):
        b.adjusted([0.01], [0.03])
    loc, h = b.adjusted([None] * 3071 + [0.01], [0.01, 0.04, None])
    assert min(loc) == 1 and h[0] == pytest.approx(0.03)


@pytest.mark.parametrize("lead", [1, 2, 3, 4])
@pytest.mark.parametrize("weather", [True, False])
def test_models(lead, weather):
    a = b.rehearse(lead=lead, weather=weather)
    assert a["label"] == "SYNTHETIC" and a["shape"] == (32, 23) and a["models"] == 7
    assert a["additivity"]
    assert ("Temperature" in a["groups"]) == weather


def test_split_bytes(tmp_path, capsys):
    source = Path(__file__).parents[1] / "bd3/audit/split.py"
    spec = importlib.util.spec_from_file_location("bd_split", source)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    archive = tmp_path / "SYNTHETIC.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("mock.csv", b"date,flag\n2025-01-01,old\n2026-02-03,\xff\n")
    dst = tmp_path / "partition"
    mode = os.umask(0o077)
    try:
        mod.split(archive, dst)
    finally:
        os.umask(mode)
    assert (dst / "mock.csv").read_bytes().endswith(b"old\n")
    assert not (dst / "sealed").stat().st_mode & 0o777
    assert not capsys.readouterr().out
    os.chmod(dst / "sealed", 0o700)
