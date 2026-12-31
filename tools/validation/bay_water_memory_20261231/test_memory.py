"""Stress the observation boundary at a missing station."""
from pathlib import Path
from types import SimpleNamespace
import sys
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_water_memory_20261231 import memory as m


def test_vertex_and_reference_withholding():
    nodes = np.array([0, 0, 1, 2])
    checks = np.array([True, False, False, False])
    data = np.array([[9., 10.], [3., 4.], [7., 8.], [7., 8.]])
    c = SimpleNamespace(x=np.array([0., 0., 1.]), y=np.array([0., 1., 0.]),
                        tri=np.array([[0, 1, 2]]), depth_m=np.ones(3))
    base = m.methods(c, nodes, checks, data)
    data[0] = 10000
    noisy = m.methods(c, nodes, checks, data)
    data[1] = 20000
    both = m.methods(c, nodes, checks, data)
    for name, pred in base.items():
        np.testing.assert_allclose(pred, noisy[name])
        np.testing.assert_allclose(pred[:2], both[name][:2])
        np.testing.assert_allclose(pred[0], [7., 8.])


def test_change_only_and_no_target_leak():
    recent = np.arange(7.)
    other = np.arange(21.)+100.
    trial = m.estimates(recent, {"path": other}, 7, 21, True)
    np.testing.assert_allclose(trial["pathLast"], np.arange(7., 21.))
    np.testing.assert_allclose(trial["pathRange"], 6.)
    with pytest.raises(ValueError, match="prefix"):
        m.estimates(np.arange(8.), {"path": other}, 7, 21, True)


def test_no_start_no_borrow_and_salt_nonnegative():
    other = np.r_[np.full(7, 10.), np.zeros(14)]
    trial = m.estimates(np.ones(7), {"k": other}, 7, 21, True)
    np.testing.assert_allclose(trial["kLast"], 0)
    assert not m.estimates(np.r_[np.ones(6), np.nan], {"k":other}, 7, 21, True)
    other[1:4] = np.nan
    assert not m.estimates(np.ones(7), {"k":other}, 7, 21, True)


def test_only_complete_14_day_windows():
    x = np.ones((2, 24))
    rows, n = m.cases(x, {"k": x}, False)
    assert len(rows) == n == 56
    assert sorted(set(r[2] for r in rows)) == list(range(1, 15))
    assert len([r for r in rows if r[:2] == (0, 10)]) == 2
