"""The triangle must conserve at reversals and in limiting cases."""

import json
import unittest
from itertools import combinations

import numpy as np
from assess_loop import OLDER, audit, score, versus
from circulation import MODES, NAMES, ROOT, currents, dye
from project216 import prefer


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.geo = json.loads((ROOT / "geometry.json").read_bytes())

    def test_geometry(self):
        nodes = {k: np.array(self.geo["path_rc"][k]) for k in NAMES}
        for k, v in nodes.items():
            self.assertEqual(len(set(map(tuple, v))), len(v))
            np.testing.assert_array_equal(np.max(abs(np.diff(v, axis=0)), axis=1), 1)
        for mode in ("40", "20"):
            for k in NAMES:
                b = self.geo[mode][k]
                self.assertAlmostEqual(
                    b["length_m"] * np.mean(b["area_m2"]), b["volume_m3"]
                )
                self.assertGreater(b["friction"], 0.0)
        for k in NAMES:
            self.assertLessEqual(
                self.geo["20"][k]["surface_m2"], self.geo["40"][k]["surface_m2"]
            )

    def test_still_water(self):
        net = np.zeros((3, 6))
        volume = np.ones(4) * 50.0
        for mode in MODES:
            q, head, err = currents(net, self.geo["40"], mode)
            self.assertEqual(err, 0.0)
            np.testing.assert_array_equal(q, np.zeros_like(q))
            np.testing.assert_array_equal(head, np.zeros_like(head))
        _, balance = dye(q, net, net, volume, 1)
        self.assertEqual(balance["relative_error"], 0.0)

    def test_closed_bypass(self):
        net = np.array(
            [[3.0, -1.0, -2.0, 0.0, 0.0, 0.0], [-2.0, 4.0, 1.0, -3.0, 0.0, 0.0]]
        )
        q, _, err = currents(net, self.geo["40"], "closed")
        np.testing.assert_allclose(q, [[-3.0, 0.0, -1.0, -2.0], [2.0, 0.0, 4.0, 1.0]])
        self.assertEqual(err, 0.0)

    def test_symmetric_loop(self):
        # Equal sections: the two-resistor path carries 1/sqrt(2)
        # times the direct current at equilibrium.
        geo = {k: {"inertia": 1.0, "friction": 1.0} for k in NAMES}
        net = np.array(
            [[-1.0, 0.0, 0.0, 1.0, 0.0, 0.0], [1.0, 0.0, 0.0, -1.0, 0.0, 0.0]]
        )
        q, _, _ = currents(net, geo, "steady")
        self.assertAlmostEqual(q[0, 0], np.sqrt(2) / (1 + np.sqrt(2)))
        np.testing.assert_allclose(q[1], -q[0])

    def test_tags_at_reversal(self):
        net = np.vstack(
            [
                np.tile([-1.0, 0.0, 0.0, 1.0, 0.0, 0.0], (8, 1)),
                np.tile([1.0, 0.0, 0.0, -1.0, 0.0, 0.0], (8, 1)),
            ]
        )
        q, _, _ = currents(net, self.geo["40"], "inertia")
        a, b = net.clip(0), (-net).clip(0)
        volume = np.ones(4) * 900.0
        tagged, record = dye(q, a, b, volume, 1)
        np.testing.assert_allclose(tagged.sum(axis=2), 1.0)
        self.assertGreater(tagged[0, 0, 6], 0.0)
        self.assertGreater(tagged[8, 3, 3], 0.0)
        self.assertLess(record["relative_error"], 1.0e-12)

    def test_projection_keeps_every_volume(self):
        rng = np.random.default_rng(264)
        for i, k in combinations(range(4), 2):
            j, l = sorted({0, 1, 2, 3} - {i, k})
            for _ in range(30):
                q = np.zeros(4)
                f, g = rng.random(2)
                q[[i, k, j, l]] = [f, 1 - f, -g, g - 1]
                tags = rng.dirichlet(np.ones(7), size=6)
                a, b, h, r, z = prefer(q, 1.0, tags)
                self.assertEqual((a, b, h, r), (i, k, j, l))
                src, dst = q[[i, k]], -q[[j, l]]
                table = np.outer(src, dst) + z * np.array([[1, -1], [-1, 1]])
                self.assertGreaterEqual(table.min(), -1e-14)
                np.testing.assert_allclose(table.sum(axis=0), dst)
                np.testing.assert_allclose(table.sum(axis=1), src)

    def test_projection_limits(self):
        q = [2.0, 2.0, -2.0, -2.0]
        tags = np.full((6, 7), 1 / 7)
        self.assertEqual(prefer(q, 4.0, tags)[-1], 0.0)
        tags[2:4] = np.eye(7)[:2]
        self.assertEqual(prefer(q, 4.0, tags)[-1], 1.0)
        self.assertEqual(prefer(q, 4.0, tags[[0, 1, 3, 2, 4, 5]])[-1], -1.0)
        self.assertIsNone(prefer([0.0, 2.0, -2.0, 0.0], 2.0, tags))

    def test_water_evidence(self):
        results = json.loads((ROOT / "water.json").read_bytes())
        for day in results.values():
            for item in day.values():
                self.assertLess(item["water_residual_m3_s"], 1.0e-8)
                ledger = item["tracer"]
                self.assertGreaterEqual(ledger["minimum"], -1.0e-9)
                self.assertLess(ledger["relative_error"], 1.0e-7)
                lhs = np.array(ledger["incoming_m3"]) + ledger["start_m3"]
                rhs = np.array(ledger["delivered_m3"]).sum(axis=0) + ledger["end_m3"]
                np.testing.assert_allclose(lhs, rhs, atol=1.0e-6)
                self.assertAlmostEqual(sum(item["toward264"]), 1.0)

    def test_field_checks(self):
        data = json.loads((ROOT / "results.json").read_bytes())
        self.assertEqual(set(data), {"10-18", "11-02", "11-19"})
        self.assertEqual(json.loads((ROOT / "summary.json").read_bytes()), score(data))
        self.assertEqual(
            json.loads((ROOT / "previous.json").read_bytes()), versus(data)
        )
        self.assertEqual(
            json.loads((ROOT / "routing.json").read_bytes()),
            audit(data, json.loads(OLDER.read_bytes())),
        )
        count = sum(
            v["observations"]["measured"]
            for r in data.values()
            for v in r["sites"].values()
        )
        self.assertEqual(count, 17745)
        for day in data.values():
            for mode in MODES:
                a = day["ledger"][mode]
                self.assertLess(a["closure"]["relative_error"], 1.0e-7)
                self.assertAlmostEqual(
                    sum(a["route"]["delta_kg_by_port"]), 0.0, places=7
                )
                self.assertEqual(a["route"]["substeps"], a["route"]["pool_updates"])


if __name__ == "__main__":
    unittest.main()
