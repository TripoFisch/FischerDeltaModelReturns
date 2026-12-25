"""Regression checks for the salinity benchmark and the coastal solver."""

import json
import math
import subprocess
import unittest
from itertools import pairwise
from pathlib import Path

from benchmark import METHODS, replay
from flushing import inventory
from rhine import network, storage
from verify_fifth import audit, profile, read

HERE = Path(__file__).resolve().parent


class Transport(unittest.TestCase):
    def test_shoal_conservation_across_flood_and_ebb(self):
        volume, area, bed = 8e6, 2e6, -3.5
        x, y = 20.0, 2.0
        initial = x * volume + y * area * (-bed)
        levels = [0, 1.5, 1, 0.5, -0.5, -1, 0]
        for prev, now in pairwise(levels):
            a, b = inventory(volume, x, area, bed, prev, now, y, 6 * 3600, 0.5, 900)
            self.assertTrue(y <= b <= a <= x)
            self.assertAlmostEqual(
                a * volume + b * area * (-bed), initial, delta=initial * 1.0e-14
            )
            x, y = a, b

    def test_no_water_or_no_contrast(self):
        for vol, x, y in [(0, 1, 7), (1, 7, 7)]:
            self.assertEqual(
                inventory(vol, x, 6.0, -2.0, 0, 1, y, 3600, 1, 900), (x, y)
            )

    def test_closed_ports(self):
        cells, faces, j = network(True)
        start, n = len(cells), len(faces)
        area = storage(cells, faces, j, "local")
        self.assertAlmostEqual(area, 10696359)
        self.assertEqual(sum(a < start for a, *_ in faces[n:]), 2)
        self.assertEqual([f[1] for f in faces[n:]], list(range(start, len(cells))))
        self.assertTrue(all(0 <= a < b for a, b, *_ in faces[n:]))
        self.assertEqual(sum(f[-1] == -1 for f in faces[n:]), 2)

    def test_promotion_has_evidence(self):
        computed = audit()
        self.assertEqual(computed, read("decisions"))
        for site, (method, periods) in METHODS.items():
            result = computed[site]
            self.assertEqual(result["historical_default"], method)
            self.assertTrue(set(periods).issubset(result["periods"]))
        self.assertEqual(computed["sandy"]["historical_default"], "unchanged")
        with self.assertRaises(ValueError):
            replay("rotterdam", "dry")

    def test_report_counts_and_rmse_values(self):
        sections = (HERE / "README.md").read_text(encoding="utf8").split("\n## ")
        for name, section in zip(("rotterdam", "benicia"), sections[2:4], strict=True):
            periods = read("decisions")[name]["periods"]
            lines = [line for line in section.splitlines() if line.startswith("| ")][2:]
            for row, result in zip(lines, periods.values(), strict=True):
                cells = [v.strip() for v in row.strip("|").split("|")]
                self.assertEqual(cells[1], format(result["n"], ","))
                for cell, metric in zip(
                    cells[2:], result["metrics"].values(), strict=True
                ):
                    self.assertEqual(
                        cell, " / ".join(format(round(x), ",") for x in metric["rmse"])
                    )

    def test_daily_diagnostics_agree_with_full_scores(self):
        results = read("decisions")
        for site, methods, period, count in [
            ("rotterdam", ("prior", "local"), "jan25", 8),
            ("benicia", ("mixed", "column"), "flood", 14),
        ]:
            periods = results[site]["periods"]
            observed = {}
            for i, m in enumerate(methods, start=1):
                series = read("daily_" + m, HERE / "evidence")
                for name, sensor in series["channels"].items():
                    self.assertEqual(
                        observed.setdefault(name, sensor["mean"][0]), sensor["mean"][0]
                    )
                    daily = sensor["rmse"]
                    self.assertEqual(len(daily), count)
                    targets = [(period, count)]
                    if period == "flood":
                        targets.append(("late_flood", 5))
                    for window, n in targets:
                        rmse = math.sqrt(sum(e**2 for e in daily[-n:]) / n)
                        expected = periods[window]["metrics"][name]["rmse"][i]
                        self.assertAlmostEqual(rmse, expected, places=7)

    def test_bad_pairs_and_insufficient_coverage(self):
        x = {"upper": {"n": 8, "observed": 13, "rmse": 2}}
        y = {"upper": {"n": 8, "observed": 13, "rmse": 1}}
        self.assertFalse(profile(x, x, y, 10, ["upper"])["pass_all"])
        self.assertFalse(profile(x, x, x, 8, ["upper"])["pass_all"])
        y["upper"]["observed"] = 7
        with self.assertRaises(AssertionError):
            profile(x, x, y, 8, ["upper"])

    def coast(self, stages):
        cfg = {
            "depth": [2, 2, 1, 0.3, 2, 2, 0, 0, 1],
            "nx": 3,
            "ny": 3,
            "dx": 100,
            "dy": 100,
            "open": [0],
            "probes": [2, 5, 8],
            "dt": 1,
            "dtout": 60,
            "drag": 0.0025,
            "sea": stages,
            "tx": [0] * len(stages),
            "ty": [0] * len(stages),
        }
        return json.loads(
            subprocess.run(
                ["node", str(HERE / "coast.mjs")],
                input=json.dumps(cfg),
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        )

    def test_still_water(self):
        self.assertEqual(self.coast([0.5] * 6)["result"], [[0.5] * 3] * 6)

    def test_storage_balance(self):
        r = self.coast([0, 1, 0, -0.6, 0])
        self.assertLess(r["closure"], 1.0e-10)
        self.assertEqual(r["lost"], 0)
        self.assertGreater(r["result"][1][0], 0)
