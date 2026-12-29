"""Assess exact reporting, single omitted samples and missed within-hour heat."""

from collections import Counter
from datetime import UTC, datetime

import numpy as np
from tg_data import SITES
from tg_gap import bounds, cover, errors, single

from qs_assemble import data
from qs_source import TG, read, save


def outages(source):
    t, h, e, ht, et, eligible, _ = source
    absence = ~np.isfinite(h[:-1])
    count = absence.sum(-1)
    indices = np.arange(1920) * 4 + 3
    response = np.isfinite(e[indices])
    accepted = response & eligible
    unique = absence & (count == 1)[:, None]
    shared = absence & (count >= 2)[:, None]
    report = {}
    for name, index in {
        "single": unique,
        "shared": shared,
        "all": absence & (count == 9)[:, None],
    }.items():
        code = et[indices]
        report[name] = {
            "absent": index.sum(),
            "eligible_sites": (index & eligible).sum(),
            "hour_status": dict(Counter(ht[:-1][index].tolist())),
            "event_status": dict(Counter(code[index].tolist())),
            "event": (index & response).sum(),
            "matched": (index & accepted).sum(),
            "adjacent": (
                index
                & eligible
                & np.isfinite(e[indices - 1])
                & np.isfinite(e[indices + 1])
            ).sum(),
            "by_site": {
                site: {
                    "n": index[:, i].sum(),
                    "event": (index[:, i] & response[:, i]).sum(),
                    "accepted": (index[:, i] & accepted[:, i]).sum(),
                }
                for i, site in enumerate(SITES)
            },
        }
    rows = {}
    for i in np.nonzero(count == 9)[0]:
        u = datetime.fromtimestamp(int(t[0] + (i - 23) * 3600), UTC).isoformat()
        rows[u] = {
            s: [ht[i, k], *et[indices[i] - 1 : indices[i] + 2, k].tolist()]
            for k, s in enumerate(SITES)
        }
    report["all_times_utc"] = rows
    return report


def highs(x, z):
    # x is the prior hourly observation set and z uses genuine event timestamps.
    m = read("fits", TG)
    choice = read("gap-choice", TG)
    pairs, count = bounds(x, m, choice["bracket"])
    answer = {}
    for i, s in enumerate(SITES):
        valid = (count[:, i] == 23) & np.isfinite(z[:, i]).all(-1)
        who = np.nonzero(valid)[0]
        target = z[who, i].max(-1)
        b = pairs[who, i]
        predictor = np.empty(len(who))
        observed = np.empty(len(who))
        for a, day in enumerate(who):
            j = int(np.nonzero(~np.isfinite(x[day, i]))[0][0])
            p, _ = single(x[day : day + 1, i], j, m[s])
            predictor[a] = p[choice["point"]][0]
            observed[a] = p["observed"][0]
        w = b[:, 1] - b[:, 0]
        screen = w <= 0.1 + 1e-10
        answer[s] = {
            "eligible": (count[:, i] == 23).sum(),
            "range": cover(b, target),
            "below": (target < b[:, 0] - 1e-10).sum(),
            "above": (target > b[:, 1] + 1e-10).sum(),
            "narrow": cover(b[screen], target[screen]),
            "other": cover(b[~screen], target[~screen]),
            "retained": errors(observed - target),
            "quadratic": errors(predictor - target),
        }
    return answer


def compare(q, t):
    answer = {}
    y = 20.0
    for i, s in enumerate(SITES):
        month = {}
        for m in (5, 6, 7):
            # Endpoints at 08 UTC belong to the preceding local day.
            active = np.array(
                [datetime.fromtimestamp(int(u) - 36000, UTC).month == m for u in t]
            )
            z = q[active, i]
            valid = np.isfinite(z).all(-1)
            d = z[valid]
            h = d[:, 3::4]
            dense = d.max(-1)
            sampled = h.max(-1)
            exact = abs(dense - sampled) < 1e-10
            longest = np.maximum.accumulate(
                np.where(d <= y, np.arange(1, 97), 0), axis=1
            )
            hlong = np.maximum.accumulate(np.where(h <= y, np.arange(1, 25), 0), axis=1)
            amount = (d > y).sum(-1) / 4 - (h > y).sum(-1)
            longest_diff = (np.arange(1, 97) - longest).max(-1) / 4 - (
                np.arange(1, 25) - hlong
            ).max(-1)
            month[m] = {
                "observed_days": len(z),
                "complete": valid.sum(),
                "same_high": exact.sum(),
                "first_high_slot": np.bincount(d.argmax(-1) % 4, minlength=4),
                "max_increment": errors(dense - sampled),
                "increments": errors((dense - sampled)[~exact]),
                "mean_increment": errors(d.mean(-1) - h.mean(-1)),
                "hours_above": errors(amount),
                "longest_hours": errors(longest_diff),
            }
        a = q[:, i].max(-1)
        b = q[:, i, 3::4].max(-1)
        dense = np.lib.stride_tricks.sliding_window_view(a, 7).mean(-1)
        hour = np.lib.stride_tricks.sliding_window_view(b, 7).mean(-1)
        ok = np.isfinite(dense) & np.isfinite(hour)
        spring = ok & np.array(
            [datetime.fromtimestamp(int(u) - 36000, UTC).month <= 6 for u in t[6:]]
        )
        answer[s] = {
            "months": month,
            "weekly_increment": errors((dense - hour)[ok]),
            "early_20C": {
                "n": spring.sum(),
                "dense": ((dense > y) & spring).sum(),
                "sampled": ((hour > y) & spring).sum(),
            }
            if s == "FTA25"
            else None,
        }
    return answer


def diagnose(y, source):
    t, x, z, q, a = data(source)
    result = {
        "station": source[-1],
        "outages": outages(source),
        "highs": highs(x, z),
        "subhourly": compare(q, t),
        "added": dict(zip(SITES, a.sum((0, 2)), strict=True)),
    }
    save(f"measured-{y}", result, True)
    print(y, {k: v.get("accepted") for k, v in result["station"].items()}, a.sum())
