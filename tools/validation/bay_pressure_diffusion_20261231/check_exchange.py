"""Analytic vertical heat, conservation and deliberately adverse bottom cases."""

import unittest
from types import SimpleNamespace

import numpy as np
from exchange_kernel import (
    ALL,
    FLOOR,
    contact,
    diffusivity,
    exposure,
    implicit,
    return_to_middle,
    turnover,
)
from exchange_step import integrate
from scipy.linalg import expm
from surface import WATER_RHO_CP


def simple(steps=8):
    return SimpleNamespace(
        L=np.arange(3),
        R=np.arange(3) + 1,
        V=np.ones((2, 4)),
        Q=np.zeros((2, 2, 3)),
        counts=np.array([steps]),
        block=1.0,
    )


def manufactured(plan, heat=100.0, degree=0.0):
    initial = np.array([[10.0] * 4, [12.0, 11.0, 10.0, 9.0]])
    return integrate(
        plan,
        initial,
        np.ones(4) / 4,
        np.ones(1),
        np.array([heat]),
        np.zeros((2, 1)),
        np.full((1, 3, 3, 1), degree),
        False,
    )


def gradients(rho, wind=3.0, bed=0.0001, square=0.01):
    return diffusivity(
        np.array([4.0]),
        np.full((3, 1), square),
        np.array(rho, dtype=float)[:, None],
        np.ones(4) / 4,
        np.array([wind]),
        np.array([bed]),
    )


