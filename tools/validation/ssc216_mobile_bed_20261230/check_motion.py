from types import SimpleNamespace

import numpy as np
from movable import Paths


def fixture():
    # Reach 0 has two cells. Reaches 1 and 2 both leave its ending node.
    # Reach 3 is disconnected, with distinct terminal nodes.
    model = SimpleNamespace(
        up=np.array([0, 1, 1, 4]),
        down=np.array([1, 2, 3, 5]),
        nodes=6,
        channel_of=np.array([0, 0, 1, 2, 3]),
        n=np.array([2, 1, 1, 1]),
        cells=5,
        first=np.array([0, 2, 3, 4]),
        dx=np.ones(5),
    )
    return Paths(model, 0)


def arrive(mass, flow, open_path=True, sweeps=1):
    paths = fixture()
    y = paths.move(
        np.asarray(mass, float),
        np.ones(5) * np.log(2),
        1.0,
        np.repeat(np.array(flow, float)[:, None], 2, axis=1),
        open_path,
        sweeps,
    )
    np.testing.assert_allclose(y.sum(), sum(mass))
    return y, paths


def test_branch_and_closed():
    stock = [0, 8, 0, 0, 4]
    q = [4, 3, 1, 20]
    y, p = arrive(stock, q)
    np.testing.assert_allclose(y, [0, 4, 3, 1, 4])
    assert p.exported == 4 and p.imported == 0.0
    np.testing.assert_allclose(arrive(stock, q, False)[0], stock)
    np.testing.assert_allclose(arrive(stock, [4, 0, 0, 0])[0], stock)


def test_interior_still_and_reverse():
    y, p = arrive([0, 2, 2, 4, 0], [-4, -3, -1, 0])
    np.testing.assert_allclose(y, [1, 4, 1, 2, 0])
    assert p.imported == 3
    np.testing.assert_allclose(arrive([0] * 5, [0] * 4)[0], 0.0)
    q = arrive([4, 0, 0, 0, 0], [1, 1, 0, 0], True, 2)[0]
    assert np.isclose(q[0], 2) and q[2] > 0


def test_archive_precision_receivers():
    g = fixture()
    q = np.repeat(np.array([3, 1, 2, 0], dtype=np.float32)[:, None], 2, axis=1)
    x = g.move(
        np.asarray([0.0, 800.0, 0.0, 0.0, 0.0]), np.ones(5) * np.log(2), 1.0, q, True, 1
    )
    np.testing.assert_allclose(x, [0, 400, 400 / 3, 800 / 3, 0], atol=1e-10, rtol=1e-12)
