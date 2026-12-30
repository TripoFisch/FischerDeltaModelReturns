"""Conservative pathway diagnostic using only the first two channel interfaces."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import replay
from availability import mask_run
from fdmr_plugins.dsm2 import operated_quality as oq
from river_events import SPECS, event, observations


def steps(frac, old, new, q0, q1, left_source, right_source, seconds):
    """Limited Courant number. The third coordinate holds unresolved water."""
    take = np.maximum(-q0, 0) + np.maximum(q1, 0)
    if min(old.min(), new.min()) <= 0 or np.any(frac < 0):
        raise ValueError("Unsupported cell")
    n = max(1, int(np.ceil((seconds * take / np.minimum(old, new)).max() / 0.8)))
    ds = seconds / n
    qin = np.maximum(q0, 0) * ds
    rin = np.maximum(-q1, 0) * ds
    carry = np.minimum(qin, np.maximum(np.r_[left_source, q1[:-1]], 0) * ds)
    back = np.minimum(rin, np.maximum(-np.r_[q0[1:], right_source], 0) * ds)
    extra = qin - carry + rin - back
    discharge = take * ds
    recovery = (new - old) / n + discharge - qin - rin
    fill = extra + np.maximum(0.0, recovery)
    fore = carry[:, None]
    aft = back[:, None]
    now = old
    error = 0.0
    for k in range(n):
        final = old + (new - old) * ((k + 1) / n)
        mass = frac * (now - discharge)[:, None]
        mass[1:] += fore[1:] * frac[:-1]
        mass[:-1] += aft[:-1] * frac[1:]
        mass[0, 0] += carry[0]
        mass[-1, 1] += back[-1]
        mass[:, 2] += fill
        denom = final + np.maximum(-recovery, 0.0)
        # An unmodeled loss drains the same mixture as the cell.
        error = max(error, np.max(abs(mass.sum(axis=1) - denom) / denom))
        frac = mass / denom[:, None]
        now = final
    if error > 1e-9 or frac.min() < -1e-13:
        raise ValueError("Volume or mixture failure")
    return frac, n, error


def trace(q, volume, n, pos):
    start, end = n[0], n[0] + n[1]
    ids = np.repeat(np.arange(3), n)
    offset = np.arange(len(ids)) - np.r_[0, n.cumsum()[:-1]][ids]
    v = volume[:, ids] / n[ids]
    a = q[:, 1:4, 0][:, ids]
    b = q[:, 1:4, 1][:, ids]
    left = (offset / n[ids])[None, :]
    right = ((offset + 1) / n[ids])[None, :]
    q0 = a * (1 - left) + b * left
    q1 = a * (1 - right) + b * right
    pick = np.clip(pos * n[1] - 0.5, 0, n[1] - 1) + start
    lo = int(pick)
    hi = min(lo + 1, end - 1)
    out = np.zeros((len(q), 3))
    prev = np.zeros((len(ids), 3))
    prev[:, 2] = 1.0
    out[0, 2] = 1.0
    worst = 0.0
    largest = 0
    for i in range(1, len(q)):
        prev, m, err = steps(
            prev, v[i - 1], v[i], q0[i], q1[i], q[i, 0, 1], q[i, -1, 0], 300.0
        )
        out[i] = (1 - pick + lo) * prev[lo] + (pick - lo) * prev[hi]
        largest = max(m, largest)
        worst = max(worst, err)
    return out, {
        "cells": n.tolist(),
        "most_substeps": largest,
        "worst_volume_error": worst,
    }


def signs(tags, q, ok):
    high = tags > 0
    valid = (tags >= 0) & np.isfinite(q) & ok

    def compare(used):
        result = {}
        for k, choices in (("positive", q > 0), ("negative", q < 0)):
            ix = used & choices
            result[k] = {
                "n": int(ix.sum()),
                "high": int((ix & high).sum()),
                "fraction": float(np.mean(high[ix])) if ix.any() else None,
            }
        a, b = result["negative"], result["positive"]
        result["qualifies"] = bool(
            (used & high).sum() >= 10
            and a["high"]
            and b["n"]
            and a["fraction"] >= 2 * b["fraction"]
        )
        return result

    if not valid.any():
        return {}
    limit = np.median(abs(q[valid]))
    return {
        "all": compare(valid),
        "after_omission": compare(valid & mask_run(high)),
        "faster": compare(valid & (abs(q) > limit)),
        "slower": compare(valid & (abs(q) <= limit)),
        "threshold_m3_s": limit,
    }


def summarize(z, l):
    return {
        k: {
            "n": int(mask.sum()),
            "fractions": z[mask].mean(axis=0).tolist() if mask.any() else None,
        }
        for k, mask in (
            ("all_clocks", np.ones(len(l), bool)),
            ("ordinary", l == 0),
            ("high", l > 0),
            ("sustained", l == 4),
        )
    }


def case(water, d, values):
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    folder = water if d == "11-19" else water / d
    path = folder / "network.pickle"
    if d not in replay.DATES or replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Not an approved water replay")
    with path.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    t, raw, _, observed, _ = values
    t = t[100:]
    obs = observed[100:]
    l = event(raw[100:], 6)[0]
    clock = oq.clock_of(g, w)
    ix = np.searchsorted(clock, t)
    np.testing.assert_array_equal(clock[ix], t)
    assert np.all(np.diff(clock) == 300)
    channel = np.array([g.channel_ids.index(i) for i in (88, 89, 90, 91, 92)])
    up = np.asarray(g.net.up)
    down = np.asarray(g.net.down)
    nodes = down[channel[:-1]]
    np.testing.assert_array_equal(nodes, up[channel[1:]])
    for p in nodes:
        if ((up == p) | (down == p)).sum() != 2:
            raise ValueError("Extra arm needs distinct node labels")
    q = w.flow[:, channel].astype(float)
    vol = w.volume[:, channel[1:4]].astype(float)
    n = np.asarray(g.net.n)[channel[1:4]]
    distance = 0.3048 * SPECS["OH4"]["distance"] / g.net.length[channel[2]]
    simulated = (1 - distance) * q[ix, 2, 0] + distance * q[ix, 2, 1]
    ok = np.isfinite(obs)
    valid = (l >= 0) & ok
    whole = np.ones_like(ok)
    checks = {
        "measured": signs(l, obs, whole),
        "simulated_same": signs(l, simulated, ok),
        "simulated_full": signs(l, simulated, whole),
    }
    matched = valid & (l > 0)
    agreement = {
        key: {
            "n": int(z.sum()),
            "different": int(np.sum(np.sign(obs[z]) != np.sign(simulated[z]))),
        }
        for key, z in (("all", valid), ("high", matched))
    }
    bound = {
        k: signs(l, np.where(ok, obs, sign), whole).get("all")
        for k, sign in (("negative", -1.0), ("positive", 1.0))
    }
    output = {
        "nodes": [int(g.node_ids[p]) for p in nodes],
        "interval": checks,
        "agreement": agreement,
        "missing_bounds": bound,
    }
    for name, size in (("mixed", np.ones_like(n)), ("original", n), ("fine", 2 * n)):
        sites, stats = trace(q, vol, size, distance)
        output[name] = {"accounting": stats, **summarize(sites[ix], l)}
    return output


def run(water, web):
    records = {
        d: case(water, d, values)
        for d, s, values in observations(web)
        if d in replay.DATES and s == "OH4"
    }
    active = [row for row in records.values() if row["original"]["high"]["n"]]
    direction = len(active) >= 2 and all(
        r[k]["qualifies"]
        for row in active
        for r in row["interval"].values()
        for k in ("all", "after_omission")
    )
    attribution = {}
    for i, name in enumerate(("88", "92")):
        tests = []
        for row in active:
            a = row["original"]["high"]["fractions"]
            b = row["original"]["ordinary"]["fractions"]
            c = row["fine"]["high"]["fractions"]
            tests.append(
                a[i] > 0.5
                and a[i] - b[i] >= 0.15
                and a[2] < 0.1
                and max(abs(x - y) for x, y in zip(a, c, strict=True)) < 0.05
            )
        attribution[name] = len(tests) >= 2 and all(tests)
    return {
        "direction_repeats": direction,
        "arm_supported": attribution,
        "rows": records,
    }


if __name__ == "__main__":
    r = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(r, allow_nan=False, indent=2) + "\n")
    print(r["direction_repeats"], r["arm_supported"])
    for d, row in r["rows"].items():
        if row["original"]["high"]["n"]:
            print(
                d,
                row["interval"]["measured"]["all"],
                row["agreement"],
                row["missing_bounds"],
            )
            print(row["original"], row["fine"]["high"])
