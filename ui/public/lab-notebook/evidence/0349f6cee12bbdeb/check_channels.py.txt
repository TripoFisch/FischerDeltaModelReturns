"""Wet connection, route exclusion, disjointness and conservative replay guards."""

import json
import unittest

import numpy as np
from assess216 import OLDER, audit, score
from connection import ARMS, ROOT, Wet, chord, nearest, path_length
from exclusions import crosscut
from wet216 import ANGLES, directions


class Checks(unittest.TestCase):
    def test_real_three_way_point(self):
        d = np.zeros((13, 14))
        d[4:11, 4] = 1
        d[4, 1:12] = 1
        legs = Wet(d, "short").tree([(4, 1), (4, 11), (10, 4)])
        self.assertEqual([path_length(p) for p in legs], [30.0, 70.0, 60.0])
        for p in legs:
            np.testing.assert_array_equal(p[0], [4, 4])

    def test_no_corner_crossings(self):
        d = np.eye(5)
        self.assertIsNone(Wet(d, "short").tree([(0, 0), (2, 2), (4, 4)]))

    def test_unique_endpoints(self):
        with self.assertRaises(ValueError):
            Wet(np.ones((5, 5)), "deep").tree([(1, 1), (1, 1), (3, 3)])
        self.assertIsNone(nearest(np.zeros((3, 3)), np.arange(3), np.arange(3), (1, 2)))

    def test_physical_bearing(self):
        path = np.array([[2.0, 4.0], [2.0, 5.0], [1.0, 6.0], [0.0, 6.0]])
        np.testing.assert_allclose(chord(path, 5), [1, 0])
        np.testing.assert_allclose(
            chord(path, path_length(path)), [1 / np.sqrt(2.0)] * 2
        )
        self.assertIsNone(chord(path, 35.0))

    def test_crosscut_keeps_other_arm(self):
        a = np.zeros((15, 15), bool)
        a[5:8, :] = True
        a[10:12, :] = True
        cut = crosscut(a, (6, 4), (1.0, 0.0))
        self.assertEqual(cut.sum(), 9)
        self.assertFalse(cut[10:].any())

    def test_paths_dont_share_ground(self):
        evidence = json.loads((ROOT / "tree.json").read_bytes())
        for mask in evidence["masks"].values():
            for name, r in mask["tests"].items():
                if "problem" in r:
                    continue
                samples = set()
                roots = set()
                for n in ARMS:
                    seg = r["arms"][n]
                    path = np.array(seg["path_rc"])
                    roots.add(tuple(path[0]))
                    self.assertFalse(seg["touches_edge"])
                    self.assertAlmostEqual(seg["length_m"], path_length(path))
                    cells = set(map(tuple, path[1:]))
                    self.assertFalse(cells & samples)
                    samples.update(cells)
                    np.testing.assert_array_equal(
                        path[-1], mask["anchors"][name.split("-")[-1]][ARMS.index(n)]
                    )
                self.assertEqual(len(roots), 1)
        for key, a in directions(evidence).items():
            np.testing.assert_array_equal(a, ANGLES[key])
            np.testing.assert_allclose(np.diag(a), [-1, -1, -1, 0])

    def test_excluded_cell_stays_out(self):
        data = json.loads((ROOT / "exclude.json").read_bytes())
        for row in data.values():
            self.assertFalse(
                set(map(tuple, row["north"])) & set(map(tuple, row["south"]))
            )
            for key, r in row["variants"].items():
                for arm in r.get("arms", {}).values():
                    if key == "both":
                        self.assertFalse(arm["intersects"])
                    self.assertNotIn(key, arm["intersects"])

    def test_shallow_sill(self):
        from shoals import candidate, limits

        layer = np.ones((7, 9)) * 3.0
        layer[:, 4] = 0.0
        layer[4, 4] = 1.14
        anchors = [(2, 2), (5, 1), (3, 6)]
        best = limits(layer, anchors, 0)
        self.assertEqual(best["264-265"], 3.0)
        self.assertEqual(best["264-265-268"], 1.14)
        tr = candidate(layer, anchors[1], anchors[2], best["265-268"])
        self.assertEqual(tr["restricting_rc"], [[4, 4]])

    def test_shoal_evidence(self):
        shoal = json.loads((ROOT / "shoals.json").read_bytes())
        for row in shoal.values():
            for k, v in row["fixed_m"].items():
                self.assertGreaterEqual(row["within100_m"][k], v)
                if "local_m" in row:
                    self.assertLessEqual(row["local_m"][k], v)
            self.assertGreaterEqual(row["fixed_m"]["264-265"], 1.5)
            self.assertLess(row["fixed_m"]["264-265-268"], 1.5)

    def test_site_evidence(self):
        data = json.loads((ROOT / "results.json").read_bytes())
        metrics = json.loads((ROOT / "summary.json").read_bytes())
        checks = json.loads((ROOT / "routing.json").read_bytes())
        self.assertEqual(metrics, score(data))
        self.assertEqual(checks, audit(data, json.loads(OLDER.read_bytes())))
        count = sum(
            v["observations"]["measured"]
            for r in data.values()
            for v in r["sites"].values()
        )
        self.assertEqual(count, 17745)
        self.assertEqual(set(data), {"10-18", "11-02", "11-19"})
        for item in data.values():
            for key, ledger in item["ledger"].items():
                self.assertLess(ledger["closure"]["relative_error"], 1.0e-7)
                if key == "original":
                    continue
                a = ledger["route"]
                self.assertEqual(a["substeps"], a["pool_updates"])
                self.assertLess(a["max_balance_g"], 1.0e-5)
                self.assertAlmostEqual(sum(a["delta_kg_by_port"]), 0.0, places=7)
                if key in ANGLES:
                    np.testing.assert_array_equal(ANGLES[key], a["alignment"])


if __name__ == "__main__":
    unittest.main()
