"""Independent paired launch scores and precise enumeration of cluster weights."""

import json
import math
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent


def allocations(n, slots):
    if slots == 1:
        yield (n,), 1
        return
    for k in range(n + 1):
        for tail, size in allocations(n - k, slots - 1):
            yield (k, *tail), size * math.comb(n, k)


def limits(values):
    n = len(values)
    masses = sorted(
        (sum(x * k for x, k in zip(values, allocation, strict=True)) / n, count)
        for allocation, count in allocations(n, n)
    )
    assert sum(c for _, c in masses) == n**n
    assert len(masses) == math.comb(2 * n - 1, n)
    total = 0
    bands = []
    for x, num in masses:
        total += num
        if len(bands) == 0 and 40 * total >= n**n:
            bands.append(x)
        if len(bands) == 1 and 40 * total >= 39 * n**n:
            bands.append(x)
    patterns = range(2**n)
    observed = abs(sum(values)) / n
    tails = 0
    for mask in patterns:
        v = sum((-1 if mask >> j & 1 else 1) * x for j, x in enumerate(values))
        tails += int(abs(v) / n >= observed - 1e-14)
    return bands, tails / (2**n)


def inspect(folder):
    src = json.loads((ROOT / "thermdecay.json").read_bytes())["issues"]
    data = json.loads((folder / "thermblocks.json").read_bytes())
    assert set(data["fixed"]["sites"]) | set(data["once"]["sites"]) == set(
        data["additional"]["sites"]
    )
    assert len(data["once"]["dates"]) == 1
    verdict = {}
    for group, r in data.items():
        passed = {}
        if group == "fixed":
            assert all(v["sites"] == r["sites"] for v in r["dates"].values())
        for band, m in r["comparisons"].items():
            rows = []
            for d, v in r["dates"].items():
                cells = [src[d]["stations"][s]["bands"][band] for s in v["sites"]]
                assert sum(v["n"] for v in cells) == v[band]["n"]
                for key, mean in v[band]["rmse"].items():
                    assert abs(fmean(a["rmse"][key] for a in cells) - mean) < 1.0e-12
                rows.append(v[band]["rmse"])
            assert sum(v[band]["n"] for v in r["dates"].values()) == m["n"]
            for key, mean in m["rmse"].items():
                assert abs(mean - fmean(a[key] for a in rows)) < 1.0e-12
            for baseline, check in m["change"].items():
                z = [a["damped"] - a[baseline] for a in rows]
                n = sum(v < 0 for v in z)
                assert check["date_changes"] == z and n == check["benefit_count"]
                assert abs(check["mean"] - fmean(z)) < 1.0e-12
                if len(z) < 7:
                    assert len(z) == 1 and "central_95" not in check
                    continue
                bounds, p = limits(z)
                assert (
                    max(
                        abs(x - y)
                        for x, y in zip(bounds, check["central_95"], strict=True)
                    )
                    < 1e-12
                )
                assert p == check["flip_probability"]
                if band != "changes" and baseline != "routine":
                    passed[band + "_" + baseline] = (
                        n >= 5 and bounds[1] < 0 and p < 0.05
                    )
        verdict[group] = {
            "tests": passed,
            "passes": bool(passed) and all(passed.values()),
        }
    return verdict


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    outcome = inspect(ROOT)
    assert outcome == json.loads((ROOT / "thermblocks-checks.json").read_bytes())
    print("Intact-launch comparisons", {k: x["passes"] for k, x in outcome.items()})
