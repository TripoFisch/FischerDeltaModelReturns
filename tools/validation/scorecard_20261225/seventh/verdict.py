"""Reconstruct decisions and chart values offline without the native solver."""

import json
import math
import sys
from datetime import datetime

from gates import OUT, SIX, read, salt

KB, SA = "01407081", "01406710"
NY = ("sealed", "narrows", "river", "banks", "hook")
BAY = (
    "memory",
    "drag",
    "drag_memory",
    "drag_counter",
    "smooth",
    "smooth_counter",
    "straight",
    "straight_counter",
    "geometry_counter",
)
NL = ("mesh", "integral", "mix", "shear", "turbulent") + tuple(
    f"{v}_{m}"
    for v in ("memory", "counter", "fixed", "wake", "rms", "tide", "buoy", "wave")
    for m in (
        ("mix", "turbulent", "shear")
        if v in ("memory", "counter")
        else ("local", "mix", "turbulent")
    )
)
SCREEN = (
    "dock_local",
    "dock_taper",
    "dock_mix",
    "dock_turbulent",
    "long_taper",
    "long_local",
    "hybrid",
    "hybrid_taper",
    "terrain",
    "floor",
    "reach",
    "reach_taper",
)
BAY_SCREEN = ("counter", "moving", "geometry")
SELECTED = "straight_counter"
DUTCH = "wave_local"


def verify(record, score):
    pairs = [
        (a, b)
        for a, b in zip(record["observed"], record["model"], strict=True)
        if a is not None and b is not None
    ]
    assert len(pairs) == score["n"]
    err = math.sqrt(sum((a - b) ** 2 for a, b in pairs) / len(pairs))
    assert math.isclose(err, score["rmse"], rel_tol=1e-8)


def coastal():
    events = {}
    for mode in NY:
        for key in (
            ["sandy", "sandy_5", "dec", "jan"]
            if mode in ("river", "banks")
            else ["sandy", "dec", "jan"]
            if mode == "hook"
            else ["sandy"]
        ):
            short = key.split("_")[0]
            grid = 5 if key.endswith("_5") else 8
            case = read(f"inlet_{mode}_{short}_{grid}")
            checks = case["checks"]
            assert (
                checks["closure"] < 1.0e-9
                and checks["lost"] == 0
                and checks["peakCourant"] < 1
            )
            assert abs(sum(checks["exchange"]) - checks["storage"]) < 1
            assert (case["ports"][1] == 0) == (mode == "sealed")
            old = read("wave_" + key, SIX)
            result = events[mode + "_" + key] = {}
            for site, score in case["sites"].items():
                w = score["wind"]
                ctrl = old[site]["cases"]["grid"]["wind"]
                assert (
                    w["n"] == score["plain"]["n"] == ctrl["n"]
                    and abs(w["observed"] - ctrl["observed"]) < 1.0e-8
                )
                if short == "sandy":
                    trace = score["trace"]
                    assert (
                        trace["observed"] == read("trace_wave", SIX)[site]["observed"]
                    )
                    met = read("weather")
                    assert all(met[k] == trace[k] for k in ("first", "interval"))
                    masked = [
                        None if j in met["excluded"][site] else v
                        for j, v in enumerate(trace["observed"])
                    ]
                    verify(dict(trace, observed=masked), w)
                if site == KB and short == "sandy":
                    assert score["observed"] is None and w["peak"] is None
                    peak = score["peak_only"]
                    delta = max(trace["model"]) - 13.8 * 0.3048
                    assert abs(delta - peak["difference_m"]) < 1.0e-9
                    lag = (
                        datetime.fromisoformat(peak["time"])
                        - datetime.fromisoformat("2012-10-30T00:54:00Z")
                    ).total_seconds() / 60.0
                    assert lag == peak["lag_minutes"]
                    ok = False
                else:
                    delta = w["delta_m"]
                    rise, lag, fall = w["lag_min"]
                    ok = (
                        abs(delta) <= 0.1
                        and abs(lag) <= 15
                        and max(abs(rise), abs(fall)) <= 30
                        and w["rmse"] < score["plain"]["rmse"]
                    )
                assert ok == score["passes"]
                result[site] = {
                    "n": w["n"],
                    "delta_m": delta,
                    "lag_min": lag,
                    "rmse": w["rmse"],
                    "passed": ok,
                }
    qualified = [
        m
        for m in ("river", "banks", "hook")
        if all(
            site["passed"]
            for k, x in events.items()
            if k.startswith(m + "_")
            for site in x.values()
        )
    ]
    assert not qualified
    return events


def run():
    for region, periods, methods in [
        ("bay", ("feb26",), ("base", "energy", SELECTED)),
        ("nl", ("oct23nl", "sep25"), ("local", DUTCH)),
    ]:
        for p in periods:
            obs = {}
            for m in methods:
                key = f"{region}_{m}_{p}"
                data = read("trace_" + key)
                for field, row in read(key)[
                    "all" if region == "bay" else "scores"
                ].items():
                    if field == "gradient":
                        continue
                    assert (
                        obs.setdefault(field, data[field]["observed"])
                        == data[field]["observed"]
                    )
                    verify(data[field], row)
    bay = {k: salt("bay", k) for k in BAY}
    assert not bay[SELECTED]["misses"]
    checked = salt("bay", SELECTED, True)
    nl = {k: salt("nl", k) for k in NL}
    gap = read("nl_base_oct24nl")
    assert gap["unavailable"] == "boundary gap" and gap["missing"][-2:] == [1441, 1441]
    for method in ("local", DUTCH):
        assert read("nl_" + method + "_oct24nl") == {
            **gap,
            "method": method,
            "scored": False,
        }
    if DUTCH:
        assert not nl[DUTCH]["misses"]
        other = salt("nl", DUTCH, True)
    else:
        assert all(row["misses"] for row in nl.values())
        other = None
    screened = {k: salt("nl", k, partial=True) for k in SCREEN}
    for score in screened.values():
        assert set(score["rows"]) == {"aug25", "extra", "sep24"}
    for k in BAY_SCREEN:
        r = screened[k] = salt("bay", k, partial=True)
        assert set(r["rows"]) == {"flood", "last5"}
    for p in ("aug25", "extra"):
        baseline = read("nl_local_" + p)
        for method in (*NL, *SCREEN):
            data = read(f"nl_{method}_{p}")
            for key, series in data["trace"].items():
                assert series["observed"] == baseline["trace"][key]["observed"]
                verify(series, data["scores"][key])
    for method in (*BAY, *BAY_SCREEN, "energy"):
        data = read(f"bay_{method}_flood")
        for key in ("upper", "lower"):
            record = data["trace"][key]
            assert record["observed"] == read("trace_bay_energy", SIX)[key]["observed"]
            verify(record, data["last5"][key])
    return {
        "preferred": {
            "benicia": SELECTED if checked["qualified"] else "energy",
            "rotterdam": DUTCH if other and other["qualified"] else "local",
            "sandy": "unchanged",
        },
        "rmse_order": ["original", "previous", "candidate"],
        "unavailable": {"oct24nl": gap},
        "benicia": checked,
        "rotterdam": other,
        "sandy": coastal(),
        "bay_trials": bay,
        "nl_trials": nl,
        "screens": screened,
    }


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Verification requires assertions")
    result = run()
    if "--save" in sys.argv:
        (OUT / "decisions.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )
    else:
        assert result == read("decisions")
    print(result["preferred"])
