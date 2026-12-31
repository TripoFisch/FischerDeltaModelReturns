"""Manufactured returned water, partial recovery, failed clocks and coverage."""

import unittest
from types import SimpleNamespace

import numpy as np
from storage import METHODS, blank, capacity, clock, displace, exchange, integrate
from transport_steps import directed, evolve


def plan():
    # Empty side stores at the start. The first volume loses and regains
    # water while the second supplies a steady stream of distinct composition.
    return SimpleNamespace(
        L=np.array([0]),
        R=np.array([1]),
        V=np.array([[1.0, 1.0], [0.8, 0.9], [1.0, 0.8], [1.3, 0.7]]),
        Q=np.repeat(np.array([[[0.0], [0.1]]]), 4, axis=0),
        counts=np.ones(3, dtype=int),
        block=1.0,
    )


def water(early, late, rate):
    return directed(
        np.array([0]),
        np.array([1]),
        np.array(early),
        np.array(late),
        np.array([[0.0], [rate]]),
        1.0,
        False,
    )


class Storage(unittest.TestCase):
    def test_local_is_previous(self):
        p = plan()
        init = np.array([[1.0, 4.0], [2.0, 8.0]])
        r = integrate(p, init, np.ones(2, bool))
        old = evolve(p, init, "net")
        np.testing.assert_array_equal(old.final, r.states["local"].active)
        np.testing.assert_allclose(old.other_water, r.supply - r.loss, atol=1e-13)

    def test_delay_and_return(self):
        p = plan()
        trial = integrate(p, np.array([[1.0, 4.0]]), np.array([True, False]))
        full = trial.states["full"]
        np.testing.assert_allclose(full.cap, [0.5, 0.3])
        np.testing.assert_allclose(full.water, 0.0, atol=1e-13)
        np.testing.assert_allclose(full.source, 0.0, atol=1e-13)
        np.testing.assert_allclose(full.sink, 0.0, atol=1e-13)
        np.testing.assert_allclose(full.back, [0.3, 0.0], atol=1e-13)
        np.testing.assert_allclose(full.active, [[2.2 / 1.3, 4.0]])
        np.testing.assert_allclose(trial.states["fixed"].active, full.active)
        np.testing.assert_allclose(trial.states["bank"].active, full.active)
        self.assertGreater(float(trial.states["local"].active[0, 0]), float(full.active[0, 0]))

    def test_partial(self):
        r = integrate(plan(), np.array([[2.0, 5.0]]), np.zeros(2, bool))
        s = r.states["half"]
        np.testing.assert_allclose(s.gained, [0.25, 0.0], atol=1e-13)
        np.testing.assert_allclose(s.back, [0.25, 0.0], atol=1e-13)
        np.testing.assert_allclose(s.sink, [0.05, 0.0], atol=1e-13)
        np.testing.assert_allclose(s.source, [0.05, 0.0], atol=1e-13)
        np.testing.assert_array_equal(r.states["bank"].active, r.states["local"].active)

    def test_zero_capacity(self):
        p = plan()
        p.V[:] = 1.0
        r = integrate(p, np.array([[1.0, 2.0]]), np.ones(2, bool))
        for k in ("bank", "full", "half"):
            np.testing.assert_array_equal(r.states[k].active, r.states["local"].active)
            np.testing.assert_array_equal(r.states[k].water, 0.0)

    def test_closed_store(self):
        p = plan()
        p.V = p.V[:2]
        p.Q = p.Q[:2]
        p.counts = p.counts[:1]
        r = integrate(p, np.array([[1.0, 2.0]]), np.ones(2, bool))
        s = r.states["full"]
        np.testing.assert_allclose(s.water, [0.2, 0.0], atol=1e-13)
        np.testing.assert_allclose(s.field[0], [1.0, 2.0])
        np.testing.assert_allclose(s.sink, [0.1, 0.0], atol=1e-13)
        self.assertAlmostEqual(s.summary["scalar"][0]["remaining"], 0.2)

    def test_mix_two_donors(self):
        s = blank(np.array([[3.0, 0.0]]), np.array([1.0, 0.0]))
        for donor in (3.0, 1.0):
            s.active[0, 0] = donor
            a = water([1.0, 1.0], [0.7, 1.0], 0.0)
            exchange(s, a, np.zeros(2), np.array([0.3, 0.0]), None)
        self.assertAlmostEqual(float(s.field[0, 0]), 2.0)
        s.active[0, 0] = 0.0
        exchange(s, water([0.7, 1.0], [1.0, 1.0], 0.0), np.array([0.3, 0.0]), np.zeros(2), None)
        self.assertAlmostEqual(float(s.active[0, 0]), 0.6)
        self.assertAlmostEqual(float(s.water[0]), 0.3)

    def test_constant(self):
        origin = np.array([[-2.0, -2.0], [20.0, 20.0]])
        r = integrate(plan(), origin, np.ones(2, bool))
        for key in METHODS:
            np.testing.assert_array_equal(r.states[key].active, origin)
            self.assertLess(max(s["max_imbalance"] for s in r.states[key].summary["scalar"]), 1e-13)

    def test_random_capacity(self):
        rng = np.random.default_rng(2451)
        cap = rng.uniform(0.01, 3.0, size=500)
        held = np.zeros_like(cap)
        for _ in range(100):
            q = rng.uniform(-1.0, 1.0, size=500)
            take, keep, nxt = displace(held, cap, np.maximum(q, 0.0), np.maximum(-q, 0.0))
            self.assertTrue(np.all(nxt >= 0) and np.all(nxt <= cap + 1e-12))
            np.testing.assert_allclose(nxt, held + keep - take, atol=1e-13)
            held = nxt

    def test_external_clock(self):
        p = plan()
        p.V[1, 0] = 4.0
        p.Q[:] = 0.0
        with self.assertRaisesRegex(ValueError, "external"):
            integrate(p, np.array([[1.0, 1.0]]), np.ones(2, bool))
        p.o = SimpleNamespace(left=p.L, right=p.R)
        p.counts = clock(p)
        self.assertGreater(p.counts[0], 1)
        integrate(p, np.array([[1.0, 1.0]]), np.ones(2, bool))

    def test_capacity_and_edge_shape(self):
        p = plan()
        with self.assertRaisesRegex(ValueError, "unexpected"):
            capacity(p, np.ones(2, bool), "unbounded")
        with self.assertRaisesRegex(ValueError, "edge shape"):
            integrate(p, np.ones((2, 2)), np.zeros(2))


if __name__ == "__main__":
    unittest.main()
