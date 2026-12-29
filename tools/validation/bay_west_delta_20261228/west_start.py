"""Opt-in Sturgeon research restart. Never opens measurements or writes outputs.

Pass fresh, unadjusted transport at issue, the water and the preceding 25
hours of means and available observations. Do not call on an adjusted block.
The adapter below contains the region-specific identities. Transport and the
mixed-pool rule have no channel-specific coefficients.
"""

import json
from copy import deepcopy
from pathlib import Path

import numpy as np
from fdmr_plugins.transport import salt_restart
from pool_start import apply as retain

from envelope import envelope, estimate


def sample_in_arm(g, point):
    name, k, x = point
    if name != "Sacramento R at Emmaton":
        return point
    geom = json.loads(Path(__file__).with_name("locations.json").read_bytes())["495"]
    if (
        g.channel_ids[k] != 495
        or g.node_ids[g.net.up[k]] != geom["up"]
        or g.node_ids[g.net.down[k]] != geom["down"]
        or x != g.net.length[k]
    ):
        raise ValueError("check gauge location on changed network")
    return name, k, float(g.net.length[k] * geom["from_up"] / geom["axis_length"])


def parallel(g, block, station):
    out = deepcopy(station)
    if 275 not in out["channels"] or not {215, 260}.isdisjoint(out["channels"]):
        raise ValueError("unexpected original Dutch Slough domain")
    net = g.net
    for ch, a, b in [(275, 223, 45), (215, 223, 76), (260, 76, 45)]:
        j = g.channel_ids.index(ch)
        if (g.node_ids[net.up[j]], g.node_ids[net.down[j]]) != (a, b) or not np.all(
            block.v[net.first[j] : net.last[j] + 1] > 0
        ):
            raise ValueError("incomplete parallel connection")
    out["channels"].extend([215, 260])
    return out


def initialize(cfg, g, water, tr, issue, times, history, available, readings):
    """Apply one adjustment to measured reaches and one to the lagoon."""
    if (
        not np.array_equal(times, g.t0 + g.dt * np.arange(issue - 300, issue + 1))
        or g.dt != 300
        or issue < 300
        or readings.shape != (301, len(available))
        or history.shape != (301, len(g.channel_ids))
    ):
        raise ValueError("expected 25 hours of aligned history ending at issue")
    entries = {s["site"]: s for s in cfg["salt_start"]}
    east = [entries[k] for k in ("OH4", "VCU")]
    west = [parallel(g, tr, entries["DSJ"]), entries["FAL"]]
    inputs = {}
    local = []
    for s in east + west:
        j = g.channel_ids.index(s["channel"])
        (idx,) = [i for i, r in enumerate(available) if r[1] == j]
        inputs[s["site"]] = [
            (int(t), float(y))
            for t, y in zip(times, readings[:, idx], strict=True)
            if np.isfinite(y)
        ]
        if s["site"] in ("DSJ", "FAL"):
            local.append(estimate(times, readings[:, idx], history[:, j]))
    (idx,) = [
        i for i, s in enumerate(available) if s[0] == "Holland Cut near Bethel Island"
    ]
    local.append(estimate(times, readings[:, idx], history[:, available[idx][1]]))

    before = tr.mass()
    added = tr.added
    river = salt_restart.initialize(
        g, tr, times, history, east, inputs, split=cfg["salt_split"]
    )
    prior = tr.c.copy()
    route = salt_restart.initialize(g, tr, times, history, west, inputs)
    stored = retain(g, water, tr, issue, "franks_tract", tr.c - prior, 90000)
    p = g.pool_names.index("franks_tract")
    pool_before = float(tr.cp[p])
    target = envelope(pool_before, local)
    increment = (target - pool_before) * float(water.pool_volume[issue, p])
    tr.cp[p] = target
    tr.added += increment
    mismatch = tr.mass() - before - (tr.added - added)
    if abs(mismatch) > 1e-10 * before:
        raise ValueError("unaccounted restart inventory")
    return {
        "river": river,
        "western": route,
        "retained": stored,
        "bound": increment,
        "meters": local,
        "pool_before": pool_before,
        "pool_after": target,
        "mismatch": mismatch,
    }
