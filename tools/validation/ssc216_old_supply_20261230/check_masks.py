"""Check that the channel partition is exclusive and interventions stay put."""

from types import SimpleNamespace

import numpy as np
import pytest
from separate import MODES, allowed, areas


def sample():
    net = SimpleNamespace(
        up=np.array([0, 1, 2, 3, 4]),
        down=np.array([1, 2, 3, 4, 1]),
        n=np.array([1, 2, 3, 1, 1]),
        length=np.arange(1, 6),
    )
    return SimpleNamespace(
        net=net, channel_ids=[2, 9, 4, 5, 8], node_ids=[5, 6, 7, 8, 9]
    )


def test_masks():
    g = sample()
    _, ports, mask = areas(g, 9)
    assert ports["up"] == {"node": 6, "arms": [2, 8]}
    assert ports["down"] == {"node": 7, "arms": [4]}
    assert not allowed(MODES[0], mask).any()
    assert allowed("both", mask).all()
    np.testing.assert_array_equal(sum(mask), np.ones(5))
    np.testing.assert_array_equal(
        allowed("down_only", mask) & allowed("up_only", mask), allowed(MODES[5], mask)
    )
    np.testing.assert_array_equal(
        allowed(MODES[3], mask), allowed(MODES[1], mask) | allowed(MODES[2], mask)
    )
    with pytest.raises(ValueError):
        allowed("unregistered", mask)


def test_parallel_refusal():
    g = sample()
    g.net.up[4] = 2
    with pytest.raises(ValueError):
        areas(g, 9)
    g.net.down[1] = 1
    with pytest.raises(ValueError):
        areas(g, 9)


def test_composite_identifier():
    g = sample()
    g.channel_ids[-1] = (8, 1)
    _, ports, _ = areas(g, 9)
    assert ports["up"]["arms"] == [2, (8, 1)]
