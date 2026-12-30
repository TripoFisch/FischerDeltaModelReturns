"""The operated layers share water but have distinct inputs and budgets."""
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.transport import Network, Transport, state
from fdmr_plugins.transport import surface_exchange as sx


def column():
    net = Network(2, [0], [1], [100.], [0.], pools=1, openings=[(0, 1)], boundary_nodes=[0])
    grid = SimpleNamespace(net=net, t0=0, dt=300, channel_ids=[1], qext_names=[],
                           qext_pool=np.array([], bool), qext_at=np.array([], int))
    # Water leaving the channel enters a pool and returns on reversal.
    q = np.array([0., 0., .1, .1, 0., -.1, -.1])
    water = state.State(0, 300, np.tile(q[:, None, None], (1, 1, 2)), np.full((7, 1), 2000.),
                        500. + 300 * q.cumsum()[:, None], q[:, None], np.empty((7, 0)))
    profile = ([0., 2.], [10., 10.], [10., 14.])
    channels = [(0, 1, 100., .025, [profile, profile])]
    stages = [np.full((7, 2), 2.)]
    return grid, water, channels, stages


PARAMS = dict(sed_settling=.00025, sed_tau_erosion=.13, ero_coef=.0001,
              sed_deposit_always=True, sed_bed_initial=0)
SITE = dict(lat=38., long=121.6, elev=5.)


def test_reversing_bed():
    g, water, ch, z = column()
    geometry = sx.sections(ch, z, water)
    assert geometry.surface[0, 0] == 1000 and geometry.perimeter[0, 0] == 14
    for direction in (1, -1):
        tr = Transport(g.net, water.volume[0], water.pool_volume[0], 10.)
        bed = sx.FineBed(PARAMS, g.net)
        initial = tr.mass()
        bed.step(1, tr, geometry, np.zeros((1, 2)), 300)
        expected = 10. * np.exp(-.00025 * 300 / 2)
        np.testing.assert_allclose(tr.c, expected)
        inventory = bed.bed.sum()
        assert inventory == pytest.approx((10. - expected) * 2.)
        bed.step(2, tr, geometry, np.full((1, 2), direction * 80.), 300)
        assert bed.eroded == pytest.approx(inventory)
        assert np.min(bed.bed) >= 0
        assert tr.mass() + 1000 * bed.bed.sum() == pytest.approx(initial)


def test_heat_budget():
    g, w, ch, z = column()
    geometry = sx.sections(ch, z, w)
    for sign in (1, -1):
        tr = Transport(g.net, w.volume[0], w.pool_volume[0], 15.)
        initial = tr.mass()
        air = 15 + sign * 14
        wx = dict(air_temperature=[air], dew_point=[air-1], wind_speed=[5.], cloud_cover=np.array([0.]))
        atmosphere = sx.Atmosphere(wx, np.array([0]), SITE)
        atmosphere.sun = np.array([800. if sign > 0 else 0.])
        atmosphere.step(0, tr, geometry, None, 300)
        assert sign * (tr.mass() - initial) > 0
        assert tr.mass() - initial == pytest.approx(atmosphere.transferred)
        assert tr.cp[0] == 15.


def test_passive_pool_and_clock():
    g, w, ch, z = column()
    times = oq.clock_of(g, w)
    src = oq.qd.Sources({}, {0: np.full(len(times), 10.)}, [])
    passive = SimpleNamespace(transferred=0., step=lambda *_: None, budget=dict)
    inputs = src, 10., passive
    layer, budget = oq.carry("ssc", g, w, times, None, inputs)
    np.testing.assert_allclose(layer.channels, 10.)
    np.testing.assert_allclose(layer.pools, 10.)
    assert budget["relative_error"] < 1e-12
    with pytest.raises(ValueError, match="misaligned"):
        oq.carry("ssc", g, w, [0, 601], None, inputs)
    # A missing withdrawer at a junction must trigger the budget gate.
    w.opening_flow[4, 0] = -.5
    with pytest.raises(ValueError, match="budget failed"):
        oq.carry("ssc", g, w, times, None, inputs)


def test_issue_and_partial_layers(tmp_path):
    g, w, ch, z = column()
    cfg = {"temperature": dict(inflows={}, scalars=SITE), "sediment": dict(inflows={}, scalars=PARAMS)}
    path = tmp_path / oq.INPUT
    result = SimpleNamespace(grid=g, water=w, times=np.array([0, 900, 1800]), checks={})
    assert oq.calculate(cfg, path, 900, result, ch, z) == {}
    src = {"sea": [15.] * 3}
    wx = {k: [v] * 3 for k, v in dict(air_temperature=22., dew_point=8., wind_speed=3., cloud_cover=.1).items()}
    flow = w.flow.copy()
    oq.write_inputs(tmp_path, 0, 900, wx, src, src)
    with pytest.raises(ValueError, match="different issue"):
        oq.calculate(cfg, path, 1800, result, ch, z)
    layers = oq.calculate(cfg, path, 900, result, ch, z)
    assert set(layers) == {"temperature", "ssc"}
    assert layers["ssc"].channels[2, 0] < 15 and layers["ssc"].pools[2, 0] < 15
    assert layers["temperature"].channels[2, 0] != 15
    for field in layers:
        assert result.checks["operated_quality"][field]["relative_error"] < 1e-12
    np.testing.assert_array_equal(w.flow, flow)
    for bad in (None, {"sea": [1.]}, {"sea": [-1.] * 3}):
        oq.write_inputs(tmp_path, 0, 900, wx, src, bad)
        assert set(oq.calculate(cfg, path, 900, result, ch, z)) == {"temperature"}
        assert "unavailable" in result.checks["operated_quality"]["ssc"]
    oq.write_inputs(tmp_path, 0, 900, {}, src, src)
    assert set(oq.calculate(cfg, path, 900, result, ch, z)) == {"ssc"}
