"""New retrospective issue times inside the same authorized panels only."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, fallback, sources, verifying
from arrival_cases import Missing, score
from challenge import bound, instability
from frontier import STEP
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window
from support_gate import TRIAL, direct

REF = (
    Path(__file__).resolve().parents[1]
    / "budget216_feasibility_20261230"
    / "results.json"
)
AGES = (1, 0, 6, 24)
SPANS = {"first": 96, "week1": 672}
METHODS = ("hold", *TRIAL)


def horizon(y, n):
    if len(y) < n:
        return None
    return y[:n]


def trial(name, route, t, q, age, feed):
    h = {
        k: q[k][: ORIGIN - 4 * age + 1].copy()
        for k in (route["target"], *route["dist_m"])
    }
    if any(len(x) != ORIGIN - 4 * age + 1 for x in h.values()):
        raise ValueError("Invalid cutoff")
    anchor = fallback(feed, t, h[route["target"]])
    predictions = {"hold": np.full(672, anchor.held)}
    closure = {}
    reverted = {}
    for key, w in TRIAL.items():
        try:
            f, budget = direct(name, route, t, age, h, feed, w)
        except Missing as exc:
            predictions[key] = predictions["hold"].copy()
            reverted[key] = str(exc)
            continue
        predictions[key] = f[:672]
        closure[key] = budget["closure"]
    # Verify after freezing every projection. Only the remaining archive is visible.
    observed = verifying(q[route["target"]], anchor.width)
    metrics = {}
    for label, n in SPANS.items():
        y = horizon(observed, n)
        if y is None:
            continue
        ok = np.isfinite(y)
        values = {}
        for k, x in predictions.items():
            if not np.isfinite(x[:n][ok]).all():
                raise ValueError("Support changed")
            z = score(y, x[:n])
            z["sensitivity"] = instability(y, predictions["hold"][:n], x[:n])
            values[k] = z
        metrics[label] = values
    return {
        "metrics": metrics,
        "closure": closure,
        "fallback": reverted,
        "age_steps": ORIGIN - anchor.time,
    }


def aggregate(rows):
    valid = {d: r for d, r in rows.items() if r["hold"]["n"]}
    n = sum(v["hold"]["n"] for v in valid.values())
    summary = {"windows": len(rows), "starts": len(valid), "targets": n}
    if not n:
        return summary
    for name in METHODS:
        rates = {d: v[name] for d, v in valid.items()}
        loss = {d: r["rmse"] - valid[d]["hold"]["rmse"] for d, r in rates.items()}
        peak = max(loss, key=loss.get)
        summary[name] = {
            "rmse": np.sqrt(sum(v["n"] * v["rmse"] ** 2 for v in rates.values()) / n),
            "mae": sum(v["n"] * v["mae"] for v in rates.values()) / n,
            "bias": sum(v["n"] * v["bias"] for v in rates.values()) / n,
            "wins": sum(v < 0 for v in loss.values()),
            "losses": sum(v > 0 for v in loss.values()),
            "worst_delta": loss[peak],
            "worst": peak,
            "stress": bound(np.sum([v["sensitivity"] for v in rates.values()], axis=0)),
        }
    return summary


def report(rows):
    ans = {}
    for h in SPANS:
        group = {
            d: {str(i): z["metrics"][h] for i, z in v.items() if h in z["metrics"]}
            for d, v in rows.items()
        }
        all_days = {f"{d}/{i}": x for d, v in group.items() for i, x in v.items()}
        early = {
            f"{d}/{i}": x
            for d, v in group.items()
            if d != "11-19"
            for i, x in v.items()
        }
        ans[h] = {
            "all": aggregate(all_days),
            "without_last": aggregate(early),
            "panel": {d: aggregate(v) for d, v in group.items()},
        }
    ans["reverted"] = {
        k: sum(k in z["fallback"] for v in rows.values() for z in v.values())
        for k in TRIAL
    }
    ans["closure"] = max(
        v
        for days in rows.values()
        for m in days.values()
        for v in m["closure"].values()
    )
    return ans


def decide(results):
    ans = {}
    for name, items in results.items():
        tests = {}
        for k in TRIAL:
            checks = {}
            for age, r in items.items():
                for span in SPANS:
                    w = r[span]
                    y = w["all"]
                    short = w["without_last"]
                    breadth = sum(
                        v[k]["rmse"] < v["hold"]["rmse"]
                        for v in w["panel"].values()
                        if v["starts"]
                    )
                    available = y["starts"] >= (70 if span == "first" else 35)
                    improve = all(y[k][m] < y["hold"][m] for m in ("rmse", "mae"))
                    stable = all(
                        short[k][m] <= 1.01 * short["hold"][m] for m in ("rmse", "mae")
                    )
                    guarded = age != "1" or (
                        y[k]["rmse"] <= 0.99 * y["hold"]["rmse"]
                        and breadth >= 5
                        and y[k]["stress"]["independent"]["wins_at_5"]
                    )
                    checks[age + "_" + span] = {
                        "available": available,
                        "gain": improve,
                        "stable": stable,
                        "guarded": guarded,
                        "breadth": breadth,
                        "pass": available and improve and stable and guarded,
                    }
            tests[k] = {
                "checks": checks,
                "pass": all(u["pass"] for u in checks.values()),
            }
        ans[name] = tests
    return ans


def study(path):
    frozen = json.loads(REF.read_bytes())["rows"]
    feeds = sources()
    net = receipt()
    rows = {k: {str(h): {} for h in AGES} for k in SITES}
    with closing(connect(Path(path))) as db:
        panels = {
            d: frame(load_window(db, d, receipt=net), t, STEP)
            for d, t in issues().items()
        }
    for i in range(14):
        for day, t in issues().items():
            q = {u: a[96 * i :] for u, a in panels[day].items()}
            for name, s in SITES.items():
                route = net["network"]["routes"][name]
                for h in AGES:
                    r = trial(name, route, t + 86400 * i, q, h, feeds[s])
                    if i:
                        rows[name][str(h)].setdefault(day, {})[str(i)] = r
                    else:
                        earlier = frozen[name][str(h)][day]["metrics"]
                        for k in METHODS:
                            for label in SPANS:
                                old = earlier[k][label]
                                new = r["metrics"][label][k]
                                if old["n"] != new["n"] or not np.isclose(
                                    old["rmse"], new["rmse"], rtol=1e-8
                                ):
                                    raise ValueError("Changed original issue")
    summary = {k: {a: report(w) for a, w in g.items()} for k, g in rows.items()}
    return {"scores": summary, "gates": decide(summary), "days": rows}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    for name, values in obj["scores"].items():
        print(name, {k: r["pass"] for k, r in obj["gates"][name].items()})
        for a, z in values.items():
            for label in SPANS:
                r = z[label]["all"]
                print(
                    a,
                    label,
                    r["starts"],
                    r["targets"],
                    [
                        (
                            k,
                            round(float(r[k]["rmse"]), 3),
                            round(float(r[k]["mae"]), 3),
                            int(r[k]["wins"]),
                        )
                        for k in METHODS
                    ],
                    z["reverted"],
                    obj["gates"][name]["direct"]["checks"][a + "_" + label],
                )
