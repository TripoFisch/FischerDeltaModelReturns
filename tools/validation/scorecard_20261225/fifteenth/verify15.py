"""Offline reproduction of all decisions. Requires only the standard library."""

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
sys.path[1:1] = [
    str(HERE.parent / x)
    for x in (
        "fourteenth",
        "thirteenth",
        "twelfth",
        "eleventh",
        "tenth",
        "ninth",
        "eighth",
        "seventh",
    )
]
from gates import OUT, read
from verdict import verify

from evaluate15 import score
from period15 import NEW, OLD, WINTER
from wave_check15 import assess


def check_reference(group, p, old):
    key = (
        "bay_current_" + p
        if group == "bay"
        else ("winter" if p in WINTER else "nl")
        + "_loop-mid-lower-gates-flushed-plume-steady_"
        + p
    )
    d = read(key, HERE.parent / "thirteenth/evidence")
    assert dict(d, trial="current") == old, p


def traces(group, r, p, old):
    nl = group == "nl"
    stats = r["scores" if nl else "all"]
    field = "trace" if nl else "series"
    data = r[field]
    for name in set(stats) - {"gradient"}:
        assert data[name]["observed"] == old[field][name]["observed"]
        verify(data[name], stats[name])
    if nl:
        y, m = (data["lower"][k] for k in ("observed", "model"))
        for a, b, i, j, top, est in r["tides"]:
            assert max(y[a:b]) == y[i] == top and max(m[a:b]) == m[j] == est
            assert y.index(top, a, b) == i and m.index(est, a, b) == j
    else:
        assert data["first"] == old[field]["first"] and data["interval"] == 900
        if p == "flood":
            for name in ("upper", "lower"):
                for key in ("observed", "model"):
                    assert data[name][key][-480:] == r["trace"][name][key]

    def diff(k):
        return [
            a - b if a is not None and b is not None else None
            for a, b in zip(data["lower"][k], data["upper"][k], strict=True)
        ]

    verify({k: diff(k) for k in ("observed", "model")}, stats["gradient"])


def evaluate():
    manifest = read("experiments", HERE)
    result = {
        "sandy": assess(),
        "preferred": {"sandy": "unchanged"},
        "rmse_order": ["original", "previous", "candidate"],
    }
    for group, region in (("nl", "rotterdam"), ("bay", "benicia")):
        config = manifest[group]
        method = config["selection"]
        frozen = json.loads((HERE / "frozen.json").read_bytes())
        assert config["reserved"] == (group in frozen)
        reserved = NEW[group] if config["reserved"] else []
        if reserved:
            assert len(reserved) == 2 and frozen[group] == method
        assert set(config["runs"][method]) == set(OLD[group] + reserved)
        for p in OLD[group] + reserved:
            old = read(f"{group}_current_{p}")
            if p in OLD[group]:
                check_reference(group, p, old)
            for name in ("current", method):
                traces(group, read(f"{group}_{name}_{p}"), p, old)
        trials = result[group + "_trials"] = {}
        for name, names in config["runs"].items():
            if name in ("base", "current"):
                continue
            if name != method:
                assert not set(names) & set(NEW[group])
            full = set(OLD[group]) <= set(names)
            v = score(group, name, partial=not full)
            trials[name] = dict(
                full=full,
                development_periods=len(set(OLD[group]) & set(names)),
                **{k: x for k, x in v.items() if k not in ("rows", "peaks", "timing")},
            )
        dev = score(group, method)
        if not reserved:
            # No new data should be opened after a failed development test.
            assert dev["misses"] and not dev["qualified"]
            assert all(t["misses"] for t in trials.values() if t["full"])
            result[region + "_development"] = dev
            result[region] = dev
            result["preferred"][region] = "current"
            continue
        assert not dev["misses"]
        result[region + "_development"] = dev
        final = result[region] = score(group, method, extra=True)
        assert all(p in final["rows"] for p in NEW[group])
        assert final["comparisons"] == {"nl": 76, "bay": 66}[group]
        if group == "nl":
            assert final["overall"]["n"] > 237
        result["preferred"][region] = method if final["qualified"] else "current"
    assert all(
        not rec["passed"]
        for run in result["sandy"].values()
        for rec in run["nested"].values()
    )
    timing_checks(result)
    return result


def timing_checks(result):
    comparison = result["rotterdam"]
    assert comparison["comparisons"] == comparison["beats_original"] == 76
    assert comparison["misses"] == ["timing"]
    assert result["rotterdam_development"]["overall"]["n"] == 287
    assert (
        comparison["overall"]["n"] == 315 and comparison["groups"]["reserve"]["n"] == 28
    )
    assert comparison["returning"]["wins"] == 6
    screen = read("screen")
    assert list(screen) == ["jan11", "jul21", "feb21", "jan26"]
    assert max(screen["jul21"]["missing"]) > 144
    assert min(screen["feb21"]["coverage"]) < 0.9 * 1152
    for p in NEW["nl"]:
        assert (
            min(screen[p]["coverage"]) >= 0.9 * 1152 and screen[p]["deep_mean"] < 11000
        )
    full = [v for v in result["nl_trials"].values() if v["full"] and not v["misses"]]
    best = min(
        full, key=lambda v: (v["pooled"]["lower"]["rmse"][2], v["overall"]["mae"][1])
    )
    assert best["method"] == comparison["method"]
    for p in OLD["nl"] + NEW["nl"]:
        curve = read("nl_" + comparison["method"] + "_" + p)["transition"]
        assert len(curve["length"]) == len(curve["salinity"]) == 1440
        assert all(55 <= v <= 2640 for v in curve["length"])
        assert all(
            abs(a - b) < 100 for a, b in zip(curve["length"], curve["length"][1:])
        )
    for mode in ("current", "cycle-4-17-20", comparison["method"]):
        path = read(f"path_{mode}_feb24")
        assert len(path["cells"]) == 18 and len(path["data"]) == 1152
        assert all(
            len(row) == 18 and all(len(v) == 9 for v in row) for row in path["data"]
        )
    for mode in ("current", result["benicia"]["method"], "series-all"):
        h = read(f"transect_{mode}_flood")
        assert h["index"] == list(range(9, 30)) and len(h["final"]) == 96
        if mode == "current":
            assert h == read(
                "transect_current_flood", HERE.parent / "thirteenth/evidence"
            )
    current = read("bay_current_flood")
    current.pop("series")
    assert dict(current, trial="open-all") == read("bay_open-all_flood")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions to verify this benchmark")
    r = evaluate()
    if "--save" in sys.argv:
        (OUT / "decisions.json").write_text(
            json.dumps(r, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )
    else:
        assert read("decisions") == r
    print(r["preferred"])
