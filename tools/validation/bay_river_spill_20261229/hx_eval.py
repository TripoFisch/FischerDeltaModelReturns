"""Forecast comparisons and a development-only frozen ranking."""

from __future__ import annotations

import sys

import numpy as np
import ph_sources as ph
from ph_issues import HOURS
from ph_metrics import details, leave_one, stress
from ph_sources import SITES

from hx_issue import collect
from hx_model import ACTIVE, ALL, SPREAD, estimates
from hx_scores import events, uncertainty
from hx_sources import gauges, read, save


def skill(bench, method, product):
    a = bench[method]
    out = {}
    for k in ["direct", "prior"]:
        b = bench[k]
        out[k] = {}
        for j, s in enumerate(SITES[1:3]):
            current = a["event"][j]
            reference = b["event"][j]
            row = {
                "level": all(
                    a["point"]["level"][s][i] < b["point"]["level"][s][i]
                    for i in (0, 1)
                ),
                "misses": current["miss_hours"] <= reference["miss_hours"]
                and current["missed"] <= reference["missed"],
                "false": current["false_hours"] <= reference["false_hours"]
                and current["false"] <= reference["false"],
            }
            if current["eligible"]:
                row["timing"] = (
                    current["crest_mae"] <= reference["crest_mae"]
                    and current["penalty_mae"] <= reference["penalty_mae"]
                )
            else:
                row["timing"] = None
            if product == "hefs":
                row["final"] = (
                    a["point"]["leads"][-1][s][0] <= b["point"]["leads"][-1][s][0]
                )
            out[k][s] = row
    return out


def bands(bench, method):
    if method not in SPREAD:
        return None
    p = bench[method]["spread"]
    ref = bench["direct"]["spread"]

    def check(a, b):
        return [a[0] < b[0], a[1] < b[1], abs(a[2] - 0.8) <= abs(b[2] - 0.8)]

    return {
        k: [check(a, b) for a, b in zip(s["gauges"], t["gauges"], strict=True)]
        for k, s, t in (
            ("all", p["all"], ref["all"]),
            ("day14", p["leads"][-1], ref["leads"][-1]),
        )
    }


def issue(g, product, data):
    cases, tags = collect(g, product, data)
    assert len(cases) >= 2
    y = np.array([v[-1][:, 1:3] for v in cases])
    names = [d for d, *_ in cases]
    pred = {k: [] for k in ALL}
    ledger = {}
    distro = {k: [] for k in SPREAD}
    for day, q, hist, _ in cases:
        forecast, traces, budget = estimates(q, hist)
        ledger[day] = budget
        for k in ALL:
            pred[k].append(forecast[k])
        for k in SPREAD:
            distro[k].append(traces[k])
    pred = {k: np.array(v) for k, v in pred.items()}
    scores = {}
    for k, yhat in pred.items():
        row = {"point": details(y, yhat), "event": events(y, yhat)}
        if k in SPREAD and product == "hefs":
            row["spread"] = uncertainty(y, distro[k])
        if product == "hefs":
            n = HOURS["det"]
            row["first9"] = details(y[:, :n], yhat[:, :n])
        for ref in ("direct", "prior"):
            row[ref] = {
                "stress": stress(y, yhat, pred[ref]),
                "omissions": leave_one(y, yhat, pred[ref]),
            }
        scores[k] = row
    if g != "reverse":
        old = ph.read("issues-" + g + "-" + product + "-chain")
        for k, prior in (
            ("prior", "registered/cascade"),
            ("hold", "hold"),
            ("direct", "direct"),
        ):
            for label in ("all", "COL", "WLK"):
                v = old[prior]["level"][label]
                assert (
                    np.max(abs(np.asarray(v) - scores[k]["point"]["level"][label]))
                    < 1e-8
                )
    gate = {
        k: {
            "point": skill(scores, k, product),
            "spread": bands(scores, k) if product == "hefs" else None,
        }
        for k in ACTIVE
    }
    save("scores-" + g + "-" + product, scores)
    save("ledger-" + g + "-" + product, ledger)
    return {"timing": tags, "ordered_issues": names, "gates": gate}


def evaluate(g):
    data, audit = gauges(g)
    for prod in HOURS:
        audit[prod] = issue(g, prod, data)
        print(g, prod, len(audit[prod]["ordered_issues"]), flush=True)
    save("audit-" + g, audit)


def rank():
    by_group = {}
    for g in ("early", "late"):
        scores = read("scores-" + g + "-hefs")
        err = {k: v["point"]["level"]["all"][0] for k, v in scores.items()}
        by_group[g] = {k: err[k] / err["direct"] for k in ACTIVE}
    worst = {k: max(d[k] for d in by_group.values()) for k in ACTIVE}
    chosen = min(worst, key=lambda k: (worst[k], k))
    save("selection", {"ratio": by_group, "worst": worst, "label": chosen})
    print("Frozen by worst pooled ratio", chosen, worst[chosen])


if __name__ == "__main__":
    from hx_lock import check, selected

    if sys.argv[1] == "develop":
        check()
        for group in ("early", "late"):
            evaluate(group)
        rank()
    else:
        assert sys.argv[1] == "reverse"
        selected()
        evaluate("reverse")
