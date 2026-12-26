"""Check previous and original controls against the same samples as the trial."""

import math
import sys
from statistics import mean

import gates
import period10
import period11
import periods
import windows
from gates import HERE as SEVEN
from gates import OUT, read, references

from period14 import NEW, OLD, WINTER
from period14 import PRIOR as ORIGINAL

THIRTEEN = SEVEN.parent / "thirteenth" / "evidence"

EIGHT = SEVEN.parent / "eighth" / "evidence"

ELEVEN = SEVEN.parent / "eleventh" / "evidence"
TEN = SEVEN.parent / "tenth" / "evidence"
NINE = SEVEN.parent / "ninth" / "evidence"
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


def peak_metrics(tides):
    def pair(fn):
        return [mean(fn(z[i]) for z in tides) for i in range(2)]

    return {
        "n": len(tides),
        "mae": pair(lambda x: abs(x[4] - x[5])),
        "bias": pair(lambda x: x[5] - x[4]),
        "time": pair(lambda x: 10 * abs(x[2] - x[3])),
        "measured": mean(z[0][4] for z in tides),
        "modeled": pair(lambda x: x[5]),
        "weak": [sum(z[i][5] < z[i][4] for z in tides) for i in range(2)],
    }


def score(group, method, extra=False, partial=False):
    nl = group == "nl"
    main = "scores" if nl else "all"
    target = "gradient" if nl else "lower"
    previous = "current"
    peaks = {}
    tides = []
    rows, misses, timing, flow, final = {}, [], {}, {}, []
    pairs = []
    rebound = {}
    for p in OLD[group] + (NEW[group] if extra else []):
        key = f"{group}_{method}_{p}"
        if partial and not (OUT / (key + ".json")).exists():
            continue
        new = read(key)
        if nl and p in WINTER:
            base = read(f"winter_current_{p}", THIRTEEN)
        elif nl and p in ("apr24nl", "dec25nl"):
            base = read(f"nl_base_{p}", THIRTEEN)
        elif nl and p in NEW[group]:
            base = read(f"nl_current_{p}")
        elif group == "bay" and p in period11.NEW[group]:
            base = read(f"{group}_base_{p}", ELEVEN)
        elif p in period10.NEW[group]:
            base = read(f"{group}_base_{p}", TEN)
        elif p in windows.NEW[group]:
            base = read(f"{group}_base_{p}", NINE)
        elif p in periods.NEW[group]:
            base = read(f"{group}_base_{p}", EIGHT)
        elif p in gates.NEW[group]:
            base = read(f"{group}_base_{p}", PRIOR)
        elif p in gates.PERIODS[group]:
            base = references(group, p)[0]
        else:
            base = read(f"{group}_base_{p}")
        old = read(f"{group}_{previous}_{p}")
        if "trace" in new and nl and "trace" in old:
            assert all(
                new["trace"][k]["observed"] == old["trace"][k]["observed"]
                for k in ("upper", "middle", "lower")
            )
        if not nl and "series" in new and "series" in old:
            assert all(
                new["series"][k]["observed"] == old["series"][k]["observed"]
                for k in ("upper", "lower")
            )
        if nl:
            assert max(new["relative_error"]) < 1e-9 and new["mixing_error"] < 1e-10
            assert max(new["missing"]) <= 144
            assert all(base[k] == old[k] == new[k] for k in ("start", "end"))
            a, b = phase_pairs(old["tides"], new["tides"])
            timing[p] = [len(a), mean(a), mean(b)]
            z = list(zip(old["tides"], new["tides"], strict=True))
            peaks[p] = peak_metrics(z)
            tides.extend(z)
            if p == "pia":
                assert len(z) == 13 and z[-5][0][0] == 759
                post = peaks[p]["post"] = peak_metrics(z[-5:])
                for key in ("time", "mae"):
                    if (
                        post[key][1]
                        >= read("decisions", THIRTEEN)["rotterdam"]["peaks"]["pia"][
                            "post"
                        ][key][0]
                    ):
                        misses.append("reopening " + key)
            if p == "feb24":
                for key in ("mae", "time"):
                    if peaks[p][key][1] >= peaks[p][key][0]:
                        misses.append(p + " " + key)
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
                if nl and p == "feb24" and name == "lower" and s[2] >= min(s[:2]):
                    misses.append("february deep")
                if nl and p in NEW[group] and name == "lower" and s[2] >= s[1]:
                    misses.append(p + " deep")
                if s[2] >= s[0] and (not nl or p in ORIGINAL):
                    misses.append(label + " " + name)
                if (
                    name == target
                    and not nl
                    and (p in NEW[group] or label == "last5")
                    and (s[2] >= s[1] if p in NEW[group] else s[2] > s[1])
                ):
                    misses.append(label + " target")
                if not nl or p in ORIGINAL:
                    pairs.append(s)
        if p == "flood":
            clock = read("bay_energy_flood", PRIOR)
            flow = flow_pairs(dict(old, tidal=clock["tidal"]), new)
            for name, (a, b) in flow.items():
                if b > a:
                    misses.append(name + " deep")
            a, b = (v["last_day"]["lower"] for v in (old, new))
            assert a["n"] == b["n"] == 96 and a["observed"] == b["observed"]
            final = [a["observed"], a["modeled"], b["modeled"]]
            obs, before, after = [
                v["trace"]["lower"][k][-96:]
                for v, k in [(old, "observed"), (old, "model"), (new, "model")]
            ]
            j = obs.index(max(obs))
            assert j == 60 and obs[j] == 10500
            rebound = {
                "max": [max(x) for x in [obs, before, after]],
                "at_peak": [x[j] for x in [obs, before, after]],
                "end": [x[-1] for x in [obs, before, after]],
                "last6": [
                    math.sqrt(
                        mean(
                            (y - m) ** 2
                            for y, m in zip(obs[-24:], x[-24:], strict=True)
                        )
                    )
                    for x in [before, after]
                ],
                "index": [x.index(max(x)) for x in [obs, before, after]],
            }
            for metric in ["max", "at_peak"]:
                y, c, t = rebound[metric]
                if abs(t - y) > abs(c - y):
                    misses.append(metric)
            if abs(rebound["index"][2] - j) > 2:
                misses.append("rebound clock")
            if rebound["last6"][1] > 0.8 * rebound["last6"][0]:
                misses.append("late RMSE")
            y, c, t = rebound["end"]
            if abs(t - y) >= abs(c - y):
                misses.append("last sample")
            if abs(b["bias"]) >= abs(a["bias"]):
                misses.append("final day")
    overall = {}
    groups = {}
    if nl:
        overall = peak_metrics(tides)
        if not partial:
            previous = read("decisions", THIRTEEN)["rotterdam"]
            assert sum(timing[p][0] for p in ORIGINAL) == 237
            for label, periods_, ref in [
                ("prior", ORIGINAL, previous),
                ("reserve", NEW[group], None),
            ]:
                if label == "reserve" and not extra:
                    continue
                assert len(periods_) == (19 if ref else 2)
                z = [
                    (u, v)
                    for p in periods_
                    for u, v in zip(
                        read("nl_current_" + p)["tides"],
                        read("nl_" + method + "_" + p)["tides"],
                        strict=True,
                    )
                ]
                detail = groups[label] = peak_metrics(z)
                vals = [rows[p]["lower"] for p in periods_]
                detail["deep"] = [
                    math.sqrt(
                        sum(x["n"] * x["rmse"][i] ** 2 for x in vals)
                        / sum(x["n"] for x in vals)
                    )
                    for i in (1, 2)
                ]
                for name in ["mae", "time", "deep"] if ref else ["mae", "deep"]:
                    before = (
                        (
                            ref["pooled"]["lower"]["rmse"][1]
                            if name == "deep"
                            else ref["overall"][name][0]
                        )
                        if ref
                        else detail[name][0]
                    )
                    if detail[name][1] >= before:
                        misses.append(label + " " + name)
        if overall["mae"][1] >= overall["mae"][0]:
            misses.append("peak mae")
        if abs(overall["bias"][1]) > abs(overall["bias"][0]):
            misses.append("peak bias")
        if overall["time"][1] > overall["time"][0]:
            misses.append("timing")
    pooled = {}
    for name in next(iter(rows.values())):
        a = [v[name] for k, v in rows.items() if k != "last5"]
        n = sum(x["n"] for x in a)
        rms = [
            math.sqrt(sum(x["n"] * x["rmse"][i] ** 2 for x in a) / n) for i in range(3)
        ]
        bias = [mean(abs(x["bias"][i]) for x in a) for i in (0, 1)]
        pooled[name] = {"n": n, "rmse": rms, "mean_abs_bias": bias}
        if rms[2] > rms[1] or (name == "lower" and rms[2] == rms[1]):
            misses.append("pooled " + name)
        if not nl and name == target and bias[1] > bias[0]:
            misses.append("deep bias")
    return {
        "method": method,
        "rows": rows,
        "pooled": pooled,
        "peaks": peaks,
        "groups": groups,
        "timing": timing,
        "overall": overall,
        "flow": flow,
        "last_day": final,
        "rebound": rebound,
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
            [round(r["overall"][k][1], 1) for k in ("mae", "bias", "time")]
            if group == "nl"
            else [round(v[-1]) for v in r["flow"].values()],
            r["misses"],
        )
