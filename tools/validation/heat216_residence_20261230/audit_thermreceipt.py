"""Check forecast clocks, paired supports, lag comparisons and offset limits."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_pondchannels import check_capture, load, tally


def worst_sign(data, band, baseline):
    out = {}
    for key, trial in data.items():
        sides = [trial[k]["bands"][band] for k in ("lower", "higher")]
        if not sides[0]:
            continue
        assert sides[0]["n"] == sides[1]["n"]
        out[key] = max(sides, key=lambda p: p["rmse"]["point"] - p["rmse"][baseline])
    a = tally(out)

    def delta(v):
        return v["point"] - v[baseline]

    return {
        "mean": delta(a["equal"]),
        "worst_date_out": max(map(delta, a["omit_start"].values())),
        "worst_site_out": max(map(delta, a["omit_site"].values())),
    }


def inspect(folder):
    x = check_capture(folder, "thermreceipt")
    old = load(ROOT / "thermdecay.json")
    parked = {}
    arrivals = {}
    for d, row in x["issues"].items():
        assert row["issue"] == old["issues"][d]["issue"]
        assert row["digest"] == old["inputs"][d]["digest"]
        obs = old["issues"][d]["stations"]
        assert row["stations"].keys() == {n for n, r in obs.items() if "bands" in r}
        for s, r in row["stations"].items():
            group = "earlier" if r["original"] else "additional"
            cnt = arrivals.setdefault(
                group,
                {
                    "n": 0,
                    "missing": 0,
                    "retrieved": 0,
                    "timely_launches": 0,
                    "pairs": 0,
                },
            )
            proof = r["receipt"]
            for k in ("n", "missing", "retrieved"):
                cnt[k] += proof[k]
            cnt["pairs"] += 1
            if proof["retrieved_age_s"] is not None:
                assert 0 <= proof["retrieved_age_s"] < 86400
                cnt["timely_launches"] += int(proof["retrieved_age_s"] <= 14400)
            if r["original"]:
                continue
            variants = r["cases"]
            parked[d, s] = variants
            for key, delay in (
                ("original", 0),
                ("late1", 3600),
                ("late4", 14400),
                ("lower", 0),
                ("higher", 0),
            ):
                case = variants[key]
                if case is None:
                    assert delay > 0
                    continue
                assert delay <= case["lag_s"] <= delay + 14400
                for b, v in case["bands"].items():
                    ref = obs[s]["bands"][b]
                    if v is None:
                        assert ref is None
                        continue
                    assert v["n"] == ref["n"]
                    if key in ("original", "late1", "late4"):
                        for method, base in (
                            ("fresh", "damped"),
                            ("channel", "channel"),
                        ):
                            assert math.isclose(
                                v["rmse"][method], ref["rmse"][base], abs_tol=1.0e-10
                            )
                    if key == "original":
                        assert v["rmse"]["fresh"] == v["rmse"]["point"]
                        assert v["rmse"]["hold"] == ref["rmse"]["hold"]
    cases = {}
    for k in ("original", "late1", "late4", "lower", "higher"):
        bands = {}
        for b in ("all", "hour_one", "day_one", "days_2_7", "days_8_14"):
            r = tally(
                {
                    key: v[k]["bands"][b]
                    for key, v in parked.items()
                    if v[k] and v[k]["bands"][b]
                }
            )

            def better(q):
                return q["point"] < min(q["channel"], q["hold"])

            result = {
                "n": r["n"],
                "pairs": r["pairs"],
                "rmse": r["equal"],
                "passes": all(
                    better(z)
                    for z in [
                        r["equal"],
                        *r["omit_start"].values(),
                        *r["omit_site"].values(),
                    ]
                ),
            }
            bands[b] = result
        cases[k] = bands
    risk = {
        k: {s: worst_sign(parked, k, s) for s in ("channel", "hold")}
        for k in ("all", "days_8_14")
    }
    stable = all(max(v.values()) < 0 for z in risk.values() for v in z.values())
    stable = stable and all(z[k]["passes"] for z in cases.values() for k in risk)
    return {"arrivals": arrivals, "cases": cases, "worst": risk, "stable": stable}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = inspect(ROOT)
    assert a == load(ROOT / "thermreceipt-checks.json")
    print("Timing and thermometer sensitivity", a["stable"])
