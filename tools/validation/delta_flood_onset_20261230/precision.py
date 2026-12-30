"""Do the transmitted digits resolve the indicated flow?"""

import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import numpy as np
from development import FT, compute, observed, save
from discharge import rows


def halfstep(text):
    return 0.5 * float(Decimal(10) ** Decimal(text).as_tuple().exponent)


def intervals(section):
    q, a, v = [section["channel_" + k] for k in ["flow", "area", "velocity"]]
    dq, da, dv = map(halfstep, (q, a, v))
    q, a, v = map(float, (q, a, v))
    assert q > 0 and a > 0 and v >= 0
    # These are hypothetical rounding envelopes, not instrument ratings.
    return {
        "center": abs(q - a * v) <= 0.02 * q,
        "velocity": abs(q / a - v) <= dv + 1e-10,
        "fixed": abs(q / a - v) <= 0.005 + 1e-10,
        "all": (a - da) * max(v - dv, 0.0) <= q + dq and (a + da) * (v + dv) >= q - dq,
        "allowance": abs(q - a * v) <= 0.02 * q + a * dv,
        "ratio": q / a * FT,
        "reported": v * FT,
        "radius": dv * FT,
    }


def analyze(cache, out):
    by = observed(cache)
    metrics = {}
    visits = defaultdict(list)
    for s in rows(cache, "sections"):
        n = s["measurement_number"]
        v = intervals(s)
        metrics[s["id"]] = dict(
            number=n,
            channel=s["channel_name"],
            components=by[n]["components"],
            rating=by[n]["rating"],
            **v,
        )
        visits[s["field_visit_id"]].append(n)
    repeats = []
    for ns in visits.values():
        x = sorted(set(ns), key=lambda k: by[k]["time"])
        if len(x) == 1:
            continue
        assert len(x) == 2
        a, b = [by[i] for i in x]
        repeats.append(
            {
                "numbers": x,
                "elapsed_seconds": (
                    datetime.fromisoformat(b["time"])
                    - datetime.fromisoformat(a["time"])
                ).total_seconds(),
                "changes_pct": [
                    100 * (b[k] / a[k] - 1) for k in ("flow", "width", "area")
                ],
            }
        )
    keys = ("center", "velocity", "fixed", "all", "allowance")
    summaries = {}
    for label in ("all", "multiple", "single", "Good", "Fair", "Poor", "zero"):
        subset = [
            x
            for x in metrics.values()
            if label == "all"
            or label == x["rating"]
            or (label == "multiple" and x["components"] > 1)
            or (label == "single" and x["components"] == 1)
            or (label == "zero" and x["reported"] == 0)
        ]
        summaries[label] = dict(
            n=len(subset), **{k: sum(x[k] for x in subset) for k in keys}
        )
    single = {v["number"]: v for v in metrics.values() if v["components"] == 1}
    for i in single:
        by[i]["status"] = "test"
    preds, _ = compute(by)
    scores = {}
    for method in next(iter(preds.values()))["predictions"]:
        distances = []
        for n, p in single.items():
            y = preds[n]["predictions"][method][2]
            d = abs(y - p["reported"])
            distances.append([d, max(0.0, d - p["radius"]), abs(y - p["ratio"])])
        scores[method] = np.mean(distances, axis=0).tolist()
    save(
        out,
        "precision.json",
        {
            "tests": summaries,
            "repeats": repeats,
            "velocities": scores,
            "sections": metrics,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
