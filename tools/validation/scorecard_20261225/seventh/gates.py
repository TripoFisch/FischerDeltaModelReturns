"""Recompute the promotion checks using only the archived paired values."""

import json
import math
import os
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))
SIX = HERE.parent / "sixth" / "evidence"
FIVE = HERE.parent / "fifth" / "evidence"
FOUR = HERE.parent / "fourth" / "evidence"
PERIODS = {
    "nl": ["aug25", "extra", "sep24", "late", "oct", "jan25", "jan24", "pia", "autumn"],
    "bay": [
        "flood",
        "autumn",
        "spring",
        "summer",
        "winter",
        "oct24",
        "feb25",
        "mar23",
        "oct25",
    ],
}
NEW = {"nl": ["oct23nl", "sep25"], "bay": ["apr23", "feb26"]}


def read(name, folder=OUT):
    return json.loads((folder / (name + ".json")).read_bytes())


def references(group, p):
    if p in NEW[group]:
        return [
            read(f"{group}_{m}_{p}")
            for m in ("base", "local" if group == "nl" else "energy")
        ]
    if group == "bay":
        if p in ("mar23", "oct25"):
            base = read(f"bay_base_{p}", SIX)
        elif p in ("oct24", "feb25"):
            base = read(f"blind_{p}_base", FIVE)
        else:
            base = read("base_" + p, FOUR)
        old = read("bay_energy_" + p, SIX)
    elif p in ("aug25", "jan24"):
        base, old = (read(f"blind_{p}_{k}", FIVE) for k in ("base", "local"))
    else:
        base = read(
            "held_control" if p in ("sep24", "jan25") else "maas_control", FOUR
        )[p]
        old = read("nl_local", FIVE)[p]
    return base, old


def salt(group, method, extra=False, partial=False):
    nl = group == "nl"
    main = "scores" if nl else "all"
    goal = "gradient" if nl else "lower"
    rows = {}
    fail = []
    phases = [[], []]
    final = []
    for p in PERIODS[group] + (NEW[group] if extra else []):
        key = f"{group}_{method}_{p}"
        if partial and not (OUT / (key + ".json")).exists():
            continue
        ref, old = references(group, p)
        new = read(key)
        if nl:
            assert max(new["relative_error"]) < 1.0e-9 and new["mixing_error"] < 1.0e-10
            assert max(new["missing"]) <= 144
            assert all(ref[k] == old[k] == new[k] for k in ("start", "end"))
            timing = read("nl_local_" + p)
            for name in new["scores"]:
                assert (
                    abs(old["scores"][name]["rmse"] - timing["scores"][name]["rmse"])
                    < 1e-5
                )
            assert len(new["tides"]) == len(timing["tides"]) > 0
            for x, y in zip(timing["tides"], new["tides"]):
                assert x[:3] == y[:3] and x[4] == y[4]
                for arr, t in zip(phases, (x, y)):
                    arr.append(10 * abs(t[3] - t[2]))
        else:
            diag = new["diagnostics"]
            assert diag["exchanges"] == 8640
            assert (
                max(
                    *new["max_remap_relative_error"],
                    diag["max_salt_error"],
                    diag["mixing_error"],
                )
                < 1e-10
            )
        for category in [main, "last5"] if p == "flood" else [main]:
            label = p if category == main else "last5"
            size = 1152 if nl else 480 if category == "last5" else 1344
            metrics = rows[label] = {}
            assert set(ref[category]) == set(old[category]) == set(new[category])
            for name, m in new[category].items():
                values = [r[category][name] for r in (ref, old, new)]
                n = m["n"]
                assert size * 0.90 <= n <= size and all(
                    r["n"] == n and abs(r["observed"] - m["observed"]) < 1e-6
                    for r in values
                )
                s = [r["rmse"] for r in values]
                assert all(math.isfinite(v) and v >= 0 for v in s)
                metrics[name] = {
                    "rmse": s,
                    "n": n,
                    "bias": [r["bias"] for r in values[1:]],
                }
                if s[2] > s[0] or (name != "gradient" and s[2] == s[0]):
                    fail.append(label + " " + name + " original")
                if (
                    name == goal
                    and (p in NEW[group] or label in ("aug25", "last5"))
                    and s[2] >= s[1]
                ):
                    fail.append(label + " target")
        if p == "flood":
            a, b = (r["last_day"]["lower"] for r in (old, new))
            assert a["n"] == b["n"] == 96 and a["observed"] == b["observed"]
            final = [a["observed"], a["modeled"], b["modeled"]]
            if abs(b["bias"]) >= abs(a["bias"]):
                fail.append("last day")
    pooled = {}
    for name in next(iter(rows.values())):
        a = [v[name] for p, v in rows.items() if p != "last5"]
        n = sum(x["n"] for x in a)
        rms = [
            math.sqrt(sum(x["n"] * x["rmse"][i] ** 2 for x in a) / n) for i in range(3)
        ]
        bias = [mean(abs(x["bias"][i]) for x in a) for i in (0, 1)]
        pooled[name] = {"n": n, "rmse": rms, "mean_abs_bias": bias}
        if rms[2] > rms[1] or (nl and name == goal and rms[2] == rms[1]):
            fail.append("pooled " + name)
        if nl and name == goal and bias[1] >= bias[0]:
            fail.append("gradient bias")
    scores = [x["rmse"] for r in rows.values() for x in r.values()]
    return {
        "method": method,
        "pooled": pooled,
        "rows": rows,
        "misses": fail,
        "last_day": final,
        "comparisons": len(scores),
        "better_than_original": sum(s[2] < s[0] for s in scores),
        "better_than_previous": sum(s[2] < s[1] for s in scores),
        "tidal_timing_min": [mean(a) for a in phases] if nl else [],
        "cycles": len(phases[0]),
        "qualified": not fail and extra and not partial,
    }


if __name__ == "__main__":
    for method in sys.argv[2:]:
        if method.startswith("-"):
            continue
        try:
            a = salt(
                sys.argv[1], method, "--extra" in sys.argv, "--partial" in sys.argv
            )
            print(
                method,
                len(a["rows"]),
                [round(x["rmse"][2], 1) for x in a["pooled"].values()],
                a["misses"],
                [round(x, 1) for x in a["tidal_timing_min"]],
                [round(x) for x in a["last_day"]],
            )
        except FileNotFoundError as e:
            print(str(e)[-42:])
