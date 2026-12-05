import numpy as np
import pytest

from tools.validation.coastal_water_budget.ledger import Ledger


XY = np.array([[0., 0.], [2., 0.], [0., 1.], [2., 1.]])
TRI = np.array([[0, 1, 2], [1, 3, 2]])


def test_constant_carrier_cancels_every_cell_and_interior():
    ledger = Ledger(XY, TRI)
    h = np.full(4, 3.)
    u = np.tile([.6, -.4], (4, 1))
    out = ledger.interval(h, u, h, u, 3600.)
    np.testing.assert_allclose(out["residual_m3"], 0, atol=1e-11)
    assert abs(out["global_internal_cancellation_m3"]) < 1e-11


def test_storage_balanced_by_uniform_depth_linear_velocity():
    ledger = Ledger(XY, TRI)
    h0, h1, seconds = np.full(4, 3.), np.full(4, 3.1), 10.
    # Constant spatial divergence scaled to average depth closes the interval.
    divergence = -.1 / seconds / 3.05
    u = XY * divergence / 2
    out = ledger.interval(h0, u, h1, u, seconds)
    np.testing.assert_allclose(out["residual_m3"], 0, atol=1e-14)


def test_simpson_integrates_time_product_and_orientation_is_irrelevant():
    h0, h1 = 3 + XY[:, 0], 4 + 2 * XY[:, 1]
    u0 = XY * [.2, -.1] + [.4, -.2]
    u1 = XY * [.5, .3] + [.1, .6]
    ledger = Ledger(XY, TRI)
    out = ledger.interval(h0, u0, h1, u1, 30)
    # Independent 5-point temporal Gauss rule, not another Simpson formula.
    x, w = np.polynomial.legendre.leggauss(5)
    integrated = sum(weight / 2 * ledger.edge_flux((1 - f) * h0 + f * h1,
                         (1 - f) * u0 + f * u1) for f, weight in zip((x + 1) / 2, w)) * 30
    np.testing.assert_allclose(out["edge_outflow_m3"], integrated, rtol=1e-14, atol=1e-13)
    np.testing.assert_allclose(out["cartesian_check_error_m3"], 0, atol=1e-13)
    reversed_out = Ledger(XY, TRI[:, ::-1]).interval(h0, u0, h1, u1, 30)
    np.testing.assert_allclose(reversed_out["residual_m3"], out["residual_m3"], atol=1e-13)


def test_bad_support_refused():
    ledger = Ledger(XY, TRI)
    h, u = np.ones(4), np.ones((4, 2))
    with pytest.raises(ValueError):
        ledger.interval(h, u, h, u, 0)
    with pytest.raises(ValueError):
        ledger.edge_flux(h * np.nan, u)
