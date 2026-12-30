"""Replay from caches only and test unit, support, pulse, and timing invariants."""

import itertools
import json
import math
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from balance import balance, burden
from inventory import HERE, digest, keep
from meters import AF, DAY, Window, read, regular
from rain import changes, gauge
from routing import release, route


def recheck(history, cache):
    checks = [
        ("inventory", [cache], "inventory"),
        ("workbook", [cache], "workbook"),
        ("meters", [history], "meters"),
        ("balance", [history], "results"),
        ("rain_source", [cache], "rain-sources"),
        ("units", [cache], "units"),
        ("rain", [history, cache], "rain"),
        ("routing", [history, cache], "routing"),
    ]
    out = {}
    for script, args, product in checks:
        result = HERE / (product + ".json")
        before = digest(result)
        subprocess.run(
            [sys.executable, str(HERE / (script + ".py")), *map(str, args)],
            stdout=subprocess.DEVNULL,
            check=True,
        )
        assert digest(result) == before
        out[product] = before
    return out


def controls(history, cache):
    data, a = read(history)
    assert a["computed_weekly_af"] == a["printed_weekly_af"]
    assert abs(a["computed_weekly_af"][-1] - a["monthly_total_aug94_dec95_af"]) < 0.5
    assert not a["failed_component_days"] and a["missing"] == 5
    assert sum(len(rows) for rows in regular(data)) == 61
    rows = [v for seg in data for v in seg]
    assert len(rows) == 66 and sum(v.days for v in rows) == 496
    assert (rows[0].start, rows[-1].finish) == (date(1994, 8, 9), date(1995, 12, 18))
    assert math.isclose(sum(v.total for v in rows) / AF, 14652.16 - 350.07 - 778.17)
    assert any(v.east == 0 for v in rows)
    assert sum(v.days == 14 for v in rows) == 5
    assert all(v.west > 0 for v in rows)
    # Equal-volume and exact opposite pump phasing test.
    assert balance([2, 4, 6, 8], [1, 2, 3, 4])["span_m3"] == 0
    assert balance([0, 0, 10, 10], [1, 1, 1, 1])["span_m3"] == 10
    t = date(1994, 9, 1)
    synthetic = [
        Window(t + timedelta(days=i), t + timedelta(days=i + 1), e, 10 - e)
        for i, e in enumerate((0, 0, 10, 10))
    ]
    opposite = burden(synthetic)
    assert opposite["span_m3"] == 0 and opposite["separate_m3"] == 20
    assert route([49], 1) == [7] * 7
    assert route([49], 2) == [1, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 1]
    # Perturb an entire target week. Neither past-only case may read it.
    start = rows[3].finish
    obs = {start + timedelta(days=k): 0.1 for k in range(-35, 20)}
    wetter = {k: (1000.0 if k >= start else v) for k, v in obs.items()}
    assert release(rows[3], obs) == release(rows[3], wetter)
    assert release(rows[3], obs, 7) != release(rows[3], wetter, 7)
    assert changes(rows[:4], rows[4], obs, 0, False) == changes(
        rows[:4], rows[4], wetter, 0, False
    )
    del obs[start - timedelta(days=1)]
    assert release(rows[3], obs) is None
    assert changes(rows[:4], rows[4], obs, 0, False) is None
    assert (
        gauge(cache / "USC00048560.csv")[1]["rejected"]["quality_or_measurement_P"]
        == 365
    )
    result = json.loads((HERE / "results.json").read_bytes())
    q = result["all"]["timing"]["all"]
    # Independent cumulative-volume version of duration-weighted persistence error.
    estimate = sum(
        abs(b.total - a.total * b.days / a.days)
        for a, b in itertools.pairwise(rows[3:])
    ) / (DAY * sum(v.days for v in rows[4:]))
    assert math.isclose(q["rules"]["last"]["mae_m3_s"], estimate)
    assert q["intervals"] == 62 and q["days"] == 461
    for subset in result.values():
        for x in subset["buffer"].values():
            assert x["maximum_absolute_budget_error_m3"] < 1e-6
    return [
        "matched_volumes",
        "calendar_support",
        "zeros_and_gaps",
        "flat_and_opposed_buffers",
        "pulse_drainage",
        "target_isolation",
        "missing_rain",
        "native_rain_units",
        "held_rate",
        "budget_closure",
    ]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Enable assertions. Supply the history and island caches")
    args = list(map(Path, sys.argv[1:]))
    out = {
        "products": recheck(*args),
        "passed": controls(*args),
        "scripts": {p.name: digest(p) for p in sorted(HERE.glob("*.py"))},
    }
    keep("verified.json", out)
    print("Passed", out["passed"])
