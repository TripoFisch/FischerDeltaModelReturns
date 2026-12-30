"""Identical testing clocks and prior controls, independent intervention."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, STEP, fallback, metrics, sources, verifying
from clock_trials import summary
from ledger_cases import receipt
from peak_clock import LABELS, trial
from receipts import save
from source_case import connect, frame, issues, load_window
from support_gate import FIXED, direct

BASE = (
    Path(__file__).resolve().parents[1] / "budget216_celerity_20261230" / "results.json"
)


def assess(groups, logs, choices):
    answer = {}
    for k in choices:
        regressions = []
        strict = []
        outside = []
        for site, g in groups.items():
            for label, cases in g.items():
                for span, z in cases.items():
                    if any(
                        z[k][m] > 1.01 * z["fixed"][m] + 0.01 for m in ("rmse", "mae")
                    ):
                        regressions.append([site, label, span])
                    if (
                        site == "freeport"
                        and span == "first"
                        and "without" not in label
                        and z[k]["rmse"] >= z["fixed"]["rmse"]
                    ):
                        strict.append(label)
                    if (
                        span == "first"
                        and "without" in label
                        and z[k]["rmse"] > z["fixed"]["rmse"] + 1.0e-8
                    ):
                        outside.append([site, label])
        before = {
            site: {
                d: y["scores"]["first"][k] - y["scores"]["first"]["fixed"]
                for d, y in cases.items()
                if "first" in y["scores"]
            }
            for site, cases in logs.items()
        }
        pair = [before["freeport"][f"11-19/{day}"] for day in (1, 2)]
        good = min(pair) < -1.0e-8 and max(pair) <= 1.0e-8
        gained = sorted(
            {
                d
                for site in before.values()
                for d, z in site.items()
                if not d.startswith("11-19/") and z < -1.0e-8
            }
        )
        answer[k] = {
            "regressions": regressions,
            "freeport": strict,
            "without_last": outside,
            "pair": pair,
            "earlier_wins": gained,
            "travel_gate": good
            and not (regressions or strict or outside)
            and len(gained) >= 3,
        }
    return answer


def study(path, method=trial, labels=LABELS):
    refs = json.loads(BASE.read_bytes())["cases"]
    net = receipt()
    feeds = sources()
    rows = {k: {} for k in SITES}
    logs = {k: {} for k in SITES}
    with closing(connect(Path(path))) as db:
        for d, t in issues().items():
            x = frame(load_window(db, d, receipt=net), t, STEP)
            for i in range(14):
                off = 96 * i
                stamp = t + 86400 * i
                key = f"{d}/{i}"
                label = "shifted" if i else "original"
                for site, gauge in SITES.items():
                    r = net["network"]["routes"][site]
                    h = {
                        s: x[s][off : off + ORIGIN - 3].copy()
                        for s in (gauge, *r["dist_m"])
                    }
                    ctl, _ = direct(site, r, stamp, 1, h, feeds[gauge], FIXED)
                    anchor = fallback(feeds[gauge], stamp, h[gauge])
                    pred, record = method(site, r, h, anchor, ctl)
                    pred.update(hold=np.full(len(ctl), anchor.held), fixed=ctl)
                    y = verifying(x[gauge][off:], anchor.width)
                    sc = metrics(y, {m: v[: len(y)] for m, v in pred.items()})
                    check = refs[site][key]["scores"]
                    for span, ref in check.items():
                        for m in ("combined", "hold", "fixed"):
                            if not np.isclose(
                                ref[m], sc[m][span]["rmse"], rtol=1.0e-8, atol=1.0e-8
                            ):
                                raise ValueError("Old control changed")
                        cases = rows[site].setdefault(label, {}).setdefault(span, {})
                        cases[key] = {"metrics": sc}
                    logs[site][key] = {
                        "source": record,
                        "scores": {
                            s: {m: z[s]["rmse"] for m, z in sc.items()} for s in check
                        },
                    }
    groups = {}
    for site, series in rows.items():
        result = {}
        for label, domains in series.items():
            for span, cases in domains.items():
                early = {d: z for d, z in cases.items() if not d.startswith("11-19/")}
                result.setdefault(label, {})[span] = summary(cases, span)
                result.setdefault(label + "_without_last", {})[span] = summary(
                    early, span
                )
        groups[site] = result
    return {"checks": assess(groups, logs, labels), "groups": groups, "origins": logs}


def display(obj, labels):
    for k, y in obj["checks"].items():
        print(k, y)
    for site, g in obj["groups"].items():
        for label, windows in g.items():
            for h, a in windows.items():
                print(
                    site,
                    label,
                    h,
                    [round(float(a[m]["rmse"]), 3) for m in ("fixed", *labels)],
                )
    for day in ("11-19/1", "11-19/2"):
        z = obj["origins"]["freeport"][day]
        print(day, z["source"]["branches"], z["scores"]["first"])


if __name__ == "__main__":
    out = study(sys.argv[1])
    save(out, sys.argv[2])
    display(out, LABELS)
