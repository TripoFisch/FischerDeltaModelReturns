import unittest
from unittest.mock import patch

import numpy as np
import rhine
from rhine import network

from coastal_checks import KB, check
from evaluate import assess, read
from waves import G, local_sea, speeds, transform
from wedge import branch, layer_means, lengthen


class Physics(unittest.TestCase):
    def test_dispersion(self):
        d = np.geomspace(0.15, 40.0, 20)
        t = np.linspace(2.0, 15.0, 20)
        c, n = speeds(d, t)
        omega = 2 * np.pi / t
        k = omega / c
        np.testing.assert_allclose(G * k * np.tanh(k * d), omega**2, rtol=1.0e-8)
        self.assertTrue(np.all((n >= 0.5) & (n <= 1)))

    def test_direction_and_calm(self):
        h, t = local_sea(np.array([10.0]), np.array([6.0]), np.array([0.0]))
        self.assertEqual(float(h[0] + t[0]), 0)
        d = np.array([[3.0, 1.0, 0.5]])
        for variance, ct in ((0.0, 1.0), (1.0, 0.0)):
            result = transform(
                d, np.array([[variance]]), np.array([[4.0]]), np.array([ct]), 0.6
            )
            self.assertEqual(float(result[0][0]), 0.0)

    def test_constant_bed_and_breaking(self):
        def response(d):
            return transform(
                np.array([d]),
                np.array([[4.0]]),
                np.array([[8.0]]),
                np.array([1.0]),
                0.6,
            )

        steady = response([5.0, 5.0, 5.0])
        self.assertAlmostEqual(steady[0][0], 0.0)
        mixed = response([5.0, 3.0, 2.0, 1.0, 0.5])
        self.assertAlmostEqual(mixed[2][0], 0.3)
        self.assertGreater(mixed[0][0], 0.0)
        self.assertGreater(mixed[-1][0], 0.0)

    def test_gap_does_not_certify_timing(self):
        results = check()
        self.assertFalse(results["eligible"])
        self.assertEqual(results["station"]["missing"], 240)
        event = read("wave_sandy")[KB]["cases"]["sheltered"]
        self.assertIsNone(event["observed"])
        self.assertFalse(event["passes"])

    def test_missing_layers(self):
        t = np.arange(4)
        surface = np.array([2.0, 3.0, 4.0, 5.0])
        with patch.object(rhine, "gauge", return_value=[]):
            result, counts = branch("none", t, surface)
        self.assertEqual(counts, [0, 0])
        np.testing.assert_allclose(result * 554, np.repeat(surface[:, None], 3, axis=1))

    def test_profile_quadrature(self):
        sec = ([-13.0, -4.0, 1.0], [12.0, 14.0, 20.0], [], 1.0)
        np.testing.assert_allclose(
            layer_means(sec, 0.3, [2.0, 2.0, 2.0]), [2.0, 2.0, 2.0]
        )
        mapped = layer_means(sec, 1.0, [2.0, 3.0, 8.0])
        self.assertTrue(2 < mapped[0] < mapped[1] < mapped[2] < 8)

    def test_branch_connection(self):
        c, _, j = network(True)
        cells, faces, target = lengthen(network)
        self.assertEqual(target, j)
        self.assertEqual(len(cells), len(c) + 1)
        self.assertEqual(faces[-2][:2], (len(c) - 1, len(c)))
        self.assertEqual(faces[-1][:2], (len(c), -3))
        self.assertAlmostEqual(faces[-1][2], cells[-1][-1] / 2)
        self.assertEqual(sum(v[1] == -3 for v in faces), 1)

    def test_release(self):
        import decide

        result = decide.run()
        decide.traces()
        self.assertEqual(result, read("decisions"))
        self.assertEqual(
            result["preferred"],
            {"benicia": "energy", "rotterdam": "local", "sandy": "unchanged"},
        )
        self.assertTrue(result["benicia"]["eligible"])
        rows = result["benicia"]["rows"]
        self.assertTrue(
            all(
                row["lower"]["rmse"][2] < row["lower"]["rmse"][1]
                for row in rows.values()
            )
        )
        self.assertEqual(
            sum(
                v["rmse"][2] < v["rmse"][1]
                for row in rows.values()
                for v in row.values()
            ),
            25,
        )

    def test_report(self):
        from pathlib import Path

        sections = (
            Path(__file__)
            .with_name("README.md")
            .read_text(encoding="utf8")
            .split("\n## ")
        )
        lines = [line for line in sections[4].splitlines() if line.startswith("| ")][2:]
        periods = read("decisions")["benicia"]["rows"]
        for line, row in zip(lines, periods.values(), strict=True):
            cells = [v.strip() for v in line.strip("|").split("|")]
            values = [row["lower"]["n"], *row["lower"]["rmse"]]
            self.assertEqual(cells[1:], [f"{v:,.0f}" for v in values])

    def test_baselines_and_conservation(self):
        trial = assess("bay", "energy")
        self.assertFalse(trial["eligible"])
        self.assertEqual(trial["misses"], [])
        self.assertLess(trial["last_day"][2], trial["last_day"][1])
        self.assertIn("pooled gradient", assess("nl", "layered")["misses"])
        self.assertIn("extra gradient vs original", assess("nl", "taper")["misses"])
