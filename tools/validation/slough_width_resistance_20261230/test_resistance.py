"""Small independent checks of the signed resistance and memory budgets."""
import numpy as np
import pytest

from resistance import MODES, prepare, solve, close, budget
from test_shear import reach


def system(scale=1.):
    g = reach()
    g["codes"] = np.array([11, 12])
    p = {"widths_m": [70, 70, 75, 80, 80], "forward_reverse": [.3*scale, .1*scale], "reasons": []}
    return g, {"stations": {"11": {"profiles": {k: p for k in ("0.5", "1.0", "2.0")}}}}


def test_delay_leaves_steady_flow_unchanged():
    g, bank = system()
    ix, b, st, mem, tau, _ = prepare(g, "delay", bank)
    q = np.full(len(ix), 21.)
    v, s, loss, _ = close(q, np.eye(1), q, st, mem, tau)
    np.testing.assert_allclose(v, q)
    np.testing.assert_allclose(s, q)
    np.testing.assert_allclose(loss, 0., atol=1.e-12)
    w, energy, dissip, diff = budget(v, q, s, b, st, mem, tau)
    assert w == pytest.approx(dissip) and energy == 0. and abs(diff) < 1.e-12


def test_no_negative_physical_drag():
    g, bank = system(100.)
    with pytest.raises(AssertionError):
        prepare(g, "depart", bank)


@pytest.mark.parametrize("mode", MODES)
def test_changing_sign_and_mirrored_profile(mode):
    g, bank = system()
    q = np.cos(np.arange(301)[:, None] / 14.) * np.array([70., 90.])
    p = np.arange(2)
    a, checks = solve(g, q, p, g["fractions"], mode, bank)
    bank["stations"]["11"]["profiles"]["1.0"]["forward_reverse"].reverse()
    b, _ = solve(g, -q, p, g["fractions"], mode, bank)
    np.testing.assert_allclose(a, -b, atol=1.e-10)
    w, change, lost, numerical = checks["energy_GJ"]
    assert checks["safe"] and lost > 0 and numerical >= -1.e-12
    assert w == pytest.approx(change + lost + numerical, abs=1.e-10)
    assert a.any() == (mode != "identity")
    if mode == "delay":
        assert numerical > 0 and abs(change) > 0


def test_zero_eligible_channels():
    g, bank = system(0.)
    q = np.full((31, 2), 45.)
    result, checks = solve(g, q, np.arange(2), g["fractions"], "depart", bank)
    assert not result.any() and checks["iterations"] == 0 and checks["safe"]
