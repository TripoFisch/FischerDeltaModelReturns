import numpy as np
import pytest
from shelter import Reserves


def step(trial, stock, direction, demand, deposition, alpha=0.0):
    return trial.update(
        *[
            np.array([v], dtype=float)
            for v in (stock, direction, demand, deposition, alpha)
        ]
    )[0]


def test_full_reversal_and_no_same_step():
    r = Reserves("full", 1)
    assert step(r, 0, 1, 10, 4) == 0
    assert step(r, 4, 1, 10, 0) == 0
    assert step(r, 4, 0, 0, 0) == 0
    assert step(r, 4, -1, 10, 0) == 4
    b = r.budget()
    assert b["by_deposition_sign"]["released_kg"] == [4, 0]


def test_direction_and_slumping():
    for mode, expected in [
        ("zero", 4.0),
        ("lee", 2.0),
        ("direct", 4.0),
        ("full", 0.0),
        ("isotropic", 3.0),
    ]:
        r = Reserves(mode, 1)
        step(r, 0, -1, 0, 4)
        assert step(r, 4, -1, 6, 0, 0.5) == expected
        r.budget()
    bad = Reserves("full", 1)
    step(bad, 0, 1, 0, 5)
    with pytest.raises(ValueError):
        step(bad, 2, 1, 7, 0)


def test_stationary_and_fractional_release():
    r = Reserves("lee", 1)
    step(r, 0, 0, 0, 4)
    step(r, 4, 1, 0, 4)
    assert step(r, 8, -1, 4, 0) == 4.0
    z = r.budget()
    assert z["by_deposition_sign"]["terminal_kg"] == [1, 0]
    assert z["neutral_release_kg"] == 3.0
