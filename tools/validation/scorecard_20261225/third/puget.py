"""Frozen short-lead Port Townsend residual, issued hourly with delayed observations."""

import json

import numpy as np
from fetch import DATA, DATES, SITES, iso
from stage import interpolate
from support import save, stamp, stats


def series(a, site, product):
    d = json.loads((DATA / (a + site + product + ".json")).read_bytes())
    rows = d["predictions" if product == "predictions" else "data"]
    return [
        (stamp(x["t"]), float(x["v"]))
        for x in rows
        if x["v"] and x.get("q", "v") == "v" and x.get("f", "0,0,0,0") == "0,0,0,0"
    ]


def last(points, cut):
    t, h = np.array(points).T
    if not np.all(np.diff(t) > 0):
        raise ValueError("clock order")
    j = np.searchsorted(t, cut, side="right") - 1
    age = cut - t[j]
    return t[j], np.where((j >= 0) & (age >= 0) & (age <= 720), h[j], np.nan)


def compare(measured, tide, delta, hold):
    ok = np.isfinite(measured + tide + delta + hold)
    if not ok.any():
        raise ValueError("no valid pairs")

    def score(v):
        return stats(measured[ok], v[ok])

    x, y = score(tide), score(tide + delta)
    return {
        "table": x,
        "corrected": y,
        "persistence": score(hold),
        "coverage": ok.mean(),
        "passes": bool(
            ok.mean() >= 0.9 and all(y[k] < x[k] for k in ("rmse", "centered"))
        ),
    }


def evaluate(a):
    start = stamp(iso(a)) + 86400
    targets = start + np.arange(14 * 24) * 3600
    obs = {s: series(a, s, "water_level") for s in SITES}
    predictions = {s: series(a, s, "predictions") for s in SITES}
    inlet = SITES[0]
    rows = []
    for s in SITES[1:]:
        measured = interpolate(obs[s], targets, max_gap=0)
        tide = interpolate(predictions[s], targets, max_gap=0)
        for lead in (1, 2, 3, 6, 12):
            for lag in (30, 60, 90):
                cutoff = targets - lead * 3600 - lag * 60
                t, y = last(obs[inlet], cutoff)
                delta = y - interpolate(predictions[inlet], t, max_gap=0)
                _, hold = last(obs[s], cutoff)
                rows.append(
                    dict(
                        station=s,
                        date=a,
                        lead=lead,
                        delay=lag,
                        **compare(measured, tide, delta, hold),
                    )
                )
    return rows


if __name__ == "__main__":
    rows = [r for a in DATES for r in evaluate(a)]
    tests = [r for r in rows if r["lead"] <= 3 and r["delay"] <= 60]
    for lead in (1, 2, 3, 6, 12):
        r = [x for x in rows if x["lead"] == lead and x["delay"] == 60]
        print(
            lead,
            sum(x["passes"] for x in r),
            np.median(
                [
                    [
                        x[k]["centered"] * 100
                        for k in ("table", "corrected", "persistence")
                    ]
                    for x in r
                ],
                axis=0,
            ),
        )
    print(
        len(tests), sum(x["passes"] for x in tests), min(x["coverage"] for x in tests)
    )
    save(
        "puget",
        {
            "total": len(tests),
            "passed": sum(x["passes"] for x in tests),
            "scores": rows,
        },
    )
