"""Dynamic travel controls on fixed issue and target clocks."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, STEP, fallback, metrics, sources, verifying
from challenge import bound
from distance_clock import CLOCKS, forecast_modes
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window
from support_gate import FIXED, direct

BASE = Path(__file__).resolve().parents[1]
TEST = CLOCKS[1:]


def review(groups, spot):
    answer = {}
    for name in TEST:
        fail = []
        first = True
        for station, series in groups.items():
            for label, cases in series.items():
                for span, q in cases.items():
                    if (
                        station == "freeport"
                        and span == "first"
                        and label in ("original", "shifted")
                        and q[name]["rmse"] >= q["fixed"]["rmse"]
                    ):
                        first = False
                    if any(
                        q[name][m] > 1.01 * q["fixed"][m] + 0.01
                        for m in ("rmse", "mae")
                    ):
                        fail.append([station, label, span])
        pair = [x[name]["rmse"] - x["fixed"]["rmse"] for x in spot.values()]
        peak = min(pair) < 0 and max(pair) <= 0
        answer[name] = {
            "regressions": fail,
            "first_gain": first,
            "pair": peak,
            "travel_gate": first and peak and not fail,
        }
    return answer


def summary(rows, span):
    out = {}
    for method in next(iter(rows.values()))["metrics"]:
        series = [x["metrics"][method][span] for x in rows.values()]
        paired = [x["metrics"]["hold"][span] for x in rows.values()]
        n = sum(i["n"] for i in series)
        out[method] = {
            "n": n,
            "rmse": np.sqrt(sum(v["n"] * v["rmse"] ** 2 for v in series) / n),
            "mae": sum(v["n"] * v["mae"] for v in series) / n,
            "wins": sum(
                v["rmse"] < h["rmse"] for v, h in zip(series, paired, strict=True)
            ),
            "band": bound(np.sum([v["sensitivity"] for v in series], axis=0)),
        }
    return out


def study(path):
    primary = json.loads(
        (BASE / "budget216_feasibility_20261230/results.json").read_bytes()
    )["rows"]
    rolling = json.loads((BASE / "budget216_days_20261230/results.json").read_bytes())[
        "days"
    ]
    net = receipt()
    feeds = sources()
    rows = {k: {} for k in SITES}
    traces = {k: {} for k in SITES}
    spotlight = {}
    with closing(connect(Path(path))) as db:
        for d, t in issues().items():
            x = frame(load_window(db, d, receipt=net), t, STEP)
            for i in range(14):
                off = 96 * i
                time = t + 86400 * i
                for name, site in SITES.items():
                    r = net["network"]["routes"][name]
                    h = {
                        s: x[s][off : off + ORIGIN - 3].copy()
                        for s in (site, *r["dist_m"])
                    }
                    ctl, _ = direct(name, r, time, 1, h, feeds[site], FIXED)
                    anchor = fallback(feeds[site], time, h[site])
                    test, log = forecast_modes(name, r, h, anchor, ctl)
                    y = verifying(x[site][off:], anchor.width)
                    history = "shifted" if i else "original"
                    if i:
                        ref = rolling[name]["1"][d][str(i)]["metrics"]
                    else:
                        ref = {
                            key: {
                                m: v[key]
                                for m, v in primary[name]["1"][d]["metrics"].items()
                            }
                            for key in ("first", "full")
                        }
                    prediction = {
                        "hold": np.full(len(ctl), anchor.held),
                        "fixed": ctl,
                        **test,
                    }
                    result = metrics(y, {k: v[: len(y)] for k, v in prediction.items()})
                    key = f"{d}/{i}"
                    supported = []
                    for span, control in ref.items():
                        for method, k in (("hold", "hold"), ("fixed", "direct")):
                            a = result[method][span]
                            b = control[k]
                            if a["n"] != b["n"] or (
                                a["n"]
                                and not np.isclose(a["rmse"], b["rmse"], rtol=1.0e-8)
                            ):
                                raise ValueError("Broken comparison")
                        if control["hold"]["n"]:
                            supported.append(span)
                            by = rows[name].setdefault(history, {}).setdefault(span, {})
                            by[key] = {"metrics": result}
                    traces[name][key] = {
                        "ledger": log,
                        "scores": {
                            span: {k: v[span]["rmse"] for k, v in result.items()}
                            for span in supported
                        },
                    }
                    if d == "11-19" and i in (1, 2) and name == "freeport":
                        spotlight[key] = {k: v["first"] for k, v in result.items()}
    groups = {}
    for station, data in rows.items():
        g = {}
        for label, sections in data.items():
            for span, by in sections.items():
                for sensitivity in ("all", "omit"):
                    selection = (
                        by
                        if sensitivity == "all"
                        else {k: x for k, x in by.items() if not k.startswith("11-19/")}
                    )
                    label2 = label + ("_without_last" if sensitivity == "omit" else "")
                    g.setdefault(label2, {})[span] = summary(selection, span)
        groups[station] = g
    return {
        "gates": review(groups, spotlight),
        "groups": groups,
        "spot": spotlight,
        "cases": traces,
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["gates"])
    for k, q in obj["spot"].items():
        print(k, [(m, round(float(v["rmse"]), 3)) for m, v in q.items()])
    for name, g in obj["groups"].items():
        for label, by in g.items():
            if "without" in label:
                continue
            for s, row in by.items():
                print(
                    name, label, s, [round(float(v["rmse"]), 3) for v in row.values()]
                )
