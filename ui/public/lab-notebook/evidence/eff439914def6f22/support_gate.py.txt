"""Fixed routes must rely on their own inputs, independently of statistical fits."""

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
    apply,
    fallback,
    forecast,
    metrics,
    sources,
    travel,
    verifying,
)
from arrival_cases import Missing, prepare
from duration import classify
from finite_boundary import NOMINAL, delays
from inlet_mean import checks, summarize
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window
from split_paths import FIXED

REF = Path(__file__).resolve().parents[1] / "budget216_inlets_20261230" / "results.json"
TRIAL = {"direct": FIXED, "single": NOMINAL}


def direct(name, route, t, age, history, feed, weights):
    if any(len(x) != ORIGIN - 4 * age + 1 for x in history.values()):
        raise ValueError("Unexpected cutoff")
    a = fallback(feed, t, history[route["target"]])
    prefix = prepare(name, route, {s: x[::4] for s, x in history.items()}, age)
    w = np.asarray(weights)
    if len(w) != 3 or np.min(w) < 0 or not np.isclose(np.sum(w), 1.0):
        raise ValueError("Nonconservative route")
    water = travel(prefix, history, w, delays(prefix), classify(prefix, "transit"))
    values, budget = apply(a, *water)
    if budget["closure"] >= 1.0e-9:
        raise ArithmeticError("Unsupported delivery balance")
    return values, budget


def evaluate(name, route, t, age, history, feed):
    original, proof = forecast(name, route, t, age, history, feed)
    active = "fixed" not in proof["fallback"]
    predictions = {"hold": original["hold"], "fixed": original["fixed"]}
    track = {"original": proof["fallback"].get("fixed", "supported"), "study": {}}
    for k, w in TRIAL.items():
        try:
            revised, budget = direct(name, route, t, age, history, feed, w)
        except Missing as exc:
            track["study"][k] = {"reason": str(exc), "supported": False}
            predictions[k] = predictions["hold"].copy()
            if k == "direct" and active:
                raise ArithmeticError("Lost original support") from exc
            continue
        if (
            active
            and k == "direct"
            and not np.allclose(
                revised, predictions["fixed"], rtol=1e-11, atol=1e-10, equal_nan=True
            )
        ):
            raise ArithmeticError("Drift in fixed path")
        predictions[k] = revised
        track["study"][k] = {
            "supported": True,
            "budget": budget,
            "negative": bool(budget["min_rate"] < 0),
        }
    return predictions, track, proof["width"]


def study(path):
    net = receipt()
    base = json.loads(REF.read_bytes())["cases"]
    feeds = sources()
    rows = {name: {str(age): {} for age in AGES} for name in SITES}
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            q = frame(load_window(db, day, receipt=net), t, STEP)
            for name, site in SITES.items():
                route = net["network"]["routes"][name]
                for age in AGES:
                    history = {
                        k: q[k][: ORIGIN - 4 * age + 1].copy()
                        for k in (site, *route["dist_m"])
                    }
                    prediction, record, width = evaluate(
                        name, route, t, age, history, feeds[site]
                    )
                    y = verifying(q[site], width)
                    stats = metrics(y, prediction)
                    for k in ("hold", "fixed"):
                        for span in GROUPS:
                            earlier = base[name][str(age)][day]["metrics"][k][span]
                            if stats[k][span]["n"] != earlier["n"] or not np.isclose(
                                stats[k][span]["rmse"], earlier["rmse"], rtol=1.0e-8
                            ):
                                raise ValueError("Original changed")
                    rows[name][str(age)][day] = {"metrics": stats, "branch": record}
    totals = {
        name: {a: summarize(r) for a, r in table.items()}
        for name, table in rows.items()
    }
    checks_by_site = {k: checks(v, TRIAL) for k, v in totals.items()}
    cases = [
        (s, a, d, obj["branch"])
        for s, r in rows.items()
        for a, g in r.items()
        for d, obj in g.items()
    ]
    recovered = [
        [s, a, d]
        for s, a, d, b in cases
        if b["original"] != "supported" and b["study"]["direct"]["supported"]
    ]
    decision = {}
    for k in TRIAL:
        blocked = [[s, a, d] for s, a, d, b in cases if not b["study"][k]["supported"]]
        negative = [[s, a, d] for s, a, d, b in cases if b["study"][k].get("negative")]
        decision[k] = {
            "unsupported": blocked,
            "negative": negative,
            "pass": not blocked
            and not negative
            and all(r[k]["pass"] for r in checks_by_site.values()),
        }
    return {
        "rows": rows,
        "scores": totals,
        "gates": checks_by_site,
        "support": decision,
        "recovered": recovered,
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["support"])
    print(obj["recovered"])
    for name, a, d in obj["recovered"]:
        case = obj["rows"][name][a][d]
        print(name, a, d, case["branch"]["original"])
        for h in ("first", "full"):
            print(
                h,
                [
                    (k, round(float(v[h]["rmse"]), 3), round(float(v[h]["mae"]), 3))
                    for k, v in case["metrics"].items()
                ],
            )
    for s, v in obj["gates"].items():
        print(s, {k: w["pass"] for k, w in v.items()})