class VerticalExchange(unittest.TestCase):
    def test_dense_solution(self):
        rng = np.random.default_rng(1189)
        for _ in range(30):
            water = rng.uniform(0.1, 4.0, (4, 5))
            q = 10.0 ** rng.uniform(-4.0, 3.0, (3, 5))
            old = rng.normal(size=(4, 5))
            new, transfer, residual, excess = implicit(old, water, q)
            self.assertLess(residual, 1.0e-11)
            self.assertLess(excess, 1.0e-11)
            for j in range(5):
                A = np.diag(water[:, j])
                for i, z in enumerate(q[:, j]):
                    A[i : i + 2, i : i + 2] += z * np.array([[1.0, -1.0], [-1.0, 1.0]])
                expected = np.linalg.solve(A, water[:, j] * old[:, j])
                np.testing.assert_allclose(new[:, j], expected, rtol=1e-10, atol=1e-11)
                self.assertAlmostEqual(
                    float(transfer[j]), float(water[3, j] * (new[3, j] - old[3, j])), places=10
                )

    def test_convergent_heat_step(self):
        rate = np.diag([-1.0, -2.0, -2.0, -1.0]) + np.diag(np.ones(3), 1) + np.diag(np.ones(3), -1)
        initial = np.array([[1.0], [0.0], [0.0], [0.0]])
        expected = expm(rate) @ initial
        errors = []
        for n in (8, 16, 32):
            field = initial
            for _ in range(n):
                field, _, _, _ = implicit(field, np.ones((4, 1)), np.full((3, 1), 1.0 / n))
            self.assertAlmostEqual(float(field.sum()), 1.0)
            errors.append(np.linalg.norm(field - expected))
        self.assertLess(errors[1], 0.56 * errors[0])
        self.assertLess(errors[2], 0.56 * errors[1])

    def test_no_heat_no_change(self):
        plan = simple()
        plan.Q[:, 0, :] = 0.4
        trial = manufactured(plan, 0.0, 0.5)
        np.testing.assert_array_equal(trial.values[2:], 0.0)
        for k in ALL:
            self.assertEqual(trial.terms[k]["ending"][0], 0.0)

    def test_surface_only(self):
        raw = manufactured(simple(), heat=-200.0)
        for key in (
            "surface",
            "diffusion",
            "wind",
            "contact",
            "locked_surface",
            "locked_diffusion",
        ):
            values = raw.values[raw.keys.index(key)]
            np.testing.assert_allclose(values, [-200.0 / WATER_RHO_CP, 0.0, 0.0, 0.0], atol=1e-14)
        mixed = raw.values[raw.keys.index("mixed")]
        np.testing.assert_allclose(mixed, np.ones(4) * (-50.0 / WATER_RHO_CP), atol=1.0e-14)

    def test_diffusion_alone(self):
        trial = manufactured(simple(), degree=0.5)
        amount = trial.terms["diffusion"]
        self.assertGreater(amount["diffusive"][0], 0.0)
        self.assertAlmostEqual(amount["ending"][0], amount["diffusive"][0], places=12)
        locked = trial.terms["locked_diffusion"]
        self.assertAlmostEqual(locked["ending"][0], 0.0)
        self.assertAlmostEqual(locked["return"][0], locked["diffusive"][0])
        for name in ALL:
            self.assertAlmostEqual(
                float(trial.values[trial.keys.index(name)].sum()), 100.0 / WATER_RHO_CP
            )

    def test_vertical_advection_survives_zero_diffusivity(self):
        plan = simple()
        plan.Q[:, 0, :] = 1.0
        trial = manufactured(plan, heat=-100.0)
        surface = trial.terms["surface"]
        self.assertLess(surface["vertical"][0], 0.0)
        self.assertLess(surface["ending"][0], 0.0)
        locked = trial.terms["locked_surface"]
        self.assertEqual(locked["ending"][0], 0.0)
        self.assertGreater(locked["gross_return"][0], 0.0)
        self.assertGreater(locked["uphill_increment"][0], 0.0)
        self.assertAlmostEqual(locked["direct"][0], 0.0)

    def test_forced_uphill(self):
        water = np.ones((4, 2))
        initial = np.array([[12.0, 9.0], [11.0, 10.0], [10.0, 11.0], [9.0, 12.0]])
        delta = np.array([[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.1, -0.1]])
        energy = (delta * water).sum(axis=0)
        forced, uphill, opposed, beyond = return_to_middle(delta, water, initial)
        np.testing.assert_array_equal(delta[3], 0.0)
        np.testing.assert_allclose((delta * water).sum(axis=0), energy)
        np.testing.assert_allclose(forced, [0.1, -0.1])
        np.testing.assert_allclose(uphill, [0.1, 0.1])
        np.testing.assert_allclose(beyond, uphill)
        np.testing.assert_allclose(opposed, [0.0, 0.0])

    def test_crossing_after_equalization(self):
        water = np.ones((4, 1))
        delta = np.array([[0.0], [0.0], [0.0], [1.0]])
        _, opposed, _, beyond = return_to_middle(delta, water, np.zeros_like(delta))
        self.assertEqual(opposed[0], 0.0)
        self.assertEqual(beyond[0], 1.0)

    def test_neutral_and_stratified(self):
        neutral = gradients([1000.0] * 4)
        stable = gradients([1000.0, 1005.0, 1010.0, 1015.0])
        self.assertTrue(np.all(stable.full < neutral.full))
        self.assertTrue(np.all(neutral.full > neutral.wind))
        still = gradients([1000.0, 1005.0, 1010.0, 1015.0], square=0.0)
        np.testing.assert_allclose(still.full, FLOOR, atol=1.0e-12)
        calm = gradients([1000.0] * 4, wind=0.0, bed=0.0)
        np.testing.assert_allclose(calm.full, 0.0001 + FLOOR)

    def test_stress_calm(self):
        zero = gradients([1000.0] * 4, bed=0.0)
        np.testing.assert_array_equal(zero.wind, zero.full)

    def test_time_and_distance(self):
        rate = gradients([1000.0] * 4)
        no_time = np.zeros((4, 1))
        np.testing.assert_allclose(exposure(rate, np.array([4.0]), no_time), FLOOR)
        short = exposure(rate, np.array([4.0]), np.ones((4, 1)))
        long = exposure(rate, np.array([4.0]), np.full((4, 1), 100000.0))
        deep = exposure(rate, np.array([14.0]), np.ones((4, 1)))
        self.assertTrue(np.all(short > deep) and np.all(long > short))
        self.assertTrue(np.all(long <= rate.full + 1.0e-15))

    def test_vertical_links_excluded_from_turnover(self):
        p = simple()
        p.block = 1800.0
        p.Q[:, 0, :] = 100.0
        np.testing.assert_array_equal(turnover(p, p.V[0], 0, 1), np.full((4, 1), 900.0))
        p.L = np.array([0, 2, 4, 6, 0, 1])
        p.R = np.array([1, 3, 5, 7, 2, 3])
        p.Q = np.zeros((2, 2, 6))
        p.Q[:, 0] = [2.0, 1.0, 0.0, 4.0, 50.0, 80.0]
        np.testing.assert_array_equal(
            turnover(p, np.ones(8), 0, 2), np.repeat([[1.0], [2.0], [900.0], [0.5]], 2, axis=1)
        )

    def test_bed_clock_refuses_future(self):
        p = simple()
        p.block = 1800.0
        bundle = SimpleNamespace(wind=np.array([2.0]), info={"stress_intervals": [4]})
        with self.assertRaisesRegex(ValueError, "future"):
            contact(p, np.array([[10.0] * 4, [15.0] * 4]), bundle, np.ones(1), np.ones(4) / 4, 0)

    def test_invalid_exchange(self):
        with self.assertRaisesRegex(ValueError, "invalid implicit"):
            implicit(np.ones((4, 1)), np.ones((4, 1)), -np.ones((3, 1)))
        with self.assertRaisesRegex(ValueError, "mixing inputs"):
            gradients([1000.0] * 4, bed=-1.0)


if __name__ == "__main__":
    unittest.main()
