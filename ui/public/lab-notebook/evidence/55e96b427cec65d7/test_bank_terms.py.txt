import numpy as np
import pytest

from bank_terms import MODES, nonlinear, solve, terms
from test_shear import reach


def test_scalar_expansion_implicit_solution():
    for q in (-120., 0., 60.):
        scale = 1500.
        k = np.array([[3.e-6, 1.e-6]])
        head, steps = nonlinear(np.array([q]), np.array([[scale]]), k)
        c = k[0, int(q < 0)] * scale
        exact = np.sign(q) * (np.sqrt(1 + 4 * c * abs(q)) - 1) / (2 * c)
        assert steps < 12 and np.isclose(q - scale * head[0], exact)


@pytest.mark.parametrize("mode", MODES)
def test_closed_network_reversal(mode):
    net = reach()
    net["codes"] = np.array([1, 2])
    sample = {"widths_m": [90., 80., 100., 110., 80.], "reasons": [], "forward_reverse": [.4, .2]}
    available = {key: sample for key in ("0.5", "1.0", "2.0")}
    skipped = dict(available)
    skipped["0.5"] = dict(sample, reasons=["gaps"])
    bank = dict(stations={"1": dict(profiles=available), "2": dict(profiles=skipped)})
    channels, e, k = terms(net, mode, bank)
    assert channels == [1] and not e[1] and not k[1].any()
    q = np.cos(np.arange(301)[:, None] / 15.) * np.array([60., 65.])
    a, check = solve(net, q, np.arange(2), net["fractions"], e, k)
    b, _ = solve(net, -q, np.arange(2), net["fractions"], e, k[:, ::-1])
    np.testing.assert_allclose(a, -b, atol=1.e-12)
    assert check["safe"] and check["mass"] < 1.e-10 and check["momentum"] < 1.e-10
    assert (check["dissipated_GJ"] > 0.) == (mode not in ("identity", "inertia"))
    assert a.any() == (mode != "identity")
