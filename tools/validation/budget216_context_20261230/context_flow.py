"""Flow changes compared against prior available feeding-channel observations."""

from __future__ import annotations

import sys
from dataclasses import replace

import numpy as np
from frontier import STEP, panels
from ledger_cases import receipt
from receipts import save
from source_case import epoch
from warning_clock import LATENCIES, choose, followup, measures, merge, scored, tallies

SPEEDS = (0.5, 1.0, 2.0)
WIDTH = 3 * 3600
RULES = ("motion", "three_hours")


def recent(p, a, limit, known):
    """As-of without interpolation past limit or any still unseen measurement."""
    pos = (np.asarray(limit) - p.base) // STEP
    idx = pos[:, None] - np.arange(5)[None, :]
    j = np.clip(idx, 0, len(a) - 1)
    ok = (
        (idx >= 0)
        & (idx < len(a))
        & (p.stamp(j) >= np.asarray(limit)[:, None] - 3600)
        & (a[j] <= np.asarray(known)[:, None])
    )
    i = np.max(np.where(ok, j, -1), axis=1)
    return np.where(i >= 0, p.x[i], np.nan)


def first(when, flag):
    hits = np.flatnonzero(flag)
    select = np.zeros(len(when), bool)
    if len(hits):
        select[hits] = np.r_[True, np.diff(when[hits]) > WIDTH]
    return select


def signed(p, d, indices):
    z = d.front
    idx = z.index[indices, None] - np.arange(1, 97)[None, :]
    j = np.maximum(idx, 0)
    ok = (idx >= 0) & (z.available[j] <= z.receipt[indices, None])
    return np.any(ok & (p.x[j] > 0), axis=1) & np.any(ok & (p.x[j] < 0), axis=1)


def local(p, d, rule):
    if rule == "motion":
        return d, d.eligible[rule], d.flags[rule]
    z = d.front
    earlier = recent(p, z.available, p.stamp(z.index) - WIDTH, z.receipt)
    eligible = d.eligible["motion"] & np.isfinite(earlier)
    hit = eligible & (
        abs(d.value - earlier)
        > np.maximum(5.0, np.maximum(0.25 * d.scale, 10 * d.motion))
    )
    return replace(d, previous=earlier), eligible, hit


def branch_check(feed, route, delay, stamp, receipt_at, jump):
    tests = []
    for speed in SPEEDS:
        upstream = []
        for key, metres in route["dist_m"].items():
            p = feed[key]
            a = p.ready(delay)
            limit = stamp - int(np.ceil(metres / speed))
            shift = recent(p, a, limit, receipt_at) - recent(
                p, a, limit - WIDTH, receipt_at
            )
            upstream.append(shift)
        q = np.stack(upstream)
        complete = np.isfinite(q).all(axis=0)
        mode = np.sign(jump)
        sum_agrees = complete & (mode * q.sum(axis=0) >= 0.25 * abs(jump))
        any_agrees = complete & (np.max(mode * q, axis=0) >= 0.25 * abs(jump))
        tests.append(np.stack([complete, sum_agrees, any_agrees]))
    return np.stack(tests, axis=2)


def run(feed, route, delay, rule):
    p = feed[route["target"]]
    d, eligible, flags = local(p, choose(p, delay), rule)
    z = d.front
    idx = np.flatnonzero(first(z.receipt, flags))
    stamp = p.stamp(z.index[idx])
    back = d.value[idx] - d.previous[idx]
    tests = branch_check(feed, route, delay, stamp, z.receipt[idx], back)
    valid, net, arm = tests
    in_tide = signed(p, d, idx)
    good = np.any(arm | net, axis=1)
    uncertain = ~good & ~valid.all(axis=1)
    unsupported = ~good & ~uncertain
    select = np.zeros(len(flags), dtype=bool)
    select[idx] = unsupported
    label, times = followup(p, d)
    answer = {
        "eligible": int(eligible.sum()),
        "hits": int(flags.sum()),
        "alerts": len(idx),
        "mixed_signs": int(in_tide.sum()),
        "net": int(net.any(axis=1).sum()),
        "branch": int(arm.any(axis=1).sum()),
        "verified": int(good.sum()),
        "partial": int(uncertain.sum()),
        "absent": int(unsupported.sum()),
        "absent_mixed": int(np.sum(unsupported & in_tide)),
        "next_update": int(np.sum(select & (label != "unknown"))),
        "wait_seconds": int(np.sum(times[select & (label != "unknown")])),
        "one_hour": tallies(measures(p, d, 1), select, True),
    }
    if answer["verified"] + answer["partial"] + answer["absent"] != len(idx):
        raise ValueError("Event counts")
    events = [
        {
            "t": epoch(int(t)),
            "site": p.site,
            "change": v,
            "mixed": bool(m),
            "category": "verified" if g else "partial" if x else "absent",
            "speed_by_available_net_branch": tests[:, i, :].T.tolist(),
        }
        for i, (t, v, m, g, x) in enumerate(
            zip(stamp, back, in_tide, good, uncertain, strict=True)
        )
    ]
    return answer, events


def study(path):
    network = receipt()
    routes = {
        k: r for k, r in network["network"]["routes"].items() if network["eligible"][k]
    }
    unique = {}
    for name, r in routes.items():
        unique.setdefault(r["target"], name)
    data = {}
    for p in panels(path):
        if p.family != "bypass":
            data.setdefault(p.day, {})[p.site] = p
    result = {"primary": unique, "clocks": {}}
    for label, delay in LATENCIES.items():
        record = {}
        for rule in RULES:
            detail = {}
            alert = {}
            for name, r in routes.items():
                rows = []
                events = []
                for feed in data.values():
                    stats, observed = run(feed, r, delay, rule)
                    rows.append(stats)
                    events.extend(observed)
                detail[name] = merge(rows)
                alert[name] = events
            rows = [detail[k] for k in unique.values()]
            pool = merge(rows)
            record[rule] = {
                "all": scored(pool),
                "per_route": scored(detail),
                "events": alert,
                "stations_supported": sum(w["verified"] > 0 for w in rows),
                "stations_discrepant": sum(w["absent"] > 0 for w in rows),
            }
        result["clocks"][label] = record
    primary = result["clocks"]["uniform_15m"]
    for k, r in primary.items():
        key_points = {}
        for s, t in (("GRL", "2026-11-12T20:45"), ("11303500", "2026-11-25T20:45")):
            key_points[s] = any(
                e["category"] == "absent" and e["t"].startswith(t)
                for e in r["events"][unique[s]]
            )
        r["known_points"] = key_points
        r["review"] = bool(
            all(key_points.values())
            and min(r["stations_supported"], r["stations_discrepant"]) >= 3
            and all(
                c[k]["all"]["absent"] < 0.01 * c[k]["all"]["eligible"]
                for c in result["clocks"].values()
            )
        )
    return result


if __name__ == "__main__":
    data = study(sys.argv[1])
    save(data, sys.argv[2])
    for c, rec in data["clocks"].items():
        for name, r in rec.items():
            print(
                c,
                name,
                r["all"],
                r["stations_supported"],
                r["stations_discrepant"],
                r.get("known_points"),
            )
            print(
                [
                    (k, a["alerts"], a["verified"], a["partial"], a["absent"])
                    for k, a in r["per_route"].items()
                    if a["alerts"]
                ]
            )
