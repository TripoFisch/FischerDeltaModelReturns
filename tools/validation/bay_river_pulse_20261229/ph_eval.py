"""Evaluate registered diagnostics without post-selection of stations or events."""

from __future__ import annotations

import sys

import numpy as np

from ph_issues import HISTORY, HOURS, cases, past_only
from ph_metrics import (
    boot,
    details,
    gains,
    leave_one,
    pair,
    stress,
    summarize,
    superior,
    valid,
)
from ph_model import BASE, options, paths
from ph_sources import DATES, SITES, gauges, origin, read, save


def choose(scores):
    base = scores[BASE]["level"]
    trials = [k for k in scores if k != BASE]
    eligible = [
        k
        for k in trials
        if all(scores[k]["level"][s][0] <= base[s][0] for s in SITES[1:3])
    ]
    order = sorted(eligible or trials, key=lambda k: (scores[k]["level"]["all"][0], k))
    return {"contender": order[0], "eligible": eligible, "ranking": order}


def measured(group, data):
    # Arrival timing only. A seven-day initial history and unscored
    # neighborhoods following a long gap protect the upstream clock.
    flow = past_only(data[:, :3])
    t0 = np.flatnonzero(np.isfinite(flow).all(axis=1))[0]
    flow = flow[t0:]
    y = data[t0 + HISTORY :, 1:3][None].copy()
    stale = np.zeros(len(flow), bool)
    current = np.arange(len(flow))
    for x in data[t0:, :2].T:
        last = np.maximum.accumulate(np.where(np.isfinite(x), current, -1))
        stale |= (current - last) > 12
    mask = np.convolve(stale.astype(int), np.ones(HISTORY + 1, int), mode="valid") > 0
    y[:, mask] = np.nan
    pred = {}
    scores = {}
    ledger = {}
    raw = data[t0 + HISTORY :]
    for name in options():
        q, vol = paths(flow[None], name)
        z = q[:, HISTORY:]
        pred[name] = z
        scores[name] = summarize(y, z)
        ledger[name] = vol
    # Three estimate columns, pooled first and then the two gauges.
    blocks = np.random.default_rng(20261229).integers(
        0, y.shape[1] - 168 + 1, size=(2000, int(np.ceil(y.shape[1] / 168)))
    )
    risks = {}
    for k, z in pred.items():
        ref = "registered/" + k.split("/")[1]
        risks[k] = {}
        for base in sorted({BASE, ref}):
            risks[k][base] = {
                "stress": stress(y, z, pred[base]),
                "interval": boot(y, z, pred[base], blocks),
                "both": superior(scores, k, base),
            }
    save("measured-" + group, scores)
    save("measured-risk-" + group, risks)
    save("balances-" + group, ledger)
    save("weirs-" + group, spills(raw, y, pred))
    return scores, {
        "discarded_before_history": int(t0),
        "start_utc": origin(group).isoformat(),
        "warmup_hours": HISTORY,
        "excluded_stale": int(mask.sum()),
        "eligible_hours": int(valid(y).sum()),
    }


def spills(raw, y, pred):
    wet = {}
    for i, site in enumerate(SITES[3:], 3):
        v = valid(y)[0] & np.isfinite(raw[:, i]) & (raw[:, i] > 0)
        if not v.any():
            wet[site] = {"hours": 0}
            continue
        wet[site] = {
            "hours": int(v.sum()),
            "peak": float(raw[v, i].max()),
            "conditional": {k: pair(y[:, v], p[:, v]) for k, p in pred.items()},
        }
    return wet


def issue_test(group, product, data):
    x, y0, future, tags = cases(group, product, data)
    assert all(
        max(t["final_source_age_hours"]) <= 5 for t in tags.values() if t["used"]
    )
    y = y0[:, :, 1:3].copy()
    n = HOURS[product]
    local = {
        "direct": future[:, :, 1:3],
        "hold": np.repeat(x[:, HISTORY - 1 : HISTORY, 1:3], n, axis=1),
    }
    chain = dict(local)
    balances = {}
    for name in options():
        z, q, m = paths(x, name, start=HISTORY + 1)
        local[name] = z[:, -n:]
        chain[name] = q[:, -n:]
        balances[name] = m
    save("water-" + group + "-" + product, balances)
    for key, d in (("local", local), ("chain", chain)):
        scores = {k: details(y, z) for k, z in d.items()}
        risks = {}
        for k, z in d.items():
            if k in ("hold", "direct"):
                continue
            ref = "registered/" + k.split("/")[1]
            risks[k] = {}
            for c in sorted({ref, "direct", "hold", BASE}):
                risks[k][c] = {
                    "stress": stress(y, z, d[c]),
                    "omit": leave_one(y, z, d[c]),
                    "both": superior(scores, k, c),
                }
        if product == "hefs":
            nine = HOURS["det"]
            for name, z in d.items():
                scores[name]["first9"] = summarize(y[:, :nine], z[:, :nine])
        suffix = group + "-" + product + "-" + key
        save("issues-" + suffix, scores)
        save("risk-" + suffix, risks)
    return tags


def gate(group, choice):
    control = read("measured-risk-" + group)[choice][BASE]
    yes = (
        all(control["both"].values())
        and min(control["interval"][0]) > 0
        and gains(control["stress"])
    )
    result = {"selected": choice, "measured": yes}
    for prod in HOURS:
        for kind in ("local", "chain"):
            k = prod + "-" + kind
            tests = read("risk-" + group + "-" + k)[choice]
            result[k] = {
                c: all(v["both"].values())
                and gains(v["stress"])
                and np.min(v["omit"]) > 0
                for c, v in tests.items()
            }
    return result


def run(group):
    from ph_lock import check, selected

    assert group in DATES
    if group == "early":
        check()
    else:
        selected()
    data, audit = gauges(group)
    scores, meta = measured(group, data)
    if group == "early":
        save("ranking", choose(scores))
    selection = read("ranking")["contender"]
    print(
        group,
        "contender",
        selection,
        "diagnostic",
        scores[selection]["level"],
        "reference",
        scores[BASE]["level"],
        flush=True,
    )
    audit["diagnostic"] = meta
    for prod in HOURS:
        audit[prod] = issue_test(group, prod, data)
    save("audit-" + group, audit)
    save("gate-" + group, gate(group, selection))
    print(group, read("gate-" + group))


if __name__ == "__main__":
    run(sys.argv[1])
