"""Verify aggregate controls, transport arithmetic and decisions without gauges."""

import hashlib
import math
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PULSE = HERE.parent / "delta_heat_pulses_20261230"
sys.path.insert(0, str(PULSE))
from review_scores import guard, read, times, verify_events


def near(x, y):
    assert math.isclose(x, y, abs_tol=1e-10, rel_tol=1e-10), (x, y)


def verify_mix(r, extra, mode):
    x = extra["mixtures"][mode]
    path = r["path"][mode]
    name = "mixed" if mode == "branch" else "mixed_fast"
    past = x["arrival"]
    for i, f in enumerate(x["later"]):
        at = r["delta"]["anchor"][i]
        if not f or not past:
            near(extra["delta"][name][i], r["delta"][mode][i])
            continue
        for v in (f, past):
            total = sum(a["rate"] for a in v.values())
            assert total > 0.0
            for a in v.values():
                near(a["rate"] / total, a["weight"])
        gain = {k: f[k]["weight"] * f[k]["contrast"] - past[k]["weight"] * past[k]["contrast"] for k in f}
        near(extra["delta"][name][i], at + sum(gain.values()))
        if mode != "branch":
            continue
        factors = {k: math.exp(-max(0, 24 * (i + 1) - a["lag_h"]) / a["lag_h"]) for k, a in path.items()}
        near(extra["delta"]["fade"][i], at + sum(gain[k] * factors[k] for k in path))
        near(
            extra["delta"]["share"][i],
            at + sum((f[k]["weight"] - past[k]["weight"]) * past[k]["contrast"] for k in path),
        )
        near(
            extra["delta"]["fixed_fade"][i],
            at
            + sum(
                factors[k] * r["weights"][k] * a["decay"] * (a["change"][i] or 0.0) for k, a in path.items()
            ),
        )


def inputs(folder):
    supply = read(folder / "supply.json")
    prior = read(PULSE / "forecast.json")["issues"]
    mix = read(folder / "mix.json")
    region = HERE.parents[2] / "regions/sf-bay-delta"
    for k, h in supply["maps"].items():
        assert hashlib.sha256((region / (k + ".json")).read_bytes()).hexdigest() == h
    assert set(supply["starts"]) == set(prior) == set(mix)
    results = {}
    assert sum(r["n"] for r in supply["starts"].values()) == 6547
    for d, r in supply["starts"].items():
        old = prior[d]["meta"]
        assert r["issue"] == old["issue"] and r["water"] == old["water"] and r["cycle"] < r["issue"]
        assert r["n"] == old["source"]["n"] and r["depth"] == old["source"]["depth_m"]
        for m in ("last", "constant"):
            assert r["scores"][m] == old["source"]["scores"][m]
        for k, p in r["records"].items():
            for x in p.values():
                assert x["last"] <= r["issue"] and x["by_issue"] == 0 and 0 < x["hours"] <= 168
            near(r["weights"][k], r["flow"][k] / sum(r["flow"].values()))
        for mode, speed in (("branch", 0.5), ("slow", 0.35), ("fast", 1.0), ("join", 0.5)):
            path = r["path"][mode]
            for k, p in path.items():
                tau = round(p["distance_m"] / (speed * 3600))
                assert tau == p["lag_h"]
                near(p["decay"], math.exp(-r["exchange"] * tau * 3600 / (4186000 * r["depth"])))
            for i, a in enumerate(r["delta"]["anchor"]):
                parts = {k: r["weights"][k] * v["decay"] * (v["change"][i] or 0.0) for k, v in path.items()}
                predicted = a + sum(parts.values())
                near(r["delta"][mode][i], predicted)
                if mode == "branch":
                    for k, v in parts.items():
                        near(r["delta"]["omit_" + k][i], predicted - v)
                    weather = sum(r["weights"][k] * v["weather"][i] for k, v in path.items())
                    near(r["delta"]["path"][i], predicted + weather)
                    near(r["delta"]["atmos"][i], a + weather)
            if mode in ("branch", "fast"):
                verify_mix(r, mix[d], mode)
        combined = {**r["scores"], **mix[d]["scores"]}
        for x in combined.values():
            assert abs(x["bias"]) <= x["rmse"] + 1e-9
        results[d] = {k: v["rmse"] for k, v in combined.items()}
    return results


