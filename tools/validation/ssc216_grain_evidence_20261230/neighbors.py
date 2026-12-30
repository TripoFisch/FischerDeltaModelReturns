"""Paired laboratory versus optical contrasts at neighboring gauges."""

import json
import sys
from datetime import datetime
from itertools import combinations
from math import comb
from pathlib import Path

import field
import numpy as np
from grain_audit import samples
from grain_clock import align


def timed(web):
    records = align(web)
    times = {}
    for s in samples():
        if not s["cdec"]:
            continue
        t = datetime.fromisoformat(s["time"])
        key = field.SITES[s["site"]], (t - 8 * field.HOUR).date()
        if key in times:
            raise ValueError("Duplicate day")
        times[key] = t
    for site, rows in records.items():
        for row in rows:
            row["time"] = times[(site, row["day"])]
    return records


def matches(left, right, mode):
    choices = []
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            gap = abs((a["time"] - b["time"]).total_seconds())
            if a["method"] != b["method"] and mode != "same_day":
                continue
            if mode != "week" and a["day"] != b["day"]:
                continue
            if mode == "strict" and gap > 7200:
                continue
            if mode == "week" and gap > 604800:
                continue
            choices.append((gap, a["time"], i, j))
    hits = []
    used_a = set()
    used_b = set()
    for _, _, i, j in sorted(choices):
        if i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        hits.append((left[i], right[j]))
    return hits


def exact(a):
    return a["level"] / a["estimate"][4]


def interval(a):
    around = a["estimate"][3:6]
    if not np.isfinite(around).all():
        return None
    y = a["level"]
    stress = max(0.5, 0.1 * y)
    if stress >= y:
        raise ValueError("Out of range")
    return (y - stress) / max(around), (y + stress) / min(around)


def tally(pairs):
    if not pairs:
        return {"n": 0}
    x = np.array([[exact(a), exact(b)] for a, b in pairs])
    z = np.log(x[:, 0] / x[:, 1])
    sign = np.sign(np.median(z))
    support = int((sign * z > 0).sum())
    n = len(z)
    diff = int((z != 0).sum())
    fewer = min(int((z > 0).sum()), int((z < 0).sum()))
    leave = [np.exp(np.median(np.delete(z, i))) for i in range(n)] if n >= 2 else []
    edge = (min(leave) if sign > 0 else max(leave)) if leave else None
    stress = []
    for a, b in pairs:
        u = interval(a)
        v = interval(b)
        if u and v:
            stress.append((u[0] / v[1], u[1] / v[0]))
    clear = sum(
        low > 1 if sign > 0 else high < 1 if sign < 0 else False for low, high in stress
    )
    return {
        "n": n,
        "ratio": np.exp(np.median(z)),
        "same_direction": support,
        "sign": int(sign),
        "ties": n - diff,
        "max_gap_min": max(
            abs((a["time"] - b["time"]).total_seconds()) / 60 for a, b in pairs
        ),
        "left_under_right_over": int(((x[:, 0] > 1) & (x[:, 1] < 1)).sum()),
        "right_under_left_over": int(((x[:, 0] < 1) & (x[:, 1] > 1)).sum()),
        "two_sided_sign": min(
            1.0, 2 * sum(comb(diff, k) for k in range(fewer + 1)) / 2**diff
        ),
        "weakest_ratio_omit_one": edge,
        "complete_stress": len(stress),
        "same_under_stress": clear,
        "opposite_under_stress": sum(
            high < 1 if sign > 0 else low > 1 if sign < 0 else False
            for low, high in stress
        ),
    }


def contrast(a, b):
    out = {}
    for mode in ("strict", "same_day", "same_method", "week"):
        x = tally(matches(a, b, mode))
        x["not_paired"] = [len(a) - x["n"], len(b) - x["n"]]
        out[mode] = x
    row = out["strict"]
    out["supported"] = bool(
        row["n"] >= 8
        and row["sign"] == out["week"]["sign"]
        and row["same_direction"] >= 0.75 * row["n"]
        and row["weakest_ratio_omit_one"] ** row["sign"] > 1.25
        and row["complete_stress"] >= 8
        and row["same_under_stress"] > 0.5 * row["complete_stress"]
    )
    return out


def review(web):
    obs = timed(web)
    return {
        a + "/" + b: contrast(obs[a], obs[b])
        for a, b in combinations(sorted(obs), 2)
        if field.CDEC[a][1] == field.CDEC[b][1]
    }


if __name__ == "__main__":
    result = review(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("w") as f:
        f.write(
            json.dumps(result, allow_nan=False, indent=2, default=lambda v: v.item())
            + "\n"
        )
    for pair, r in result.items():
        print(pair, r["supported"], r["strict"])
        print(
            [
                (key, y["n"], y.get("ratio"))
                for key, y in r.items()
                if key != "supported"
            ]
        )
