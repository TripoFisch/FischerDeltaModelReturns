"""Cross-section uncertainty and provenance at the Benicia monitor."""

import json
import pickle
import sys
from pathlib import Path

import benicia as b
import numpy as np
import replay
import section
import vertical
from fdmr_plugins.dsm2 import operated_quality as oq

ARMS = (440, 441, 454)
HEIGHTS = {"upper": 71 * 0.3048, "lower": 19 * 0.3048}


def depth_ranges(depth, near, local):
    if not np.any(near):
        return {"cells": 0}
    return {
        "cells": int(near.sum()),
        "depth_m": np.percentile(depth[near], [0, 50, 100]).tolist(),
        "submerged": {k: int((depth[near] >= h).sum()) for k, h in HEIGHTS.items()},
        "footprints": {str(k): int((near & local[k]).sum()) for k in ARMS},
    }


def exclusive(depth, wet, local):
    """The first bound counts 454 alone, the second all of its overlaps."""
    masks = {
        "only_454": local[454] & ~(local[440] | local[441]),
        "any_454": local[454],
        "none": ~(local[440] | local[441] | local[454]),
        "deeper_than_upper_height": depth >= HEIGHTS["upper"],
        "deeper_than_lower_height": depth >= HEIGHTS["lower"],
    }
    if not np.any(wet):
        raise ValueError("No linked water")
    return {
        name: {
            k: float(np.sum(weight[m[wet]]) / weight.sum()) for k, m in masks.items()
        }
        for name, weight in (
            ("area", depth[wet]),
            ("conveyance", depth[wet] ** (5 / 3)),
        )
    }


def terrain(inputs, web):
    base, z, mapped, x, y, start, ends, _, local = section.survey(inputs, web)
    axis = ends["to_441_head"] - start
    span = np.linalg.norm(axis)
    along_sensor = (ends["sensor"] - start) @ axis / span
    # The upstream offset cannot clip the outer sampling band.
    if not 100 < along_sensor < span - 100:
        raise ValueError("Sensor cut outside inlet")
    strip, u, cross = section.reach(start, ends["to_441_head"], x, y, 2500.0)
    dist = np.hypot(x - ends["sensor"][0], y - ends["sensor"][1])
    evidence = {
        "files": base["files"],
        "offset_m": along_sensor,
        "heights_m": HEIGHTS,
        "cuts": {},
    }
    for level in (0.0, 0.5, 1.0):
        depth = level - z
        wet = mapped & (depth > 0) & (abs(z) < 200)
        connected, passes = section.linked(strip & wet, u, cross, span)
        if not passes:
            raise ValueError("Stage paths disconnected")
        area = evidence["cuts"][str(level)] = {}
        area["monitor"] = {
            str(radius): depth_ranges(depth, wet & (dist <= radius), local)
            for radius in (dist.min(), 25, 50, 100)
        }
        sections = area["bands"] = {}
        for offset in (-50, 0, 50):
            for width in (50, 100):
                i = connected & (abs(u - along_sensor - offset) <= width / 2)
                shares = exclusive(depth, i, local)
                shares["wet_area_m2"] = depth[i].sum() * section.STEP**2 / width
                sections[f"{offset}_{width}"] = shares
    return evidence


def proportions(q):
    """All three ports use positive into node, sea end positive away from node."""
    a, gate, bottom, sea = np.asarray(q).T
    total = abs(a) + abs(bottom)
    share = np.divide(
        abs(bottom), total, out=np.full_like(total, np.nan), where=total > 0
    )
    ebb = gate < 0
    flood = gate > 0
    co = ebb & (a > 0) & (bottom > 0)
    split = flood & (a < 0) & (bottom < 0)
    return share, {
        "both_in": co,
        "both_out": split,
        "only_440": ebb & (a > 0) & (bottom <= 0),
        "only_454": ebb & (a <= 0) & (bottom > 0),
        "opposed_ends": gate * sea > 0,
        "ebb": ebb,
        "flood": flood,
    }


def contrast(values, s):
    if not np.any(s):
        return {"n": 0}
    up, low = values[s].T
    return {
        "n": len(low),
        "mean": (low - up).mean(),
        "median": np.median(low - up),
        "diminished": (0.9 * low - 1.1 * up).mean(),
        "enhanced": (1.1 * low - 0.9 * up).mean(),
    }


