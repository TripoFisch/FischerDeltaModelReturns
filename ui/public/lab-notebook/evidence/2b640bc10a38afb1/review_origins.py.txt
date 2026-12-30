"""Reproduce attribution reductions and forecast safeguards on shared evidence only."""

import math
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "delta_heat_upstream_20261230"
PULSE = HERE.parent / "delta_heat_pulses_20261230"
sys.path.insert(0, str(PREVIOUS))
from review_upstream import comparison, guard, near, read, times, verify_events


def audit(ledger, prior):
    for record in ledger.values():
        x = record["heat"]
        assert len(record["hash"]) == 64 and record["budget"]["relative_error"] < 1e-7
        assert x["issue"] == prior["issue"] and x["water"] == prior["water"]
        assert x["steps"] == 12 * prior["supported_h"]
        assert x["positive"] + x["withdrawals"] <= x["steps"]
        assert 0 <= x["n_changed"] <= x["positive"]
        assert 0 <= x["transition_steps"] <= 2
        assert len(x["gross_J"]) == len(x["signed_J"]) == 14
        for absolute, signed in zip(x["gross_J"], x["signed_J"], strict=True):
            assert abs(signed) <= absolute * (1 + 1e-12)


def difference(x, y):
    assert len(x) == len(y)
    gains = [a - b for a, b in zip(x, y, strict=True)]
    result = {"before": mean(x), "after": mean(y), "gain": mean(gains), "wins": sum(z > 0.0 for z in gains)}
    if len(x) > 1:
        result["minimum"] = min(mean(gains[:j] + gains[j + 1 :]) for j in range(len(x)))
    return result


def heat_match(a, b):
    residuals = []
    for x, y, z, w in zip(a["signed_J"], b["signed_J"], a["gross_J"], b["gross_J"], strict=True):
        residuals.append(abs(x - y) / max(1.0, z, w))
    return max(residuals)


def diagnose(folder):
    records = read(folder / "retrospective.json")
    prior = read(PREVIOUS / "levels.json")
    attribution = read(PULSE / "attribution.json")
    assert set(records) == set(prior["issues"]) == set(attribution)
    max_error = 0.0
    for day, r in records.items():
        old = prior["issues"][day]
        assert set(r["ledger"]) == {"daily", "subdaily"}
        audit(r["ledger"], old["meta"])
        daily, sub = (r["ledger"][m]["heat"] for m in ("daily", "subdaily"))
        max_error = max(max_error, heat_match(daily, sub))
        assert max_error < 1e-8
        for i, v in enumerate(attribution[day]["days"]):
            if v["delta"] is None:
                assert daily["gross_J"][i] == sub["gross_J"][i] == 0.0
        assert set(r["sites"]) == set(old["metrics"]["all"])
        for site, rec in r["sites"].items():
            for key in ("base", "pair"):
                m = old["metrics"]["all"][site][key]
                assert rec["n"] == m["n"]
                near(rec[key]["original"], m["rmse"])
                for x in rec[key].values():
                    assert math.isfinite(x) and x >= 0.0
        assert r["sites"]["RVB"] == r["travel"]["all"]
        for period, values in r["travel"].items():
            previous = attribution[day][period]
            assert values["n"] == previous["n"] > 0
            for key in ("base", "pair"):
                near(values[key]["original"], previous[key]["original"])
                near(values[key]["shifted"], previous[key]["residual"])
    summary = {
        "maximum_relative_J": max_error,
        "above_005": sum(r["error"]["RVB"]["shifted"] > 0.05 for r in records.values()),
    }
    for key in ("base", "pair"):
        outputs = summary[key] = {}
        for period in ("before", "all", "late"):
            rows = [v["travel"][period][key] for v in records.values()]
            old = [r["original"] for r in rows]
            for mode in ("daily", "subdaily", "shifted", "opposite"):
                res = difference(old, [r[mode] for r in rows])
                res["supported"] = (
                    period == "all" and res["wins"] >= 5 and res["minimum"] > 0 and res["gain"] > 0.02824
                )
                outputs.setdefault(period, {})[mode] = res
        for mode in ("daily", "subdaily"):
            others = outputs.setdefault("all_sites", {})

            def by_start(k, key=key):
                return [mean(x[key][k] for x in r["sites"].values()) for r in records.values()]

            others[mode] = difference(by_start("original"), by_start(mode))
            site_out = outputs.setdefault("by_site", {})
            for s in prior["stations"]:
                active = [v["sites"][s][key] for v in records.values() if s in v["sites"]]
                site_out.setdefault(s, {})[mode] = difference(
                    [x["original"] for x in active], [x[mode] for x in active]
                )
    summary["supported"] = all(summary[k]["all"]["daily"]["supported"] for k in ("base", "pair"))
    return summary


def forecasts(folder):
    d = read(folder / "levels.json")
    old = read(PREVIOUS / "levels.json")
    controls = (
        "base",
        "moving",
        "partition",
        "hold",
        "discount",
        "average",
        "coherence",
        "residual",
        "pair",
        "anchor",
        "share",
    )
    times(d, old, controls)
    assert d["lead"]["all"]["n"] == 50345
    assert set(d["checks"]) == {"anchor_exact", "anchor_solver", "share_exact", "share_solver"}
    for m, v in d["checks"].items():
        guard(d, m, v)
    ev = read(folder / "changes.json")
    verify_events(ev, d)
    for day, r in d["issues"].items():
        meta = r["meta"]
        assert set(meta["ledger"]) == {"anchor", "share"}
        audit(meta["ledger"], old["issues"][day]["meta"])
    checks = d["checks"]
    primary = checks["share_solver"]["base"]
    sites = sum(v < 1 for v in primary["site"].values())
    both = all(
        d["regions"][k]["mean"]["share_solver"] < d["regions"][k]["mean"]["base"] for k in ("west", "inland")
    )
    solver = primary["passed"] and both and sites >= 4
    point = (
        checks["share_exact"]["passed"]
        and ev["summary"]["share_exact"]["passed"]
        and ev["summary"]["share_exact"]["rmse"] < ev["summary"]["pair"]["rmse"]
    )
    arms = {
        m: comparison(d["lead"]["all"]["starts"], "share_" + m, "anchor_" + m) for m in ("solver", "exact")
    }
    source = read(PREVIOUS / "decisions.json")["source"]["share"]["passed"]
    return {
        "source": source,
        "sites": sites,
        "both": both,
        "solver": solver,
        "point": point,
        "against_anchor": arms,
        "eligible": source and solver and point and all(v["passed"] for v in arms.values()),
    }


if __name__ == "__main__":
    a = diagnose(HERE)
    b = forecasts(HERE)
    assert a == read(HERE / "attribution-summary.json")
    assert b == read(HERE / "decision.json")
    print("Attribution support", a["supported"], "Maximum heat mismatch", a["maximum_relative_J"])
    print("Forecast", b)
