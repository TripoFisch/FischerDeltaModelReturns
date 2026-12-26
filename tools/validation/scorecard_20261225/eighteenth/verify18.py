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
        "seventeenth",
        "sixteenth",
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

from evaluate18 import score
from period18 import NEW, OLD
from wave_check18 import assess


def check_reference(group, p, old):
    mode = "fill-200" if group == "nl" else "current"
    assert read(f"{group}_{mode}_{p}", HERE.parent / "seventeenth/evidence") == old, p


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
        for k, run in result["sandy"].items()
        if "sandy" in k
        for rec in run["nested"].values()
    )
    timing_checks(result)
    result["benicia_final_day"] = day_metrics(result["benicia"])
    return result


def day_metrics(comparison):
    """Distinguish daily means, bias and RMS error on the same 96 readings."""
    from math import isclose, sqrt
    from statistics import mean

    control, trial = [
        read(f"bay_{name}_flood") for name in ("current", comparison["method"])
    ]
    observed = control["trace"]["lower"]["observed"][-96:]
    assert len(observed) == 96 and all(v is not None for v in observed)
    result = {"observed_mean": mean(observed), "n": len(observed)}
    for key, run in [("control", control), ("trial", trial)]:
        assert observed == run["trace"]["lower"]["observed"][-96:]
        model = run["trace"]["lower"]["model"][-96:]
        errors = [m - y for m, y in zip(model, observed, strict=True)]
        stats = {
            "modeled": mean(model),
            "bias": mean(errors),
            "rmse": sqrt(mean(e * e for e in errors)),
        }
        assert all(
            isclose(x, run["last_day"]["lower"][k], abs_tol=1.0e-9)
            for k, x in stats.items()
        )
        result[key] = stats
    assert all(
        isclose(a, b, abs_tol=1e-9, rel_tol=0)
        for a, b in zip(
            comparison["last_day"],
            [
                result["observed_mean"],
                result["control"]["modeled"],
                result["trial"]["modeled"],
            ],
            strict=True,
        )
    )
    assert ("final day" in comparison["misses"]) == (
        abs(result["trial"]["bias"]) >= abs(result["control"]["bias"])
    )
    return result


def timing_checks(result):
    comparison = result["rotterdam"]
    assert comparison["comparisons"] == comparison["beats_original"] == 76
    assert result["rotterdam_development"]["overall"]["n"] == 370
    assert comparison["overall"]["n"] == 370 + comparison["groups"]["reserve"]["n"]
    assert comparison["returning"]["wins"] == 6
    assert comparison["residual"]["minutes"] == [-30, -30]
    from datetime import date, timedelta

    from period18 import PLAN

    screen = read("screen")
    assert list(screen) == list(PLAN)[: len(screen)]
    selected = []
    dates = [
        date.fromisoformat(read("nl_current_" + p)["start"][:10]) - timedelta(days=1)
        for p in OLD["nl"]
    ]
    import period15
    import period16
    import period17

    for name, plan in (
        ("seventeenth", period17.PLAN),
        ("sixteenth", period16.PLAN),
        ("fifteenth", period15.PLAN),
    ):
        for k, v in read("screen", HERE.parent / name / "evidence").items():
            if not v.get("overlap"):
                dates.append(date.fromisoformat(plan[k]))
    for p in screen:
        start = PLAN[p]
        overlaps = any(abs((d - date.fromisoformat(start)).days) < 10 for d in dates)
        assert overlaps == screen[p].get("overlap", False)
        if (
            screen[p].get("deep_mean", float("inf")) < 11000
            and min(screen[p].get("coverage", [0])) >= 0.9 * 1152
        ):
            selected.append(p)
            dates.append(date.fromisoformat(start))
    assert selected == NEW["nl"]
    assert selected[-1] == list(screen)[-1]
    full = [v for v in result["nl_trials"].values() if v["full"] and not v["misses"]]
    best = min(
        full, key=lambda v: (v["pooled"]["lower"]["rmse"][2], v["overall"]["mae"][1])
    )
    assert best["method"] == comparison["method"]
    for p in OLD["nl"] + NEW["nl"]:
        curve = read("nl_" + comparison["method"] + "_" + p)["transition"]
        assert len(curve["length"]) == len(curve["salinity"]) == 1440
        assert all(55 <= v <= 2640 for v in curve["length"])
        diag = read("nl_" + comparison["method"] + "_" + p)["restoration"]
        assert diag["steps"] == 1440 and diag["updates"] >= 0
        assert max(diag["water"], diag["salt"]) < 1.0e-10

        control = read("nl_current_" + p)
        rec = read("nl_" + comparison["method"] + "_" + p)
        assert rec["transition"] == control["transition"]
        assert rec["restoration"] == control["restoration"]
        if p in OLD["nl"]:
            disabled = read("nl_all-0_" + p)
            assert disabled["changes"] == 0
            for key in ("scores", "tides"):
                assert disabled[key] == control[key]
    for _, _, mode in read("experiments", HERE)["transects"]:
        h = read(f"transect_{mode}_flood")
        assert h["index"] == list(range(9, 30)) and len(h["final"]) == 96
        if mode == "current":
            assert h == read(
                f"transect_{mode}_flood", HERE.parent / "seventeenth/evidence"
            )
    for p in OLD["bay"]:
        disabled = read("bay_plain-fixed-320_" + p).copy()
        assert disabled.pop("evacuation")["active"] == 0
        assert dict(disabled, trial="current") == read("bay_current_" + p)
    for name, periods in read("experiments", HERE)["bay"]["runs"].items():
        for p in periods:
            r = read(f"bay_{name}_{p}")
            if name != "current":
                d = r["evacuation"]
                assert d["steps"] == 1728 and 0 <= d["active"] <= 1728
                assert 0 <= d["minimum"] <= d["maximum"] <= 320
                if "entrainment" in r:
                    assert r["entrainment"]["salt_residual"] < 1e-10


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
