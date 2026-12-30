"""Conservative daily pulse timing and the consequence of assuming no new rain."""

import math
import sys
from datetime import timedelta
from pathlib import Path

from inventory import keep
from meters import DAY, read, regular
from rain import AREA, gauge
from rain_source import fetch


def route(volumes, repeats):
    # Do not discard the end of a pulse. The caller takes the requested
    # subintervals after the conservation check.
    curve = list(volumes)
    for _ in range(repeats):
        release = [0.0] * (len(curve) + 6)
        for j, v in enumerate(curve):
            for k in range(7):
                release[j + k] += v / 7
        curve = release
    assert math.isclose(sum(curve), sum(volumes), abs_tol=1e-8, rel_tol=1e-12)
    return curve


def release(previous, obs, hindsight_days=None):
    n = previous.days
    h = hindsight_days if hindsight_days is not None else 7
    rainfall = [
        obs.get(previous.start + timedelta(days=i))
        for i in range(-12, n + (hindsight_days or 0))
    ]
    if any(v is None for v in rainfall):
        return None
    if hindsight_days is None:
        rainfall.extend([0.0] * 7)
    last = previous.total / (DAY * n)
    rules = {"last": last}
    for passes, label in enumerate(("raw", "box", "triangle")):
        curve = route([mm * 0.001 * AREA for mm in rainfall], passes)
        before = sum(curve[12 : 12 + n]) / (n * DAY)
        after = sum(curve[12 + n : 12 + n + h]) / (h * DAY)
        for response, name in [(0.5, "half"), (1.0, "full")]:
            rules[label + "_" + name] = max(0.0, last + response * (after - before))
    return rules


def stats(errors):
    if not errors:
        return {"intervals": 0}
    durations = sum(q.days for q, _ in errors)
    out = {}
    for k in errors[0][1]:
        mae = sum(t.days * abs(e[k]) for t, e in errors) / durations
        bias = sum(t.days * e[k] for t, e in errors) / durations
        out[k] = {
            "mae_m3_s": mae,
            "bias_m3_s": bias,
            "closer": sum(abs(e[k]) + 1e-12 < abs(e["last"]) for t, e in errors),
            "worse": sum(abs(e[k]) > abs(e["last"]) + 1e-12 for t, e in errors),
        }
    return {"intervals": len(errors), "days": durations, "rules": out}


def evaluate(segments, obs, oracle):
    pairs = [(p[i - 1], p[i]) for p in segments for i in range(4, len(p))]
    results = []
    for prior, target in pairs:
        assert prior.finish == target.start
        predictions = release(prior, obs, target.days if oracle else None)
        if not predictions:
            continue
        truth = target.total / (target.days * DAY)
        results.append((target, {k: v - truth for k, v in predictions.items()}))
    return {
        "excluded": len(pairs) - len(results),
        "all": stats(results),
        "winter": stats([r for r in results if r[0].finish.month in (11, 12, 1, 2, 3)]),
        "warm": stats(
            [r for r in results if r[0].finish.month not in (11, 12, 1, 2, 3)]
        ),
    }


def trial(history, cache):
    src = fetch(cache)
    segments, _receipt = read(history)
    out = {}
    for code in src["stations"]:
        obs, _ = gauge(cache / (code + ".csv"))
        out[code] = {
            subset: {
                name: evaluate(series, obs, hindsight)
                for name, hindsight in [("dry", False), ("hindsight", True)]
            }
            for subset, series in [("all", segments), ("regular", regular(segments))]
        }
    return out


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    result = trial(*map(Path, sys.argv[1:]))
    for k, s in result.items():
        for a, by in s.items():
            for b, test in by.items():
                for scope in ("all", "winter", "warm"):
                    row = test[scope]
                    if row["intervals"]:
                        print(
                            k,
                            a,
                            b,
                            scope,
                            row["intervals"],
                            row["days"],
                            [round(m["mae_m3_s"], 4) for m in row["rules"].values()],
                        )
    keep("routing.json", result)
