"""Array contracts for native windows with incomplete output intervals."""

import numpy as np
import pytest
from fdmr_plugins.tidal_network import Network, Run, points_from, simulate

pytest.importorskip("fdmr_py")


@pytest.mark.parametrize("stride", [1, 2, 8])
@pytest.mark.parametrize("points", [True, False])
def test_pool_only_retains_column_counts_when_no_output_is_due(stride, points):
    # A single prescribed opening stores 500 m³ per full step after the
    # first half-step. Channel points alone retain an initial row.
    pool = (([0.0, 1.0], [1.0e6, 1.0e6]), [(0, 0.0, 0.0, 0, [])], -1)
    net = Network(1, [], [pool], [], [1], [], ["pool"], [])
    run = Run(
        0,
        5.0,
        7,
        0.5,
        stage=[(0, [0.0] * 7)],
        params=[(0, 0, [100.0] * 7)],
        initial=([0.0], [], [[0.0, 0.0]]),
    )
    z, q, e, *rest = simulate(net, run, every=stride, points=points, tolerance=1.0e-10)
    n = 7 // stride
    assert z.shape == (n, 1)
    assert q.shape == (n, 0, 2)
    assert e.shape == (n, 3)
    np.testing.assert_allclose(
        e[:, 2], 500 * (np.arange(1, n + 1) * stride - 0.5), atol=1.0e-5
    )
    if points:
        assert rest[0].volume.shape == (n + 1, 0)
    else:
        assert not rest


def test_channel_points_keep_the_initial_state_when_no_output_is_due():
    section = ([-5.0, 5.0], [50.0, 50.0], [50.0, 70.0])
    channel = (0, 1, 4000.0, 0.03, [section] * 5)
    net = Network(2, [channel], [], [], [1, 2], ["reach"], [], [])
    run = Run(
        0,
        300.0,
        3,
        0.6,
        stage=[(1, [0.0] * 3)],
        inflow=[(0, [20.0] * 3)],
        initial=([0.0, 0.0], [([0.0] * 5, [20.0] * 5)], []),
    )
    z, q, e, p = simulate(net, run, every=4, points=True)
    assert (z.shape, q.shape, e.shape) == ((0, 2), (0, 1, 2), (0, 0))
    assert p.volume.shape == (1, 1)
    assert p.volume[0, 0] == pytest.approx(1.0e6)


def test_no_channel_volume_retains_precision():
    assert points_from(np.empty((2, 0), np.float32), []).volume.dtype == np.float32
