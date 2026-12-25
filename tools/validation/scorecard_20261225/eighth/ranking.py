"""Check previous and original controls against the same samples as the trial."""

import math
import sys
from statistics import mean

import gates
from gates import HERE as SEVEN
from gates import OUT, read, references

from periods import NEW, OLD

PRIOR = SEVEN / "evidence"


def phase_pairs(a, b):
    first, second = [], []
    assert len(a) == len(b) > 0
    for x, y in zip(a, b, strict=True):
        assert x[:3] == y[:3] and x[4] == y[4]
        for array, v in zip((first, second), (x, y)):
            assert v[0] <= v[2] < v[1] and v[0] <= v[3] < v[1]
            array.append(10 * abs(v[3] - v[2]))
    return first, second


def flow_pairs(old, new):
    grouped = {"ebb": [], "flood": []}
    for k, (u, y, m, n) in enumerate(
        zip(
            old["tidal"]["west_ms"],
            old["trace"]["lower"]["observed"],
            old["trace"]["lower"]["model"],
            new["trace"]["lower"]["model"],
            strict=True,
        )
    ):
        assert new["trace"]["lower"]["observed"][k] == y and y is not None
        grouped["ebb" if u <= 0 else "flood"].append(((m - y) ** 2, (n - y) ** 2))
    assert [len(q) for q in grouped.values()] == [171, 309]
    return {
        name: [math.sqrt(mean(x)) for x in zip(*series)]
        for name, series in grouped.items()
    }


def score(group, method, extra=False, partial=False):
    nl = group == "nl"
    main = "scores" if nl else "all"
    target = "gradient" if nl else "lower"
    previous = "local" if nl else "energy"
    rows, misses, timing, flow, final = {}, [], {}, {}, []
    pairs = []
    for p in OLD[group] + (NEW[group] if extra else []):
        key = f"{group}_{method}_{p}"
        if partial and not (OUT / (key + ".json")).exists():
            continue
        new = read(key)
        if p in OLD[group]:
            if p in gates.NEW[group]:
                base = read(f"{group}_base_{p}", PRIOR)
                old = read(("nl_wave_local_" if nl else "bay_energy_") + p, PRIOR)
            else:
                base, old = references(group, p)
                if nl:
                    old = read("nl_wave_local_" + p, PRIOR)
        else:
            base = read(f"{group}_base_{p}")
            old = read(f"{group}_{previous}_{p}")
        if nl:
            assert max(new["relative_error"]) < 1e-9 and new["mixing_error"] < 1e-10
            assert max(new["missing"]) <= 144
            assert all(base[k] == old[k] == new[k] for k in ("start", "end"))
            a, b = phase_pairs(old["tides"], new["tides"])
            timing[p] = [len(a), mean(a), mean(b)]
            if p == "sep25" and sum(b) >= sum(a):
                misses.append("September timing")
        else:
            d = new["diagnostics"]
            assert (
                d["exchanges"] == 8640
                and max(
                    *new["max_remap_relative_error"],
                    d["max_salt_error"],
                    d["mixing_error"],
                )
                < 1e-10
            )
        for category in [main, "last5"] if p == "flood" else [main]:
            label = p if category == main else "last5"
            size = 1152 if nl else 480 if category == "last5" else 1344
            metrics = rows[label] = {}
            assert set(base[category]) == set(old[category]) == set(new[category])
            for name, x in new[category].items():
                vals = [d[category][name] for d in (base, old, new)]
                n = x["n"]
                assert size * 0.9 <= n <= size and all(
                    v["n"] == n and abs(v["observed"] - x["observed"]) < 1e-6
                    for v in vals
                )
                s = [v["rmse"] for v in vals]
                assert all(math.isfinite(y) and y >= 0 for y in s)
                metrics[name] = {
                    "n": n,
                    "rmse": s,
                    "bias": [v["bias"] for v in vals[1:]],
                }
                if s[2] >= s[0]:
                    misses.append(label + " " + name)
                if (
                    name == target
                    and (p in NEW[group] or label == "last5")
                    and s[2] >= s[1]
                ):
                    misses.append(label + " target")
                pairs.append(s)
        if p == "flood":
            old = read("bay_energy_flood", PRIOR)
            flow = flow_pairs(old, new)
            for name, (a, b) in flow.items():
                if b > a or (name == "ebb" and b == a):
                    misses.append(name + " deep")
            a, b = (v["last_day"]["lower"] for v in (old, new))
            assert a["n"] == b["n"] == 96 and a["observed"] == b["observed"]
            final = [a["observed"], a["modeled"], b["modeled"]]
            if abs(b["bias"]) >= abs(a["bias"]):
                misses.append("final day")
    overall = {}
    if nl:
        for k, periods in [("development", OLD[group]), ("validation", NEW[group])]:
            t = [timing[p] for p in periods if p in timing]
            if t:
                n = sum(x[0] for x in t)
                overall[k] = [n, *[sum(x[0] * x[i] for x in t) / n for i in (1, 2)]]
                if k == "development" and not partial:
                    assert n == 142
                if overall[k][2] >= overall[k][1]:
                    misses.append(k + " timing")
    pooled = {}
    for name in next(iter(rows.values())):
        a = [v[name] for k, v in rows.items() if k != "last5"]
        n = sum(x["n"] for x in a)
        rms = [
            math.sqrt(sum(x["n"] * x["rmse"][i] ** 2 for x in a) / n) for i in range(3)
        ]
        bias = [mean(abs(x["bias"][i]) for x in a) for i in (0, 1)]
        pooled[name] = {"n": n, "rmse": rms, "mean_abs_bias": bias}
        if rms[2] > rms[1] or (nl and name == target and rms[2] == rms[1]):
            misses.append("pooled " + name)
        if nl and name == target and bias[1] >= bias[0]:
            misses.append("difference bias")
    return {
        "method": method,
        "rows": rows,
        "pooled": pooled,
        "timing": timing,
        "overall": overall,
        "flow": flow,
        "last_day": final,
        "misses": misses,
        "comparisons": len(pairs),
        "beats_original": sum(s[2] < s[0] for s in pairs),
        "beats_previous": sum(s[2] < s[1] for s in pairs),
        "qualified": extra and not partial and not misses,
    }


if __name__ == "__main__":
    group = sys.argv[1]
    choices = sys.argv[2:] or sorted(
        {p.stem.split("_")[1] for p in OUT.glob(group + "_*.json")}
    )
    for method in choices:
        if method == "base" or method.startswith("-"):
            continue
        try:
            r = score(group, method, "--extra" in sys.argv, "--strict" not in sys.argv)
        except (StopIteration, FileNotFoundError):
            continue
        print(
            method,
            len(r["rows"]),
            [round(v["rmse"][2]) for v in r["pooled"].values()],
            [round(v[2], 1) for v in r["overall"].values()],
            round(r["timing"].get("sep25", [0])[-1]),
            [round(v[-1]) for v in r["flow"].values()],
            r["misses"],
        )
