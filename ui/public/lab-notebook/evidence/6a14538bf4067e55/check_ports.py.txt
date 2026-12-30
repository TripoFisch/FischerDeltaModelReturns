"""Test the stage solver limits, independent water closure and all station controls."""

import json
import unittest

import assess_loop
import numpy as np
from assess_ports import against_loop, parameters
from stage_ports import DATES, DT, MODES, TESTS, hydraulic, inverse, participation
from strip_sections import NAMES, ROOT, strips


class TestPorts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geom = json.loads((ROOT / "sections.json").read_bytes())

    def test_quadratic(self):
        for h in (-2.0, -1.0e-20, 0.0, 1.0e-20, 1.0, 15.0):
            x = inverse(h, 4.0e-5, 0.03)
            self.assertAlmostEqual(x * 4.0e-5 + 0.03 * x * abs(x), h, places=12)

    def test_still(self):
        for mode in MODES:
            q, a, f, r = hydraulic(
                np.zeros((4, 3)), np.zeros((4, 6)), self.geom["40"], mode
            )
            for v in (q, a, f):
                np.testing.assert_allclose(v, 0.0, atol=1.0e-10)
            self.assertAlmostEqual(r["dissipated_J"], 0.0)

    def test_symmetric(self):
        # With identical paths, equal heads and fixed pool inflow, a third goes each way.
        geo = {k: {"inertia": DT, "friction": 1.0} for k in NAMES}
        old = np.zeros((10, 6))
        old[:, 3] = 6.0
        q, a, f, _ = hydraulic(np.zeros((10, 3)), old, geo, "wide")
        np.testing.assert_allclose(f[:, :3], -2.0)
        np.testing.assert_allclose(q[:, 1], 0.0)
        np.testing.assert_allclose(a, np.r_[6.0, np.full(9, 4.0)])

    def test_free_pool(self):
        # Equal port pressure forces the same inward flow on three congruent paths.
        geo = {k: {"inertia": DT, "friction": 1.0} for k in NAMES}
        q, a, f, _ = hydraulic(np.full((1, 3), 6.0), np.zeros((1, 6)), geo, "pool")
        np.testing.assert_allclose(q, [[-2.0, 0.0, 2.0, 2.0]])
        np.testing.assert_allclose(f, [[2.0, 2.0, 2.0, -6.0, 0.0, 0.0]])
        np.testing.assert_array_equal(a, [0.0])

    def test_odd_current(self):
        stage = np.random.default_rng(416).normal(0.0, 0.02, size=(15, 3))
        x = np.zeros((15, 6))
        x[:, 3] = np.linspace(-1.0, 2.0, 15)
        for mode in MODES:
            a = hydraulic(stage, x, self.geom["100"], mode)
            b = hydraulic(-stage, -x, self.geom["100"], mode)
            for i in range(3):
                np.testing.assert_allclose(a[i], -b[i], atol=1e-8)

    def test_strip(self):
        path = np.column_stack([np.zeros(11, int), np.arange(11)])
        wet = np.ones((2, 11)) * 2
        mask = np.ones_like(wet, bool)
        mask[:, -1] = False
        r = strips(path, {"width_m": [20.0], "area_m2": [40.0]}, wet, mask, 0.03)
        self.assertAlmostEqual(
            r["parallel_friction"], 100.0 / (20.0 * 2 ** (5.0 / 3.0) / 0.03) ** 2
        )

    def test_agreement(self):
        x = np.tile([1.0, -1.0, 1.0, -1.0, 0.0, 0.0], (3, 1))
        y = x.copy()
        y[0, 1] *= -1.0
        y[2, 0] = 0.0
        ok, row = participation(y, x)
        np.testing.assert_array_equal(ok, [False, True, False])
        self.assertEqual(row, {"eligible_steps": 3, "same_steps": 1})

    def test_water(self):
        w = json.loads((ROOT / "water.json").read_bytes())
        self.assertEqual(set(w), set(DATES))
        for d in w.values():
            self.assertEqual(set(d), set(MODES))
            self.assertEqual(d["wide"], d["unguarded"])
            for r in d.values():
                self.assertLess(r["water_residual_m3_s"], 1e-7)
                self.assertLess(r["head_residual_m"], 1e-9)
                self.assertGreater(r["dissipated_J"], 0.0)
                self.assertLess(r["tracer"]["relative_error"], 1e-7)
                self.assertGreaterEqual(r["tracer"]["minimum"], -1e-9)
                self.assertAlmostEqual(sum(r["toward264"]), 1.0)

    def test_controls(self):
        data = json.loads((ROOT / "results.json").read_bytes())
        with parameters():
            for name, record in (
                ("summary", assess_loop.score(data)),
                ("previous", assess_loop.versus(data)),
                ("forced", against_loop(data)),
                (
                    "routing",
                    assess_loop.audit(data, json.loads(assess_loop.OLDER.read_bytes())),
                ),
            ):
                self.assertEqual(
                    record, json.loads((ROOT / (name + ".json")).read_bytes())
                )
        self.assertEqual(
            sum(
                s["observations"]["measured"]
                for d in data.values()
                for s in d["sites"].values()
            ),
            17745,
        )
        for d in data.values():
            for m in TESTS:
                r = d["ledger"][m]
                self.assertLess(r["closure"]["relative_error"], 1.0e-7)
                self.assertAlmostEqual(
                    sum(r["route"]["delta_kg_by_port"]), 0.0, places=7
                )
                self.assertEqual(r["route"]["substeps"], r["route"]["pool_updates"])


if __name__ == "__main__":
    unittest.main()
