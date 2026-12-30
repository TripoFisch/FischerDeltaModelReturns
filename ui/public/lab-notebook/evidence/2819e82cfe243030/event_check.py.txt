"""Retrospective neighborhood checks of the fixed warning set. Nothing here enters choose()."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from frontier import STEP, panels
from ledger_cases import receipt
from receipts import save
from source_case import connect, epoch, issues, load_window
from warning_clock import RULES, choose

FROZEN = (
    Path(__file__).resolve().parents[1] / "budget216_flags_20261230" / "results.json"
)
SPEEDS = (0.5, 1.0, 2.0)
THA = "THA"
TIDE = "11447650"


def inventory(path):
    source = json.loads(FROZEN.read_bytes())["clocks"]["uniform_15m"]["stations"]
    found = {}
    totals = {}
    feed = {}
    for p in panels(path):
        d = choose(p, STEP)
        feed[p.day, p.site] = p
        stats = totals.setdefault(p.site, dict.fromkeys(RULES, 0))
        for k in RULES:
            for j in np.flatnonzero(d.flags[k]):
                idx = int(d.front.index[j])
                previous = int(d.front.before[j])
                found.setdefault((p.day, p.site, idx, previous), []).append(k)
                stats[k] += 1
    for site, r in source.items():
        if totals[site] != {k: s["raised"] for k, s in r["flags"].items()}:
            raise ArithmeticError("Warning cohort changed")
    return feed, found


def moved(p, center, hours):
    """Test adjacent scheduled windows, no partial estimates over missing periods."""
    x = p.x
    pos = np.arange(len(x))
    required = hours * (1 if p.site == THA else 4)
    avail = np.isfinite(x)
    left = x[avail & (pos >= center - 4 * hours) & (pos < center)]
    right = x[avail & (pos >= center) & (pos < center + 4 * hours)]
    ok = (
        min(len(left), len(right)) >= 0.75 * required
        and center - 4 * hours >= 0
        and center + 4 * hours <= len(x)
    )
    return {
        "before": len(left),
        "after": len(right),
        "shift": float(np.median(right) - np.median(left)) if ok else None,
        "range_before": np.ptp(left) if ok else None,
        "range_after": np.ptp(right) if ok else None,
    }


def identity(x, k, direction):
    count = 1
    j = k + direction
    while 0 <= j < len(x) and x[j] == x[k]:
        count += 1
        j += direction
    return count


def local(p, idx, prev):
    x = p.x
    valid = np.flatnonzero(np.isfinite(x))
    later = valid[valid > idx]
    segment = x[max(0, idx - 8) : idx + 9]
    z = {
        "time": epoch(int(p.stamp(idx))),
        "jump": x[idx] - x[prev],
        "prior_steps": idx - prev,
        "next_steps": int(later[0]) - idx if len(later) else None,
        "flat_before": identity(x, prev, -1),
        "flat_after": identity(x, idx, 1),
        "positive": int(np.sum(segment > 0)),
        "negative": int(np.sum(segment < 0)),
        "reversals": int(np.sum(segment[:-1] * segment[1:] < 0)),
        "medians": {str(h): moved(p, idx, h) for h in (1, 6, 24)},
    }
    if p.site == TIDE:
        around = x[idx - 50 : idx + 50] if idx >= 50 else np.array([])
        z["range_25h"] = (
            np.ptp(around) if len(around) == 100 and np.isfinite(around).all() else None
        )
        z["previous_cycle"] = {
            str(lag): x[idx - lag] - x[prev - lag]
            if prev >= lag and np.isfinite(x[[prev - lag, idx - lag]]).all()
            else None
            for lag in (99, 100)
        }
    return z


def related(p, idx, delay, observed):
    out = {}
    for speed in SPEEDS:
        point = idx + delay / (speed * STEP)
        by = {}
        for timing in (-1, 0, 1):
            v = moved(p, point + timing * 4, 3)
            shift = v["shift"]
            by[str(timing)] = {
                **v,
                "same": None if shift is None else shift * observed > 0,
                "similar": None
                if shift is None
                else shift * observed > 0 and abs(shift) >= 0.25 * abs(observed),
            }
        out[str(speed)] = {
            "offset_hours": delay / (speed * 3600),
            "three": by,
            "day": moved(p, point, 24),
        }
    return out


def evaluate(path):
    meta = receipt()
    routes = meta["network"]["routes"]
    feed, events = inventory(path)
    results = []
    with closing(connect(Path(path))) as db:
        for day in issues():
            cohort = [k for k in events if k[0] == day]
            if not cohort:
                continue
            raw = load_window(db, day, receipt=meta)
            for key in cohort:
                _, site, idx, prev = key
                p = feed[day, site]
                flow = local(p, idx, prev)
                t = int(p.stamp(idx))
                evidence = {
                    "day": day,
                    "site": site,
                    "rules": events[key],
                    "local": flow,
                    "qualifier": raw[site][t][1],
                    "unit": "m3/s",
                    "related": {},
                }
                branches = {}
                if site == "GRL":
                    d = routes["boyds"]["dist_m"]
                    branches = {
                        "THA": -routes["gridley"]["dist_m"][THA],
                        "FSB": d["GRL"],
                        "11421000": d["GRL"] - d["11421000"],
                    }
                elif site == "11289650":
                    branches = {"11290000": routes["modesto"]["dist_m"][site]}
                elif site not in (TIDE, "11303500"):
                    raise ValueError("Unexpected alert")
                for k, dist in branches.items():
                    other = feed[day, k]
                    if other.base != p.base:
                        raise ValueError("Different station clocks")
                    evidence["related"][k] = related(other, idx, dist, flow["jump"])
                results.append(evidence)
    tide = [z["local"] for z in results if z["site"] == TIDE]
    prior = {}
    for lag in ("99", "100"):
        shifts = [
            z["previous_cycle"][lag] * z["jump"]
            for z in tide
            if z["previous_cycle"][lag] is not None
        ]
        prior[lag] = {"paired": len(shifts), "direction": sum(x > 0 for x in shifts)}
    return {
        "records": results,
        "tide": {
            "alerts": len(tide),
            "sign_change_within_2h": sum(z["reversals"] > 0 for z in tide),
            "both_signs": sum(min(z["positive"], z["negative"]) > 0 for z in tide),
            "cycle": prior,
        },
    }


if __name__ == "__main__":
    result = evaluate(sys.argv[1])
    save(result, sys.argv[2])
    print(result["tide"])
    for z in result["records"]:
        if z["site"] == TIDE:
            continue
        a = z["local"]
        print(
            z["site"],
            a["time"],
            a["jump"],
            a["flat_before"],
            a["flat_after"],
            a["prior_steps"],
            a["next_steps"],
            [(k, d["shift"], d["range_after"]) for k, d in a["medians"].items()],
        )
        for n, table in z["related"].items():
            print(
                n,
                [
                    (
                        k,
                        round(float(v["offset_hours"]), 2),
                        v["three"]["0"]["shift"],
                        v["day"]["shift"],
                        sum(bool(i["similar"]) for i in v["three"].values()),
                    )
                    for k, v in table.items()
                ],
            )
