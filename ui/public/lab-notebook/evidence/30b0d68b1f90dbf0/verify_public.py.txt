"""Check public evidence against frozen scores without private measurements."""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EARLIER = HERE.parent / "delta_heat_renewal_20261230"
sys.path.insert(0, str(EARLIER))
from audit import DAYS, gate, means, read


def times(report, previous, controls):
    assert tuple(report["issues"]) == DAYS
    means(report, "lead")
    for d, case in report["issues"].items():
        prev = previous["issues"][d]
        meta = case["meta"]
        for k in ("issue", "water", "supported_h"):
            assert meta[k] == prev["meta"][k]
        for b, sites in case["metrics"].items():
            assert set(sites) == set(prev["metrics"][b])
            for s, r in sites.items():
                old = prev["metrics"][b][s]
                for m in controls:
                    assert r.get(m) == old.get(m)
                for v in r.values():
                    assert v["n"] == old["base"]["n"] > 0 and abs(v["bias"]) <= v["rmse"] + 1e-10 < 90


def air():
    report = read(HERE / "air.json")
    prior = read(EARLIER / "results.json")
    times(report, prior, ("base", "C", "CL", "hold"))
    means(report, "common")
    assert report["lead"]["all"]["n"] == 50954 and report["common"]["all"]["n"] == 50345
    assert set(report["checks"]) == {"both", "stable", "lift"}
    for d, case in report["issues"].items():
        meta = case["meta"]
        for k in ("cycle", "driver_sha256"):
            assert meta[k] == prior["issues"][d]["meta"][k]
        assert set(meta["trials"]) == set(report["checks"])
        for rec in meta["trials"].values():
            assert rec["budget"]["relative_error"] < 1e-7 and len(rec["array"]) == 64
    for m, v in report["checks"].items():
        gate(report, m, "CL", v["CL"])
        safe = gate(report, m, "base", v["base"])
        assert v["sites"] == sum(r < 1 for r in v["CL"]["site"].values())
        regions = report["regions"]
        assert v["both"] == all(regions[k]["mean"][m] < regions[k]["mean"]["CL"] for k in ("west", "inland"))
        assert v["passed"] == (safe and v["CL"]["passed"] and v["sites"] >= 4 and v["both"])
    print("Solver", report["lead"]["all"]["equal"])


def check_weights(meta, projection):
    def cool(x):
        scale = math.sqrt(sum(v * v for v in x) / len(x))
        return 0.5 - 0.5 * sum(x) / len(x) / scale if scale else 0.5

    for s, x in meta["signals"].items():
        w = x["weights"]
        assert x["by_issue"] == 0 and x["last"] <= meta["issue"]
        assert 5 <= x["days"] <= 7 and x["n"] >= 80 * x["days"]
        assert math.isclose(w["coherence"], 0.5 - 0.5 * x["mean_W_m2"] / x["rms_W_m2"], abs_tol=1e-12)
        for name, index in (("flux", "mean_W_m2"), ("thermometer", "slope_C_day")):
            assert w[name] == (1.0 if x[index] < 0 else 0.0 if x[index] > 0 else 0.5)
        if projection:
            p = meta["estimates"][s]
            residual = 4186000 * p["depth_m"] * x["slope_C_day"] / 86400.0 - x["mean_W_m2"]
            assert residual == p["residual_W_m2"]
            demand = p["daily_demand_W_m2"]
            assert len(demand) == 7
            sky = cool(demand)
            expected = {
                "residual": cool([a + residual for a in demand]),
                "sky": sky,
                "joint": sky * w["coherence"],
            }
            for k, y in expected.items():
                assert math.isclose(y, p["weights"][k], abs_tol=1.0e-12)


def point(projection, column=False):
    name = "projection" if projection else "changes"
    d = read(HERE / (name + ".json"))
    old = read(HERE / "changes.json" if projection else EARLIER / "shares.json")
    controls = ("base", "hold", "moving", "partition", "discount")
    refs = ("average", "moving")
    if projection:
        controls += ("coherence", "average")
        refs += ("coherence",)
    if column:
        old, d = d, read(HERE / "column.json")
        controls += ("residual",)
        refs += ("residual",)
        name = "column"
    times(d, old, controls)
    assert d["lead"]["all"]["n"] == 50345
    assert set(d["checks"]) == (
        {"constant", "renewal", "none"}
        if column
        else {"residual", "sky", "joint"}
        if projection
        else {"flux", "coherence", "thermometer"}
    )
    for date, case in d["issues"].items():
        meta = case["meta"]
        assert set(meta["signals"]) == set(case["metrics"]["all"])
        if projection:
            assert meta["signals"] == old["issues"][date]["meta"]["signals"]
            weather = read(EARLIER / "results.json")["issues"][date]["meta"]
            assert meta["cycle"] == weather["cycle"] < meta["issue"]
            assert meta["driver"] == weather["driver_sha256"]
        check_weights(meta, projection)
        if column:
            assert meta["estimates"] == old["issues"][date]["meta"]["estimates"]
            assert set(meta["columns"]) == set(meta["estimates"])
            for collection in meta["columns"].values():
                assert set(collection) == set(d["checks"])
                for arm in collection.values():
                    assert arm["closure"] < 1e-8
                    assert len(arm["means"]) == len(arm["weights"]) == 14
                    for i, w in enumerate(arm["weights"]):
                        x = arm["means"][max(i, 6) - 6 : max(i, 6) + 1]
                        rms = math.sqrt(sum(a * a for a in x) / 7)
                        assert math.isclose(w, 0.5 - 0.5 * sum(x) / 7 / rms if rms else 0.5, abs_tol=1.0e-12)
    for m, v in d["checks"].items():
        g = [x["discount"] - x[m] for x in d["regions"]["all"]["starts"].values()]
        assert v["discount_wins"] == sum(y > 0 for y in g)
        assert min(sum(g) - x for x in g) / (len(g) - 1) == v["discount_lowest_omission_gain"]
        ok = v["discount_wins"] >= 5 and v["discount_lowest_omission_gain"] > 0
        for a in ("base", "hold", *refs):
            gate(d, m, a, v[a])
            ok = ok and v[a]["wins"] >= 5 and min(v[a]["omissions"].values()) > 0
            if a in ("base", "hold"):
                ok = ok and v[a]["passed"]
        assert v["passed"] == ok
    print(name, d["regions"]["all"]["mean"])


if __name__ == "__main__":
    air()
    point(False)
    point(True)
    point(True, True)
