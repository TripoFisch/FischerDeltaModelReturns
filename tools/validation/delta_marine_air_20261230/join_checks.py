"""Synthetic checks for the timing study, optionally verifying archived source anchors."""

import json
import sys
import unittest
from pathlib import Path

import numpy as np
from fetch import DAYS, load, request, stamp
from join import timelines


class Join(unittest.TestCase):
    def test_issue_value_and_return(self):
        h = np.array([1, 4, 7, 22, 25, 28])
        raw = np.array([17.0, 17.0, 18.0, 21.0, 23.0, 24.0])
        values = timelines(raw, h, 20.0, 18.0, False)
        self.assertAlmostEqual(values["aligned"][0], 17.0 + 2 * 23 / 24)
        self.assertAlmostEqual(values["current"][0], 17.0 + 3 * 23 / 24)
        np.testing.assert_array_equal(values["short"][2:], raw[2:])
        np.testing.assert_array_equal(values["raw"], raw)
        with self.assertRaises(ValueError):
            timelines(raw, h - 1, 20.0, 18.0, False)

    def test_clip_only_wind(self):
        raw = np.array([10.0, 1.0, 1.0])
        h = np.array([1.0, 4.0, 7.0])
        wind = timelines(raw, h, 1.0, 10.0, True)
        air = timelines(raw, h, 1.0, 10.0, False)
        self.assertGreaterEqual(wind["aligned"].min(), 0.0)
        self.assertLess(air["aligned"].min(), 0.0)


def compare(prior, folder):
    receipts = load(Path(__file__).with_name("sources.json"))
    result = {}
    for day in DAYS:
        init, issue, old, _ = request(day)
        source = prior / ("sky_extra" if day == "09-18" else "sky") / f"{init:%Y%m%d%H}-point.json"
        new = folder / (day + "-gfs.json")
        assert stamp(source) == old["point_digest"] and stamp(new) == receipts[day]["raw_digest"]
        vintage = load(source)["hourly"]
        recent = load(new)[0]["hourly"]
        age = (issue - init).total_seconds() / 3600
        r = result[day] = {"age_h": age, "prior_sha256": stamp(source)}
        for field in ("temperature_2m", "wind_speed_10m"):
            assert all(vintage[field][k] == recent[field][k] for k in (6, 9))
            aligned = np.interp(age, [6, 9], [recent[field][6], recent[field][9]])
            r[field + "_anchor_minus_first"] = float(aligned - recent[field][9])
    return result


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(json.dumps(compare(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
    else:
        unittest.main()
