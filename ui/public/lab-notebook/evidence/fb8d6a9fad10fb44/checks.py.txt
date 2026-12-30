"""Exact passive pool probabilities, repeated trials and release-phase controls."""

from collections import defaultdict
from pathlib import Path
from statistics import fmean
import json
import math
import sys

HERE = Path(__file__).resolve().parent


def expected(tag, n, v0, v1):
    # One cubic metre per second. Ignore recirculation that immediately
    # returns to the same pool, for an effective external rate of one.
    if tag == "closed":
        return [1.0, 0.0, 0.0]
    rate = (v1 - v0) / 60.0
    start = v0 + 30.0 * rate if tag == "half" else v0
    if v1 == 0.0:
        return [0.0, 1.0, 0.0]
    h = 60.0 / v0 if not rate else math.log(v1 / start) / rate
    probabilities = [math.exp(-h) * h**i / math.factorial(i) for i in range(n)]
    gone = 1.0 - sum(probabilities)
    if tag == "split":
        return [*probabilities, 0.25 * gone, 0.75 * gone]
    return [*probabilities, gone, 0.0]


def compare(path):
    results = {}
    for version in ["old", "exp", "clock", "moving"]:
        cases = {}
        bins = defaultdict(list)
        seen = set()
        for line in (path / (version + ".txt")).read_text().splitlines():
            tag, n, seed, v0, v1, parts, *counts = line.split()
            n = int(n)
            key = (tag, n, float(v0), float(v1), int(parts))
            assert (key, seed) not in seen
            seen.add((key, seed))
            counts = list(map(int, counts))
            assert min(counts) >= 0 and len(counts) == n + 2 and sum(counts) == 20000
            target = expected(tag, n, float(v0), float(v1))
            shares = [x / 20000.0 for x in counts]
            delta = [abs(q - t) for q, t in zip(shares, target, strict=True)]
            fail = any(
                d > max(0.015, 5 * math.sqrt(t * (1 - t) / 20000))
                for d, t in zip(delta, target, strict=True)
            )
            group = (
                "steady"
                if tag == "steady"
                else "changing"
                if float(v0) != float(v1)
                else "routing"
            )
            for item in (
                group,
                group + "-" + parts,
                tag + "-" + str(n) + "-" + v0 + "-" + parts,
            ):
                bins[item].append((max(delta), sum(delta) / 2.0, fail))
            if tag == "closed":
                assert delta == [0.0, 0.0, 0.0]
        assert len(seen) == 189
        for label, arr in bins.items():
            cases[label] = dict(
                n=len(arr),
                worst=max(x[0] for x in arr),
                mean_distance=fmean(x[1] for x in arr),
                fail=sum(x[2] for x in arr),
            )
        results[version] = cases
        print(
            version,
            [
                (
                    g,
                    round(cases[g]["mean_distance"], 5),
                    round(cases[g]["worst"], 5),
                    cases[g]["fail"],
                )
                for g in ("steady", "changing", "routing")
            ],
        )
    return results


def phases(folder):
    pairs = [
        json.loads((folder / ("phase-" + v + ".json")).read_bytes())
        for v in ("old", "new")
    ]
    assert all(len(a) == 360 for a in pairs)
    groups = defaultdict(list)
    for a, b in zip(*pairs, strict=True):
        for key in ["bed", "mode", "dt", "lag", "seed", "water_in_m3"]:
            assert a[key] == b[key]
        for method, item in zip(("old", "new"), (a, b), strict=True):
            assert (
                abs(item["mass_min"] - 1) < 1e-10 and abs(item["mass_max"] - 1) < 1e-10
            )
            assert (
                item["high"] <= 2000
                and item["dry_at_end"] == 0
                and item["empty_minutes"] == 0
            )
            if b["bed"] == "closed":
                assert item["high"] == 0
            for key in (item["bed"], item["bed"] + "-" + str(item["lag"])):
                groups[(method, key)].append(item)
    result = {"old": {}, "new": {}}
    for (version, key), r in groups.items():
        result[version][key] = dict(
            runs=len(r),
            with_water=sum(k["water_in_m3"] > 1e-6 for k in r),
            with_entry=sum(k["high"] > 0 for k in r),
            later_fall=sum(k["last"] < k["high"] for k in r),
            maximum=max(k["high"] for k in r),
            last_total=sum(k["last"] for k in r),
            parcel_minutes=sum(k["parcel_minutes"] for k in r),
        )
    return result


def report(folder):
    c = compare(folder)
    assert sum(c["moving"][j]["fail"] for j in ["steady", "changing", "routing"]) == 0
    for label in ["steady", "changing", "routing"]:
        assert c["moving"][label]["mean_distance"] < c["old"][label]["mean_distance"]
    p = phases(folder)
    return dict(counts=c, phases=p)


if __name__ == "__main__":
    assert __debug__
    summary = report(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
    assert summary == json.loads((HERE / "summary.json").read_bytes())
    print("756 routing checks and 720 releases verified.")
