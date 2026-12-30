"""Review paired support, arithmetic and sensitivity across window sizes."""

import math
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from review_origins import difference, near, read

LENGTHS = ("24", "25", "48")


def report(rows, key, mode):
    reduced = {}
    for label in LENGTHS:
        values = [r[label][key] for r in rows]
        old = [v["original"]["total"] for v in values]
        after = [v[mode]["total"] for v in values]
        dif = difference(old, after)
        dif["fewer"] = sum(math.sqrt(a) - math.sqrt(b) > 1.0e-5 for a, b in zip(old, after, strict=True))
        dif["ties"] = sum(abs(math.sqrt(a) - math.sqrt(b)) <= 1.0e-5 for a, b in zip(old, after, strict=True))
        dif.pop("wins")
        slow = mean(v["original"]["slow"] - v[mode]["slow"] for v in values)
        fast = mean(v["original"]["fast"] - v[mode]["fast"] for v in values)
        near(slow + fast, dif["gain"])
        dif["slow_gain"] = slow
        dif["fast_gain"] = fast
        dif["slow_share"] = abs(slow) / (abs(slow) + abs(fast)) if slow or fast else 0.0
        reduced[label] = dif
    mid = reduced["25"]["gain"]
    same = all(v["gain"] * mid > 0 and v["slow_share"] >= 0.8 for v in reduced.values())
    gains = [r["25"][key]["original"]["total"] - r["25"][key][mode]["total"] for r in rows]
    omissions = [mean(gains[:i] + gains[i + 1 :]) for i in range(len(gains))]
    return {
        "slow_dominates": same and all(x * mid > 0 for x in omissions),
        "windows": reduced,
        "omissions": omissions,
    }


def summarize(folder):
    x = read(folder / "windows.json")
    orig = read(folder / "retrospective.json")
    assert set(x) == set(orig)
    support = dict.fromkeys(LENGTHS, 0)
    sites = set()
    for day, measurements in x.items():
        assert set(measurements) == set(orig[day]["sites"])
        sites.update(measurements)
        for s, row in measurements.items():
            for label, v in row.items():
                n = 4 * int(label) * v["windows"]
                assert 0.8 * n <= v["quarters"] <= min(n, orig[day]["sites"][s]["n"])
                support[label] += v["quarters"]
                for k in ("base", "pair"):
                    for p in v[k].values():
                        assert min(p.values()) >= 0
                        near(p["total"], p["slow"] + p["fast"])
    results = {"used": support, "excluded": {k: 50345 - v for k, v in support.items()}, "sites": {}}
    for s in sorted(sites):
        series = [v[s] for v in x.values() if s in v]
        out = results["sites"][s] = {}
        for key in ("base", "pair"):
            out[key] = {mode: report(series, key, mode) for mode in ("daily", "subdaily")}
    return results


if __name__ == "__main__":
    result = summarize(HERE)
    assert result == read(HERE / "windows-summary.json")
    print(result["used"])