def compare(share, co, values, margin):
    side = contrast(values, co & (share > 0.5 + margin))
    main = contrast(values, co & (share < 0.5 - margin))
    out = {"454": side, "440": main, "eligible": bool(min(side["n"], main["n"]) >= 60)}
    if out["eligible"]:
        out["difference"] = {
            k: side[k] - main[k] for k in ("mean", "median", "diminished", "enhanced")
        }
    return out


def study(clock, ports, observed):
    share, masks = proportions(ports)
    matched = np.isfinite(observed).all(axis=1)
    evidence = {"total": len(share), "matched": int(matched.sum()), "masks": {}}
    for name, mask in masks.items():
        r = evidence["masks"][name] = {
            "n": int(mask.sum()),
            "mud": contrast(observed, matched & mask),
        }
        source = share[mask & np.isfinite(share)]
        if len(source):
            r["fraction454_p5_p50_p95"] = np.percentile(source, [5, 50, 95]).tolist()
    results = evidence["tests"] = {}
    half = len(share) // 2
    for offset in (-1, 0, 1):
        flow = np.arange(len(share)) + offset
        supported = matched & (flow >= 0) & (flow < len(share))
        flow = flow.clip(0, len(share) - 1)
        for threshold in (0.0, 0.05):
            for name, m in (
                ("all", True),
                ("first", clock < clock[half]),
                ("second", clock >= clock[half]),
            ):
                ok = m & supported & masks["both_in"][flow]
                results[f"{name}_{offset}_{threshold}"] = compare(
                    share[flow], ok, observed, threshold
                )
    return evidence


def paired_run(water, archive, d):
    if d not in replay.DATES:
        raise ValueError("Unregistered water period")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    path = (water if d == "11-19" else water / d) / "network.pickle"
    if replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Unknown water")
    with path.open("rb") as f:
        grid, w, _, _ = pickle.load(f)
    node = grid.node_ids.index(360)
    net = grid.net
    arms = np.flatnonzero((net.up == node) | (net.down == node))
    if sorted(grid.channel_ids[k] for k in arms) != list(ARMS):
        raise ValueError("Unexpected port")
    indexes = [grid.channel_ids.index(c) for c in ARMS]
    if (
        net.down[indexes[0]] != node
        or net.down[indexes[2]] != node
        or net.up[indexes[1]] != node
    ):
        raise ValueError("Expected channel directions changed")
    ticks = oq.clock_of(grid, w)
    active = (ticks > ref["issue"]) & (ticks % 900 == 0)
    times = ticks[active]
    assert np.all(np.diff(times) == 900) and times[-1] == ref["last"]
    data = w.flow[active].astype(float)
    k, h, j = indexes
    signs = np.array([data[:, k, 1], -data[:, h, 0], data[:, j, 1], data[:, h, 1]]).T
    t, values, _, flags = vertical.paired(
        archive, int(times[0]), int(times[-1]), "suspended_sediment"
    )
    paired = np.full((len(times), 2), np.nan)
    select = np.searchsorted(times, t)
    np.testing.assert_array_equal(times[select], t)
    paired[select] = values
    return {
        "driving_sha256": ref["water_sha256"],
        "verification": flags,
        **study(times, signs, paired),
    }


def run(inputs, web, water, archive, backfill):
    if (
        replay.digest(archive) != b.prior.ARCHIVE
        or replay.digest(backfill) != b.check.SNAPSHOT
    ):
        raise ValueError("No verified sediment archive")
    return {
        "geometry": terrain(inputs, web),
        "starts": {
            d: paired_run(water, backfill if d == "11-19" else archive, d)
            for d in replay.DATES
        },
    }


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:6]))
    Path(sys.argv[6]).write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    for cut, r in result["geometry"]["cuts"].items():
        print(
            cut,
            [
                (n, x["cells"], x["submerged"]["upper"], x["footprints"])
                for n, x in r["monitor"].items()
            ],
        )
        print(
            cut,
            [
                (key, *[round(m["conveyance"][key], 3) for m in r["bands"].values()])
                for key in ("only_454", "any_454")
            ],
        )
    for d, x in result["starts"].items():
        print(
            d,
            {key: r["n"] for key, r in x["masks"].items()},
            x["tests"]["all_0_0.0"],
            sum(j["eligible"] for j in x["tests"].values()),
        )
