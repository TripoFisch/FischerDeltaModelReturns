"""Verify published timings, thermal controls, event summaries and decisions."""

import math
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "delta_heat_events_20261230"
sys.path.insert(0, str(PREVIOUS))
from check_public import gate, read, times, verify_events


def guard(d, m, v):
    g = [x["discount"] - x[m] for x in d["regions"]["all"]["starts"].values()]
    assert v["discount_wins"] == sum(y > 0 for y in g)
    assert min(sum(g) - x for x in g) / (len(g) - 1) == v["discount_lowest_omission_gain"]
    ok = v["discount_wins"] >= 5 and v["discount_lowest_omission_gain"] > 0
    for k in ("base", "hold", "moving", "average", "coherence", "residual", "pair"):
        gate(d, m, k, v[k])
        ok = ok and v[k]["wins"] >= 5 and min(v[k]["omissions"].values()) > 0
        if k in ("base", "hold"):
            ok = ok and v[k]["passed"]
    assert v["passed"] == ok


def verify_pulse(p, prior):
    assert set(p) == set(prior["issues"])
    for day, q in p.items():
        original = prior["issues"][day]["meta"]
        a = q["meta"]
        assert q["hashes"]["base"] == original["runs"]["C"]["array"]
        assert all(len(h) == 64 for h in q["hashes"].values())
        for field in ("issue", "water", "cycle", "driver_sha256", "supported_h"):
            assert original[field] == a[field]
        ledger = a["ledger"]
        assert a["positive_volume"] > 0
        assert abs(ledger["in"] / a["positive_volume"] - 1) < 1e-6
        assert (
            math.isclose(a["relative"], abs(ledger["unaccounted"]) / a["positive_volume"])
            and a["relative"] < 1e-7
        )
        assert math.isclose(a["heat_J"], a["positive_volume"] * 4186000)
        for mode in ("warm", "cold"):
            assert a[mode]["relative_error"] < 1e-7
        assert len(q["response"]) == 6
        for r in q["response"].values():
            for k in ("heat", "dye"):
                v = r[k]
                if v["peak"] > 0.01:
                    assert 0 < v["first"] <= v["peak_hour"] <= a["supported_h"]
                    assert 0 < v["mid"] <= a["supported_h"]
                else:
                    assert v["first"] is v["mid"] is v["peak_hour"] is None
            assert r["eligible"] == (r["heat"]["peak"] > 0.01 and r["midpoint"] < 0.05)
            if r["heat"]["first"] and r["dye"]["first"]:
                assert r["ratio"] == r["heat"]["peak"] / r["dye"]["peak"]
                assert r["delay"] == r["heat"]["mid"] - r["dye"]["mid"]
    return sum(int(q["response"]["RVB"]["eligible"]) for q in p.values()) >= 5


def receiving(q, day, old, pulse):
    meta = q["meta"]
    src = meta["source"]
    h = src["history"]
    assert h["by_issue"] == 0 and src["active"] == (
        h["days"] >= 5 and 0 <= meta["issue"] - h["last"] <= 14400
    )
    assert 0 <= meta["issue"] - h["last"] <= 14400
    assert src["depth_m"] > 0 and src["reach_count"] > 0
    assert len(meta["solver"]) == 64 and meta["budget"]["relative_error"] < 1e-7
    earlier = old["records"][day]["inputs"]["sac"]
    assert h["n"] == earlier["prior_n"] == earlier["late_retrievals"]
    for name in ("constant", "last"):
        assert src["scores"][name] == earlier["scores"]["all"]["errors"][name]
    for x, y, z, w in zip(
        src["daily_heat"], src["delta"]["river"], src["delta"]["weather"], src["delta"]["trend"], strict=True
    ):
        if not src["active"]:
            assert y == z == w == 0.0
            continue
        assert w == h["slope_C_day"] and y == z + w
        assert math.isclose(z, (x - h["mean_W_m2"]) * 86400 / (src["depth_m"] * 4186000), abs_tol=1e-12)
    for s, r in meta["discrepancy"].items():
        assert r["rms"] >= 0 and r["eligible"] == (r["rms"] < 0.05 and pulse[day]["response"][s]["eligible"])
    return {k: v["rmse"] for k, v in src["scores"].items()}


