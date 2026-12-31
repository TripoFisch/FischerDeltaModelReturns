"""Targeted checks for tagged, limiting and no-contrast source modes."""
from __future__ import annotations

from types import SimpleNamespace
import unittest

import numpy as np

import terminal as t


class TestPorts(unittest.TestCase):
    def test_forcing(self):
        source = t.driver.Sources({"head": np.array([6., 7., 8., 9.]), "other": np.arange(4.)},
                                  {0: np.arange(4.)}, ["head", "other"])
        prior = np.array([3., 4.])
        self.assertIs(t.forcing("control", source, "head", prior, 1), source)
        tag = t.forcing("tag", source, "head", prior, 1)
        self.assertEqual(set(tag.conc), {"head"})
        self.assertEqual(tag.boundary, {})
        np.testing.assert_array_equal(tag.conc["head"], [0, 0, 1, 1])
        for arm, expected in (("return", [6., 7., 3., 4.]), ("fresh", [6., 7., 0., 0.])):
            changed = t.forcing(arm, source, "head", prior, 1)
            np.testing.assert_array_equal(changed.conc["head"], expected)
            self.assertIs(changed.conc["other"], source.conc["other"])
            self.assertIs(changed.boundary, source.boundary)
        np.testing.assert_array_equal(source.conc["head"], [6., 7., 8., 9.])
        with self.assertRaises(ValueError):
            t.forcing("?", source, "head", prior, 1)

    def test_flux(self):
        net = SimpleNamespace(up=np.array([0]), down=np.array([1]), is_boundary=[False, False], open_node=[])
        g = SimpleNamespace(net=net, node_ids=[151, 152], qext_pool=np.full(3, False),
                            qext_at=np.zeros(3, int), qext_names=["bc_151", "dicu_div_151", "dicu_seep_151"])
        q = 3 * .3048**3
        v = np.array([[q, 0, 0], [q, -.1, -.01], [q, 0, -.01]])
        water = SimpleNamespace(qext=v, flow=v.sum(axis=1)[:, None, None])
        data, err = t.terminal(g, water, 0, 0, 2)
        self.assertLess(err, 1e-11)
        self.assertLess(data["flow"][0], 0)
        self.assertGreater(data["flow"][1], 0)
        net.open_node = [0]
        with self.assertRaisesRegex(ValueError, "other connections"):
            t.terminal(g, water, 0, 0, 2)
        net.open_node = []
        water.flow[1] += .01
        with self.assertRaisesRegex(ValueError, "local water"):
            t.terminal(g, water, 0, 0, 2)
        v[1, 1] = .01
        with self.assertRaisesRegex(ValueError, "source or diversion sign"):
            t.terminal(g, water, 0, 0, 2)


if __name__ == "__main__":
    unittest.main()
