"""Topological certificates, directions and measured storage support."""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from face import controls, div
from graph import Frame, WetGraph, moments
from native import read, require, utc

from audit import save


def tarjan(g):
    """Iterative DFS. The common exterior is the root. Parallel links are separate."""
    n = g.count
    adj = [[] for _ in range(n + 1)]
    for e, (a, b) in enumerate(zip(g.owners, g.neighbors, strict=True)):
        if b < 0:
            b = n
        adj[a].append((b, e))
        adj[b].append((a, e))
    order = [n]
    start = np.full(n + 1, -1)
    low = np.full(n + 1, -1)
    start[n] = low[n] = 0
    stack = [(n, -1, iter(adj[n]))]
    bridges = {}
    while stack:
        a, e, items = stack[-1]
        try:
            b, k = next(items)
        except StopIteration:
            stack.pop()
            if e >= 0:
                parent = stack[-1][0]
                low[parent] = min(low[parent], low[a])
                if low[a] > start[parent]:
                    bridges[e] = (start[a], len(order))
            continue
        if k == e:
            continue
        if start[b] >= 0:
            low[a] = min(low[a], start[b])
        else:
            low[b] = start[b] = len(order)
            order.append(b)
            stack.append((b, k, iter(adj[b])))
    require(len(order) == n + 1, "detached wet section")
    return np.array(order), bridges


def bridge_flow(g):
    p, n, _, _, _, _ = controls(g.case)
    df = p * (g.inflow.up - 1) - n * (g.inflow.down - 1)
    # Use actual edge components, since one network channel can enter several cells.
    z = g.case.normal
    h = g.case.depth
    cut = np.where(z[:, :, 0] * z[:, :, 1] < 0, div(z[:, :, 0], z[:, :, 0] - z[:, :, 1]), 0.0)
    positive = negative = 0.0
    for a, b in ((np.zeros_like(cut), cut), (cut, np.ones_like(cut))):
        for point in (-1 / np.sqrt(3), 1 / np.sqrt(3)):
            t = 0.5 * ((1 - point) * a + (1 + point) * b)
            u = (1 - t) * z[:, :, 0] + t * z[:, :, 1]
            area = 0.5 * (b - a) * ((1 - t) * h[:, :, 0] + t * h[:, :, 1]) * g.case.length
            positive += np.maximum(u, 0) * area
            negative += np.maximum(-u, 0) * area
    change = positive * (g.inflow.up[:, g.case.ids] - 1) - negative * (
        g.inflow.down[:, g.case.ids] - 1
    )
    require(np.max(abs(change.sum(1) - df.sum(1))) < 1.0e-8, "orientation")
    return change


def series(block, edge):
    g = block.grid
    a = block.nodes[edge]
    state = g.state[:, :, a]
    quality = g.quality[:, :, a]
    nx, ny = block.nx[edge], block.ny[edge]
    vx, vy = state[:, 0], state[:, 1]
    return Frame(
        np.full(len(state), block.L[edge]),
        np.full(len(state), block.ds[edge]),
        state[:, 2] + g.mesh.depth[a],
        nx * vx + ny * vy,
        ny * vx - nx * vy,
        quality[:, 0],
        quality[:, 1],
    )


@dataclass
class Cut:
    edge: int
    cells: np.ndarray
    incidence: int
    active: np.ndarray
    forcing: np.ndarray
    water: object
    sign: np.ndarray
    phase: np.ndarray


def inventory(g):
    order, bridges = tarjan(g)
    dq = bridge_flow(g)
    branches = {}
    for k, (i, j) in bridges.items():
        members = order[i:j]
        active = np.isin(g.inlet.owner, members)
        if not active.any():
            continue
        incidence = np.asarray(g.B[members].sum(0))[0]
        require(
            abs(incidence[k]) == 1 and np.count_nonzero(incidence) == 1, "not an isolated volume"
        )
        require(k < len(g.parts[0].L), "new cross-boundary gate requires separate study")
        forced = incidence[k] * dq[:, active].sum(1)
        x = moments(series(g.parts[0], k), g.cap[:, None])
        actual = x.net + forced
        slip = (x.net * actual < 0) & (x.q.min(1) == 0)
        phase = np.zeros(len(actual), bool)
        phase[1:-1] = (
            (x.net[2:] * x.net[:-2] < 0)
            & (actual[2:] * actual[:-2] < 0)
            & (x.net[2:] * actual[2:] > 0)
            & (x.net[:-2] * actual[:-2] > 0)
        )
        branches[k] = Cut(int(k), members, int(incidence[k]), active, forced, x, slip, phase)
    return len(bridges), branches


def check_storage(g, geometry, cut, i):
    selected = set(cut.cells.tolist())
    tri = g.bay.mesh.tri
    members = np.unique(tri[cut.cells])
    need = cut.incidence * (cut.forcing[i] + cut.water.net[i]) * 3600.0
    units = []
    for basin in geometry["storage"]:
        k = basin["node"]
        if k not in members:
            continue
        span = np.flatnonzero((tri == k).any(1))
        included = all(j in selected for j in span)
        at = g.bay.state[i - 1 : i + 2, 2, k]
        v = np.interp(at, basin["levels"], basin["volumes"])
        area = np.interp(at[1], basin["levels"], np.gradient(basin["volumes"], basin["levels"]))
        advance = float(v[2] - v[1])
        units.append(
            {
                "name": basin["name"],
                "node": k,
                "inside": bool(included),
                "area_m2": float(area),
                "hourly_swing_m3": advance,
                "available": bool(
                    included and area > 0 and advance * need > 0 and abs(advance) >= abs(need)
                ),
            }
        )
    return units


def summarize(g, geometry):
    count, cuts = inventory(g)
    events = []
    for k, c in cuts.items():
        i, j = g.parts[0].nodes[k]
        x = c.water
        for h in np.flatnonzero(c.sign):
            volume = float(c.incidence * (x.net[h] + c.forcing[h]) * 3600)
            basins = check_storage(g, geometry, c, h)
            events.append(
                {
                    "edge": int(k),
                    "at": int(h),
                    "utc": utc(g.case.clock[h]),
                    "triangles": len(c.cells),
                    "channels": sorted({g.case.labels[k] for k in g.case.ids[c.active]}),
                    "lon": float(0.5 * (geometry["lon"][i] + geometry["lon"][j])),
                    "lat": float(0.5 * (geometry["lat"][i] + geometry["lat"][j])),
                    "area_m2": float(x.area[h]),
                    "edge_length_m": float(g.parts[0].L[k]),
                    "old_m3_s": float(x.net[h] * c.incidence),
                    "needed_m3_s": float(c.forcing[h] * c.incidence),
                    "physical_m3_s": volume / 3600,
                    "one_hour_storage_m3": volume,
                    "phase_supported": bool(c.phase[h]),
                    "storage_support": basins,
                }
            )
    return {
        "all_bridges": count,
        "active_bridges": len(cuts),
        "sign_conflicts": len(events),
        "hours": len({r["at"] for r in events}),
        "near_slack": sum(r["phase_supported"] for r in events),
        "volume_supported": sum(any(d["available"] for d in r["storage_support"]) for r in events),
        "events": sorted(events, key=lambda x: (x["at"], x["edge"])),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    save(a.output, summarize(WetGraph(a.source), read(a.source / "geometry/bay.json")))
