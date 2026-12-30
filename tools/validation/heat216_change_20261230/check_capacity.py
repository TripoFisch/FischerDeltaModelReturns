"""Recompute every registered capacity switch without retrospective result access in forecasts."""

from pathlib import Path

import numpy as np
from history_lock import each, raw_cases, rebuild
from offline import calculate
from records import load
from thermal_point import Unsupported
from tidalreach import metrics

BASE = Path(__file__).resolve().parent


def check():
    source = load(BASE / "changeblend.json")
    checked = 0
    for day, params, db, observed in each():
        schedules = rebuild(day, params)
        item = source["issues"][day]
        assert observed.keys() == item["sites"].keys()
        for name, (_, _, at, y, lead) in observed.items():
            for h in (0, 4):
                args = raw_cases(schedules, db, name, h)
                try:
                    calculate(*args)
                except Unsupported:
                    pass
                else:
                    raise AssertionError("Missing delivery evidence was accepted")
                result = calculate(*args, allow_unverified_archive=True)
                assert not result.issued and result.missing_receipts
                assert (
                    result.weight_original[0] == 1.0
                    and np.max(np.diff(result.weight_original)) <= 0
                )
                np.testing.assert_array_equal(
                    result.clock_s[at], params[0]["issue"] + lead
                )
                score = metrics(
                    y,
                    lead,
                    np.array([result.temperature_c, result.matched_water_c])[:, at],
                )
                truth = item["sites"][name][str(h)]
                for key in (
                    "all",
                    "changes",
                    "day_one",
                    "days_2_7",
                    "days_8_14",
                    "day_14",
                ):
                    if truth[key] is None:
                        assert score[key] is None
                        continue
                    for j, k in enumerate(("capacity", "capacity_water")):
                        assert score[key]["n"] == truth[key][0]
                        assert (
                            abs(
                                score[key]["rmse"][j]
                                - truth[key][1 + source["methods"].index(k)]
                            )
                            < 1e-9
                        )
                checked += 1
    assert checked == 188
    print("Reproduced all 188 switches, verified receipt refusal at each.")


if __name__ == "__main__":
    check()
