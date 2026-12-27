"""Reversing a tide must never turn a tributary preference into a source."""
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.transport import Network, Transport, Water, salt_restart
from fdmr_plugins.transport.split import JunctionSplit


def crossing():
    # The first two channels feed node 0 at this tidal phase. The other
    # two leave from opposite digitised ends, as at Railroad Cut.
    net = Network(5, [0, 2, 0, 4], [1, 0, 3, 0], [100]*4, [0]*4, 0, [], [1, 2, 3, 4], 200)
    grid = SimpleNamespace(net=net, channel_ids=[10, 20, 30, 40])
    tr = Transport(net, np.full(4, 100.), conc=500.)
    return grid, tr


@pytest.mark.parametrize("flows", [(2., 8., 4., 6.), (8., 2., 4., 6.), (3., 7., 3., 7.)])
@pytest.mark.parametrize("plume", [100., 500., 900.])
def test_split_bounded_and_conservative_for_both_limiting_branches(flows, plume):
    grid, tr = crossing()
    split = JunctionSplit(grid, 10, 30, 40)
    q, rest, a, b = flows
    inflow = np.array([q, 0, -a, 0, 0, rest, 0, -b])
    mix = (q*plume + rest*500) / (q+rest)
    dm = np.zeros_like(tr.c)
    split.route(dm, inflow, [q+rest], [plume], [mix], 5.)
    i, j = split.cells
    left, right = mix + dm[i]/a, mix + dm[j]/b
    assert left == pytest.approx(500 + (plume-500)*min(q/a, 1.))
    assert right == pytest.approx(500 + (plume-500)*max(q-a, 0.)/b)
    assert np.sum(dm) == 0
    assert split.shifted == 5.*dm[i]


def test_transport_split_respects_reversal_and_unmodified_water():
    grid, tr = crossing()
    _, plain = crossing()
    tr.split = JunctionSplit(grid, 10, 30, 40)
    v = np.full(4, 100.)
    q = np.repeat([[-3.], [7.], [3.], [-7.]], 2, axis=1)
    for direction in (-1., 1.):
        for model in (tr, plain):
            model.c[:] = np.repeat([800., 500., 500., 500.], grid.net.n)
            model.step(Water(1., v, direction*q))
        np.testing.assert_equal(tr.v, plain.v)
        assert tr.mass() == pytest.approx(plain.mass())
        if direction < 0:
            np.testing.assert_equal(tr.c, plain.c)
            assert tr.split.seconds == 0
        else:
            i, j = tr.split.cells
            assert tr.c[i] > plain.c[i] and tr.c[j] < plain.c[j]
            assert tr.split.seconds == pytest.approx(1.)
            assert tr.split.shifted > 0
    with pytest.raises(ValueError, match="distinct"):
        JunctionSplit(grid, 10, 10, 40)


def test_partial_start_skips_both_split_gauges_but_preserves_independent_restart():
    grid, tr = crossing()
    t = np.arange(301)*300
    config = dict(tributary=10, preferred=30, other=40, requires=["a", "b"])
    stations = [dict(site=s, channel=c, channels=[c], length_m=0) for s, c in zip("abc", [10, 20, 30])]
    readings = [(i, 600.) for i in t[::12]]
    info = salt_restart.initialize(grid, tr, t, np.full((len(t), 4), 500.), stations,
                                   {"a": readings, "c": readings}, split=config)
    assert tr.split is None and "skipped" in info["gauges"][0]
    np.testing.assert_equal(tr.c, np.repeat([500., 500., 590., 500.], grid.net.n))
    assert info["added"] == pytest.approx(9000.)
    _, live = crossing()
    salt_restart.initialize(grid, live, t, np.full((len(t), 4), 500.), stations,
                            {s: readings for s in "abc"}, split=config)
    assert live.split.node == 0
    np.testing.assert_equal(live.c, np.repeat([590., 590., 590., 500.], grid.net.n))
