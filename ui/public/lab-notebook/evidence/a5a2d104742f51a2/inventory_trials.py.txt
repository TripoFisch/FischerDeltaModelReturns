"""Does a zero-net redistribution improve over fixed upstream travel?"""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import (
    AGES,
    GROUPS,
    ORIGIN,
    SITES,
    STEP,
    forecast,
    metrics,
    sources,
    verifying,
)
from inlet_mean import checks, summarize
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window
from tide_center import WIDTH
from timing_ledger import NAMES, model

BASE = (
    Path(__file__).resolve().parents[1]
    / "budget216_centering_20261230"
    / "results.json"
)


def decide(results, short):
    criteria = checks(results, NAMES)
    for k, tests in criteria.items():
        failures = []
        for name, z in (("all", results), ("nonstorm", short)):
            for a, v in z.items():
                for span in ("first", "full"):
                    r = v[span]
                    limit = 1.0 if a == "1" and name == "all" else 1.01
                    if any(
                        r[k][metric] >= limit * r["fixed"][metric]
                        for metric in ("rmse", "mae")
                    ):
                        failures.append([name, a, span])
        tests.update(failed_against_fixed=failures, hold_gate=tests["pass"])
        tests["pass"] = tests["pass"] and not failures
    return criteria


def study(path):
    base = json.loads(BASE.read_bytes())["rows"]
    net = receipt()
    route = net["network"]["routes"]["freeport"]
    site = SITES["freeport"]
    feeds = sources()
    rows = {str(a): {} for a in AGES}
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            q = frame(load_window(db, day, receipt=net), t, STEP)
            y = verifying(q[site], WIDTH)
            for age in AGES:
                last = ORIGIN - age * 4
                history = {s: q[s][: last + 1].copy() for s in (site, *route["dist_m"])}
                controls, info = forecast(
                    "freeport", route, t, age, history, feeds[site]
                )
                revised, proof = model(
                    "freeport",
                    route,
                    t,
                    age,
                    history,
                    feeds[site],
                    controls,
                    info["fallback"],
                )
                stats = metrics(
                    y, {"hold": controls["hold"], "fixed": controls["fixed"], **revised}
                )
                for key in ("hold", "fixed"):
                    for span in GROUPS:
                        r = base[str(age)][day]["metrics"][key][span]
                        if r["n"] != stats[key][span]["n"] or not np.isclose(
                            r["rmse"], stats[key][span]["rmse"], rtol=1.0e-8
                        ):
                            raise ValueError("Reference score")
                rows[str(age)][day] = {
                    "metrics": stats,
                    "ledger": proof,
                    "fallback": info["fallback"],
                }
    full = {k: summarize(v) for k, v in rows.items()}
    partial = {
        k: summarize({d: x for d, x in v.items() if d != "11-19"})
        for k, v in rows.items()
    }
    support = {
        a: {
            k: sum(
                "skip" not in v["ledger"] and "skip" not in v["ledger"]["cases"][k]
                for v in z.values()
            )
            for k in NAMES
        }
        for a, z in rows.items()
    }
    return {
        "all": full,
        "without_november_19": partial,
        "applied": support,
        "gates": decide(full, partial),
        "rows": rows,
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["applied"])
    for k, v in obj["gates"].items():
        print(k, v["pass"], v["hold_gate"], v["failed_against_fixed"])
    for age, g in obj["all"].items():
        for span in ("first", "full"):
            print(
                age,
                span,
                [
                    (
                        k,
                        round(float(x["rmse"]), 3),
                        round(float(x["mae"]), 3),
                        x["wins"],
                    )
                    for k, x in g[span].items()
                ],
            )
