"""Launch resampling with observations held together in each historical period."""

import itertools
import json
import math
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
METHODS = ("channel", "hold", "routine", "damped")
BANDS = ("all", "days_8_14", "changes")


@lru_cache(maxsize=8)
def samples(n):
    out = []
    for group in itertools.combinations_with_replacement(range(n), n):
        counts = Counter(group)
        multiplicity = math.factorial(n) // math.prod(
            math.factorial(v) for v in counts.values()
        )
        out.append((group, multiplicity))
    assert sum(freq for _, freq in out) == n**n
    return out


def quantile(sorted_weights, rank):
    at = 0
    for x, w in sorted_weights:
        at += w
        if at >= rank:
            return x
    raise ValueError("Outside weighted support")


def contrast(delta):
    n = len(delta)
    mean = fmean(delta)
    out = {
        "date_changes": delta,
        "benefit_count": sum(t < 0 for t in delta),
        "mean": mean,
    }
    if n == 1:
        return out
    draws = sorted(
        (fmean(delta[i] for i in group), weight) for group, weight in samples(n)
    )
    out["central_95"] = [quantile(draws, math.ceil(n**n * p)) for p in (0.025, 0.975)]
    patterns = itertools.product((1, -1), repeat=n)
    count = sum(
        abs(fmean(x * y for x, y in zip(delta, p, strict=True))) >= abs(mean) - 1e-14
        for p in patterns
    )
    out["flip_probability"] = count / (2**n)
    return out


def group(pairs, allowed):
    rows = {}
    for d, m in pairs.items():
        subset = sorted(set(m) & allowed)
        if not subset:
            continue
        row = {"sites": subset}
        for k in BANDS:
            cells = [m[s]["bands"][k] for s in subset]
            assert all(cells)
            row[k] = {
                "n": sum(v["n"] for v in cells),
                "rmse": {key: fmean(v["rmse"][key] for v in cells) for key in METHODS},
            }
        rows[d] = row
    result = {"dates": rows, "sites": sorted(allowed), "comparisons": {}}
    for key in BANDS:
        points = [r[key]["rmse"] for r in rows.values()]
        result["comparisons"][key] = {
            "n": sum(r[key]["n"] for r in rows.values()),
            "rmse": {a: fmean(p[a] for p in points) for a in METHODS},
            "change": {
                a: contrast([p["damped"] - p[a] for p in points])
                for a in METHODS
                if a != "damped"
            },
        }
    return result


def analysis():
    full = json.loads((ROOT / "thermdecay.json").read_bytes())["issues"]
    details = json.loads((ROOT / "pondchannels.json").read_bytes())["details"]
    pairs = {
        d: {s: v for s, v in r["stations"].items() if "bands" in v}
        for d, r in full.items()
    }
    ids = sorted(r["issue"] for r in full.values())
    assert len(ids) == 7 and all(
        b - a >= 336 * 3600 for a, b in itertools.pairwise(ids)
    )
    present = set().union(*pairs.values())
    additional = {s for s in present if details[s]["eligible"]}
    fixed = {s for s in additional if all(s in v for v in pairs.values())}
    first = {s for s in additional if sum(s in v for v in pairs.values()) == 1}
    earlier = {s for s in present if details[s]["original"]}
    return {
        k: group(pairs, g)
        for k, g in (
            ("additional", additional),
            ("fixed", fixed),
            ("once", first),
            ("earlier", earlier),
        )
    }


if __name__ == "__main__":
    import os

    out = analysis()
    (Path(os.environ["U"]) / "thermblocks.json").write_text(
        json.dumps(out, allow_nan=False, indent=2) + "\n"
    )
    for key, g in out.items():
        print(key, g["sites"])
        for k, x in g["comparisons"].items():
            print(k, x["n"], [round(n, 5) for n in x["rmse"].values()])
            if k == "all":
                for p, v in x["change"].items():
                    print(
                        p,
                        round(v["mean"], 4),
                        v["benefit_count"],
                        [round(x, 5) for x in v.get("central_95", [])],
                        v.get("flip_probability"),
                    )
