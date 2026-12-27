from datetime import date

import numpy as np
import pytest

from denguecast.evaluate.rolling import folds
from denguecast.features.asof import assemble
from denguecast.models.bank import DLNM, GLM, TREE, design, ensemble, glm, lightgbm
from denguecast.models.calibration import affine, allowed, conformal


@pytest.fixture(scope="module")
def fixture():
    df, _ = assemble("MY", "month", 1, areas=3)
    return list(folds(df))


def test_all_quantiles_and_guard(fixture):
    f = fixture[0]
    a = glm(f.train, f.held)
    b = lightgbm(f.train, f.held, rounds=3).predict()
    assert np.all(np.diff(a) >= 0) and a.shape == b.shape == (36, 23)
    assert np.allclose(ensemble(a, a, a), a)
    with pytest.raises(ValueError):
        ensemble(a, a)
    with pytest.raises(PermissionError):
        glm(f.train.assign(dataset="REAL"), f.held)
    with pytest.raises(PermissionError):
        glm(f.held, f.train)
    assert (len(GLM), len(DLNM), len(TREE)) == (4, 4, 16)
    x, z = design(f.train, f.held, transfer=True, tree=True)
    assert not any(k.startswith("area") or k in ("y", "end") for k in x)
    assert list(x) == list(z)


def test_adjustment_never_uses_later_revisions(fixture):
    df = fixture[2].held
    cutoff = date(2025, 11, 8)
    mask = allowed(df, cutoff)
    assert df[mask].end.max() == date(2025, 7, 31)
    assert allowed(df, date(2026, 4, 1)).all()
    q = np.ones((len(df), 23)) * 3
    changed = df.copy()
    changed.loc[~mask, "y"] = 999999
    a, miss = conformal(df, q, q[:2], cutoff, 0.7)
    assert np.allclose(a, conformal(changed, q, q[:2], cutoff, 0.7)[0])
    assert (
        0.9 not in miss and 0.98 in miss and (np.diff(a) >= 0).all() and (a[:, 11] == 3).all()
    )
    assert np.allclose(conformal(df, q, q[:2], cutoff, 0.8)[0], q[:2])
    assert 0.9 in conformal(df, q, q[:2], date(2025, 5, 1), 0.5)[1]
    assert affine(df, q, cutoff) is None
    q[:, 11] = np.arange(len(q))
    assert affine(df, q, cutoff)[1] >= 0
