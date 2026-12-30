"""Small offline assertions for matched scoring and the decision thresholds."""

import runpy
import unittest
from pathlib import Path

REVIEW = runpy.run_path(str(Path(__file__).with_name("review_joint.py")))


def row(n, base, tl, hold=True):
    result = {k: {"rmse": tl if k == "TL" else base, "n": n, "bias": 0.0} for k in REVIEW["MODES"]}
    if hold:
        result["hold"] = {"rmse": base, "n": n, "bias": 0.0}
    return result


def period(sites):
    return {k: sites for k in REVIEW["BANDS"]}


class ScoreChecks(unittest.TestCase):
    def test_equal_stations_then_periods(self):
        actual = REVIEW["summarize"](
            {
                "first": period({"a": row(100, 2.0, 1.0), "b": row(200, 4.0, 2.0, False)}),
                "second": period({"a": row(300, 1.0, 0.5)}),
            }
        )
        self.assertEqual(actual["n"], 600)
        self.assertEqual(actual["common_n"], 400)
        self.assertEqual(actual["by_lead"]["all"]["base"], 2.0)
        self.assertEqual(actual["common"]["all"]["base"], 1.5)

    def test_deterioration_veto(self):
        clean = period({"a": row(100, 1.0, 0.9), "b": row(100, 1.0, 0.6)})
        harmful = period({"a": row(100, 1.0, 1.06), "b": row(100, 1.0, 0.3)})
        summarize = REVIEW["summarize"]
        extra = summarize({"s": clean})
        compare = REVIEW["compare"]
        self.assertTrue(compare(summarize({k: clean for k in range(6)}), extra, "base")["six_pass"])
        self.assertFalse(compare(summarize({k: harmful for k in range(6)}), extra, "base")["six_pass"])

    def test_one_period_cannot_carry_the_other_five(self):
        cases = {k: period({"a": row(48, 1.0, 0.99 if k < 4 else 1.045)}) for k in range(5)}
        cases[5] = period({"a": row(48, 1.0, 0.6)})
        report = REVIEW["summarize"](cases)
        check = REVIEW["compare"](report, report, "L")
        self.assertEqual(len(check["wins"]), 5)
        self.assertFalse(check["six_pass"])


if __name__ == "__main__":
    unittest.main()