def comparison(rows, m, ctrl):
    gain = [r[ctrl] - r[m] for r in rows.values()]
    wins = sum(g > 0 for g in gain)
    low = min(mean(gain[:i] + gain[i + 1 :]) for i in range(len(gain)))
    return {"wins": wins, "minimum": low, "passed": wins >= 5 and low > 0 and mean(gain) > 0}


def source_checks(folder):
    rows = inputs(folder)
    tests = {}
    for m in next(iter(rows.values())):
        controls = ("last", "constant", "anchor")
        if m in ("mixed", "mixed_fast", "share", "fade", "fixed_fade"):
            controls += ("branch",)
        tests[m] = {"mean": mean(x[m] for x in rows.values())}
        tests[m].update({k: comparison(rows, m, k) for k in controls})
        tests[m]["passed"] = all(tests[m][k]["passed"] for k in controls)
    return tests


def contrast_test(values):
    x, *others = values
    if any(v is None for v in values):
        return False
    return abs(x) >= 1 and all(abs(y) >= 0.5 * abs(x) and x * y > 0 for y in others)


def neighbors(folder):
    survey = read(folder / "neighbors.json")
    assert (
        survey["registry"]
        == hashlib.sha256((HERE.parents[2] / "regions/sf-bay-delta/region.toml").read_bytes()).hexdigest()
    )
    sources = read(folder / "supply.json")["starts"]
    assert set(sources) == set(survey["records"])
    out = {}
    for reach in ("american", "feather"):
        matched = []
        differences = {"same": [], "travel": []}
        for day, g in survey["records"].items():
            rows = list(g[reach].values())
            prior = sources[day]
            assert len(rows) == 3 and rows[0]["same"] == prior["path"]["branch"][reach]["change"][-1]
            for v in rows:
                assert v["offset"] <= 2000 and v["support"]["last"] <= prior["issue"]
                assert v["support"]["by_issue"] == 0
            shared = True
            for k, values in differences.items():
                ref = rows[0][k]
                values.extend(abs(r[k] - ref) for r in rows[1:] if r[k] is not None and ref is not None)
                shared = shared and contrast_test([v[k] for v in rows])
            if shared:
                matched.append(day)
        out[reach] = {"matched": matched, "spread": {k: mean(v) for k, v in differences.items()}}
    return out


def decisions(folder):
    source = source_checks(folder)
    d = read(folder / "levels.json")
    ev = read(folder / "changes.json")
    times(
        d,
        read(PULSE / "forecast.json"),
        ("base", "moving", "partition", "hold", "discount", "average", "coherence", "residual", "pair"),
    )
    assert d["lead"]["all"]["n"] == 50345
    for m, v in d["checks"].items():
        guard(d, m, v)
    verify_events(ev, d)
    pulses = read(PULSE / "pulses.json")
    for date, r in d["issues"].items():
        meta = r["meta"]
        for prefix in ("", "mix_"):
            assert meta[prefix + "budget"]["relative_error"] < 1e-7 and len(meta[prefix + "solver"]) == 64
            for s, row in meta[prefix + "discrepancy"].items():
                assert row["eligible"] == (pulses[date]["response"][s]["eligible"] and row["rms"] < 0.05)
    exact = {}
    point = {
        k: v["passed"]
        and ev["summary"][k]["passed"]
        and ev["summary"][k]["rmse"] < ev["summary"]["pair"]["rmse"]
        for k, v in d["checks"].items()
        if not k.endswith("solver")
    }
    for mode, prefix in (("branch", ""), ("mixed", "mix_")):
        solver = prefix + "solver"
        direct = prefix + "direct"
        base = d["checks"][solver]["base"]
        both = all(
            d["regions"][k]["mean"][solver] < d["regions"][k]["mean"]["base"] for k in ("west", "inland")
        )
        sites = sum(v < 1 for v in base["site"].values())
        passed = base["passed"] and both and sites >= 4
        exact[mode] = {
            "physical": passed,
            "both": both,
            "sites": sites,
            "anchor": comparison(d["lead"]["all"]["starts"], direct, "anchor"),
            "eligible": passed and source[mode]["passed"] and point[direct],
        }
    return {"neighbors": neighbors(folder), "source": source, "exact": exact, "station": point}


if __name__ == "__main__":
    result = decisions(HERE)
    assert result == read(HERE / "decisions.json")
    print(result["exact"], result["station"])
