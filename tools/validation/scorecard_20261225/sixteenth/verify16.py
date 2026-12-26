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
        "fifteenth",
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

from evaluate16 import score
from period16 import NEW, OLD
from wave_check16 import assess


def check_reference(group, p, old):
    assert read(f"{group}_current_{p}", HERE.parent / "fifteenth/evidence") == old, p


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
    result["development_only"] = thin_checks()
    return result


def thin_checks():
    from evaluate14 import peak_metrics, phase_pairs

    # This is an a posteriori numerical experiment, never part of selection.
    assert not any((OUT / ("columnTest_" + p + ".json")).exists() for p in NEW["nl"])
    totals = {}
    tides = []
    errors = []
    count = 0
    for p in OLD["nl"]:
        a = read("nl_ebb-50_" + p)
        b = read("columnTest_" + p)
        assert a["start"] == b["start"] and a["end"] == b["end"]
        assert max(b["relative_error"]) < 1e-9 and b["mixing_error"] < 1e-10
        traces("nl", b, p, a)
        phase_pairs(a["tides"], b["tides"])
        tides.extend(zip(a["tides"], b["tides"], strict=True))
        count += b["coupled"]["count"]
        errors.append(b["coupled"]["error"])
        for m, v in b["scores"].items():
            x = a["scores"][m]
            assert v["n"] == x["n"]
            sums = totals.setdefault(m, [0.0, 0.0, 0])
            for i, r in enumerate((x, v)):
                sums[i] += r["rmse"] ** 2 * r["n"]
            sums[2] += x["n"]
    assert count > 0 and max(errors) < 1e-10
    return {
        "periods": len(OLD["nl"]),
        "rmse": {
            m: [(s / n) ** 0.5 for s in (x, y)] for m, (x, y, n) in totals.items()
        },
        "tides": peak_metrics(tides),
        "updates": count,
        "error": max(errors),
    }


def timing_checks(result):
    comparison = result["rotterdam"]
    assert comparison["comparisons"] == comparison["beats_original"] == 76
    assert result["rotterdam_development"]["overall"]["n"] == 315
    assert (
        comparison["overall"]["n"] == 342 and comparison["groups"]["reserve"]["n"] == 27
    )
    assert comparison["returning"]["wins"] == 6
    assert comparison["residual"]["minutes"] == [-30, -20]
    from datetime import date

    from period16 import PLAN

    screen = read("screen")
    assert list(screen) == list(PLAN)
    selected = []
    dates = [
        date.fromisoformat(read("nl_current_" + p)["start"][:10]) for p in OLD["nl"]
    ]
    for p, start in PLAN.items():
        if screen[p].get("overlap"):
            assert any(
                abs((d - date.fromisoformat(start)).days - 1) < 10 for d in dates
            )
        elif (
            screen[p].get("deep_mean", float("inf")) < 11000
            and min(screen[p].get("coverage", [0])) >= 0.9 * 1152
        ):
            selected.append(p)
    assert selected == NEW["nl"]
    full = [v for v in result["nl_trials"].values() if v["full"] and not v["misses"]]
    best = min(
        full, key=lambda v: (v["pooled"]["lower"]["rmse"][2], v["overall"]["mae"][1])
    )
    assert best["method"] == comparison["method"]
    for p in OLD["nl"] + NEW["nl"]:
        curve = read("nl_" + comparison["method"] + "_" + p)["transition"]
        assert len(curve["length"]) == len(curve["salinity"]) == 1440
        assert all(55 <= v <= 2640 for v in curve["length"])
    for mode in ("current", "spinmix200-2200", comparison["method"]):
        path = read(f"path_{mode}_jan26")
        assert len(path["cells"]) == 18 and len(path["data"]) == 1152
        assert all(
            len(row) == 18 and all(len(v) == 9 for v in row) for row in path["data"]
        )
    for mode in ("current", "jet-100", "jet-30"):
        h = read(f"transect_{mode}_flood")
        assert h["index"] == list(range(9, 30)) and len(h["final"]) == 96
        if mode == "current":
            assert h == read(
                "transect_current_flood", HERE.parent / "thirteenth/evidence"
            )
    for p in ("jan26", "feb22nl"):
        for m in ("current", comparison["method"]):
            col = read(f"column_{m}_{p}")
            ref = read(f"nl_{m}_{p}")
            assert col["start"] == ref["start"]
            assert [r[-1] for r in col["rows"]] == ref["trace"]["lower"]["model"]
    disabled = read("bay_jet-0_flood")
    assert disabled.pop("entrainment") == {
        "calls": 0,
        "volume_m3": 0.0,
        "salt_residual": 0.0,
    }
    assert dict(disabled, trial="bottleneck-all") == read("bay_bottleneck-all_flood")
    errors = []
    for name, periods in read("experiments", HERE)["bay"]["runs"].items():
        for p in periods:
            r = read(f"bay_{name}_{p}")
            if name not in ("jet-0", "current", "bottleneck-all"):
                d = r["entrainment"]
                assert d["calls"] == 1728 and d["volume_m3"] >= 0
                errors.append(d["salt_residual"])
    assert max(errors) < 1e-10
    result["max_exchange_error"] = max(errors)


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
