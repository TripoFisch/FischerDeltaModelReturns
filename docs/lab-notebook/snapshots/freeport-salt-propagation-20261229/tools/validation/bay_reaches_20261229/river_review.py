"""Coupled effects at one lead origin. Never borrow QUAL lines from a different date."""

import os, json, sys
import numpy as np
import region_review as rr
from execution import execute
from new_stations import supplement
from river_propagation import OPTIONS
from sherman import SCR, HERE, save


def check():
    c = "nov19"
    os.environ["CASES"] = c
    rr.CASES = [c]
    arms = list(OPTIONS)
    h, truth, held, names, models = rr.assembly(c, arms)
    np.testing.assert_array_equal(models["prior"], models["asgiven"])
    receipts = {}
    arrivals = []
    for a in arms:
        sig = json.loads((HERE / (c + "-" + a + "-precheck.json")).read_text())
        assert sig["arm"] == a
        receipts[a] = sig
        span = sig["identical"] / 12
        v = models[a]
        d = v - models["prior"]
        np.testing.assert_array_equal(d[h <= span], 0.0)
        for j, name in enumerate(names):
            row = dict(
                site=name,
                method=a,
                max_change=abs(d[:, j]).max(),
                mean_change=d[:, j].mean(),
            )
            for threshold in (0.1, 1.0, 10.0, 50.0):
                idx = np.flatnonzero(abs(d[:, j]) >= threshold)
                row["first_h_" + str(threshold)] = (
                    float(h[idx[0]]) if len(idx) else None
                )
            arrivals.append(row)
    rr.csv_rows("propagation-times", arrivals)
    flow = rr.discharge(arms, True)
    ec = [r for r in rr.observed(arms) if r["n"] >= 24]
    rr.csv_rows("propagation-ec", ec)
    rr.csv_rows("propagation-q", flow)
    result = {}
    for a in arms:
        d = result[a] = dict(checked=receipts[a])
        for col, rows in (("salt", ec), ("flow", flow)):
            group = d[col] = {}
            for b in ("all", *rr.BANDS):
                subset = [r for r in rows if b == "all" or r["band"] == b]
                group[b] = rr.compare(subset, a, hold=col == "salt") if subset else None
        print(
            a,
            *[
                round(d[k][b]["after"], 2)
                for k in ("salt", "flow")
                for b in ("whole", "week2")
            ],
            *(d[k]["all"]["above5"] for k in ("salt", "flow")),
            sum(s["max_change"] > 10 and s["method"] == a for s in arrivals),
        )
    save("propagation-review.json", result)
    execute("propagation", arms)
    supplement("propagation", arms)


if __name__ == "__main__":
    check()
