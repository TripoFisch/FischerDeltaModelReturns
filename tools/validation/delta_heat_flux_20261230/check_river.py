"""Public check of all transport controls and decision conditions."""

import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def verify(r):
    prior = json.loads((HERE.parent / "delta_temp_cycles_20261230/routed.json").read_bytes())
    assert r["issues"].keys() == prior["issues"].keys()
    for day, case in r["issues"].items():
        ref = prior["issues"][day]
        for k in ("issue", "water", "supported_h"):
            assert case["meta"][k] == ref["meta"][k]
        assert case["meta"]["ledger"]["base"] == ref["meta"]["ledger"]["base"]
        update = case["meta"]["ledger"]["robust"]
        assert -2 <= update["low"] <= update["high"] <= 45 and update["budget"]["relative_error"] < 1.0e-7
        for band, v in case["metrics"].items():
            assert v.keys() == ref["metrics"][band].keys()
            for s, z in v.items():
                for m in ("base", "hold"):
                    assert z.get(m) == ref["metrics"][band][s].get(m)
                assert z["base"]["n"] == z["robust"]["n"]
    for view in ("lead", "common"):
        for band, values in r[view].items():
            days = [
                [z for z in item["metrics"][band].values() if view == "lead" or "hold" in z]
                for item in r["issues"].values()
            ]
            assert sum(z["base"]["n"] for row in days for z in row) == values["n"]
            for m, v in values["equal"].items():
                assert v == mean(mean(z[m]["rmse"] for z in row) for row in days if row)
    checks = r["checks"]["robust"]
    assert checks["improved_sites"] == sum(v["robust"] < v["base"] for v in r["stations"].values())
    assert checks["wins"] == sum(z["robust"] < z["base"] for z in r["lead"]["all"]["starts"].values())
    sept = r["issues"]["09-18"]["metrics"]["all"]["RVB"]
    assert checks["september_rvb"] == sept["robust"]["rmse"] / sept["base"]["rmse"]
    early = all(
        r["lead"][k]["equal"]["robust"] < r["lead"][k]["equal"]["base"] for k in ("day_1", "days_2_7")
    )
    assert early == r["first_week_bands_improved"] and r["follow_up"] == (early and checks["passed"])


if __name__ == "__main__":
    result = json.loads((HERE / "river.json").read_bytes())
    verify(result)
    print("All periods", result["lead"]["all"]["equal"])
    print("Follow up", result["follow_up"])