def retrospective(folder, d):
    attr = read(folder / "attribution.json")
    assert set(attr) == set(d["issues"])
    threshold = max(
        r["meta"]["discrepancy"]["RVB"]["rms"] for r in d["issues"].values() if r["meta"]["source"]["active"]
    )
    summary = {"floor": threshold}
    for day, rec in attr.items():
        assert len(rec["days"]) == 14
        for daily in rec["days"]:
            assert (daily["delta"] is not None) == (daily["share"] >= 0.8 and daily["receiving"] >= 48)
        for k in ("base", "pair"):
            old = d["issues"][day]["metrics"]["all"]["RVB"][k]
            assert old["n"] == rec["all"]["n"]
            assert math.isclose(old["rmse"], rec["all"][k]["original"], abs_tol=1e-10)
    for when in ("all", "before", "late"):
        summary[when] = {}
        for k in ("base", "pair"):
            sub = [v[when][k] for v in attr.values() if v[when]["n"]]
            g = [v["original"] - v["residual"] for v in sub]
            wins = sum(x > 0 for x in g)
            minimum = min(mean(g[:i] + g[i + 1 :]) for i in range(len(g)))
            summary[when][k] = {
                "original": mean(x["original"] for x in sub),
                "residual": mean(x["residual"] for x in sub),
                "wins": wins,
                "minimum": minimum,
                "supported": wins >= 5 and minimum > 0 and mean(g) > threshold,
            }
    return summary


def decisions(folder):
    pulse = read(folder / "pulses.json")
    detects = verify_pulse(pulse, read(HERE.parent / "delta_heat_renewal_20261230" / "results.json"))
    old = read(HERE.parent / "delta_heat_flux_20261230" / "imports.json")
    d = read(folder / "forecast.json")
    times(
        d,
        read(PREVIOUS / "combined.json"),
        ("base", "moving", "partition", "hold", "discount", "average", "coherence", "residual", "pair"),
    )
    assert d["lead"]["all"]["n"] == 50345
    for m, v in d["checks"].items():
        guard(d, m, v)
    ev = read(folder / "events.json")
    verify_events(ev, d)
    records = [receiving(q, day, old, pulse) for day, q in d["issues"].items()]
    tests = {}
    for ctrl in ("constant", "last"):
        g = [r[ctrl] - r["river"] for r in records]
        wins = sum(x > 0 for x in g)
        lowest = min(mean(g[:i] + g[i + 1 :]) for i in range(len(g)))
        tests[ctrl] = {"wins": wins, "minimum": lowest, "passed": wins >= 5 and mean(g) > 0 and lowest > 0}
    baseline = d["checks"]["solver"]["base"]
    sites = sum(v < 1 for v in baseline["site"].values())
    both = all(
        d["regions"][k]["mean"]["solver"] < d["regions"][k]["mean"]["base"] for k in ("west", "inland")
    )
    solver = baseline["passed"] and both and sites >= 4
    point = {
        k: v["passed"]
        and ev["summary"][k]["passed"]
        and ev["summary"][k]["rmse"] < ev["summary"]["pair"]["rmse"]
        for k, v in d["checks"].items()
        if k != "solver"
    }
    return {
        "retrospective_only": retrospective(folder, d),
        "pulse": detects,
        "incoming": {k: mean(r[k] for r in records) for k in records[0]},
        "source": tests,
        "sites": sites,
        "both": both,
        "solver": solver,
        "point": point,
        "eligible": solver and point["direct"] and all(v["passed"] for v in tests.values()),
    }


if __name__ == "__main__":
    verdict = decisions(HERE)
    print(verdict)
    assert verdict == read(HERE / "decisions.json")
