"""Withhold a pair of stations, infer a thermal field and restart physical transport."""

import json
import sys
from pathlib import Path

import numpy as np
from memory import GROUPS, RHO_CP, SITES, pass_water, read_case, snapshot, stores
from scipy.sparse import csr_matrix, diags
from scipy.sparse.csgraph import connected_components, shortest_path
from scipy.sparse.linalg import spsolve

HISTORY = 25 * 3600
FOLDS = tuple(zip(*GROUPS, strict=True))
MODES = ("D", "E", "F")


def connections(net, w, index):
    """Absolute exchange in the 25 h ending at issue. Record i is the interval ending at i."""
    n = len(net.up)
    p = net.pools
    span = int(HISTORY / w.dt)
    assert span * w.dt == HISTORY and index >= span
    before = slice(index + 1 - span, index + 1)
    q = np.mean(np.abs(w.flow[before]), axis=0, dtype=float)
    r = np.mean(np.abs(w.opening_flow[before]), axis=0, dtype=float)
    assert q.shape == (n, 2) and r.shape == (len(net.openings),)
    pools, nodes = np.asarray(net.openings, dtype=int).reshape((-1, 2)).T
    rows = np.r_[np.arange(n), np.arange(n), n + pools]
    cols = n + p + np.r_[net.up, net.down, nodes].astype(int)
    weights = np.r_[q[:, 0], q[:, 1], r]
    size = n + p + net.nodes
    if not np.isfinite(weights).all() or cols.min() < n + p:
        raise ValueError("Invalid hydraulic edges")
    matrix = csr_matrix((weights, (rows, cols)), shape=(size, size))
    matrix.eliminate_zeros()
    return matrix + matrix.T


def infer(adj, volumes, anchors, mode):
    """Solve only components touching donors. Values at unconnected stations are zero."""
    indices = np.array([x for x, _, _ in anchors], int)
    values = np.array([y for _, y, _ in anchors])
    sides = np.array([z for _, _, z in anchors])
    if len(set(indices)) != len(anchors) or len(anchors) < 2:
        raise ValueError("Need distinct donors")
    if mode not in (*MODES, "nearest"):
        raise ValueError("Unknown mode")
    field = np.zeros(adj.shape[0])
    _, labels = connected_components(adj, directed=False)
    support = np.isin(labels, labels[indices])
    if mode == "nearest":
        # Two thermometer votes per target. Split a tie at the second distance fairly.
        dist = shortest_path(adj, directed=False, unweighted=True, indices=indices)
        second = np.partition(dist, 1, axis=0)[1]
        available = np.isfinite(second)
        near = (dist < second) & available
        ties = (dist == second) & available
        remainder = (2.0 - near.sum(axis=0)) / np.maximum(1, ties.sum(axis=0))
        field = 0.5 * (values @ (near + remainder * ties))
    elif mode == "F":
        # Compare nearest-side averages, taking ties between sides exactly once.
        dist = shortest_path(adj, directed=False, unweighted=True, indices=indices)
        count = np.zeros_like(field)
        for side in (0, 1):
            keep = sides == side
            if np.count_nonzero(keep) < 2:
                continue
            nearest = support & (dist[keep].min(axis=0) == dist.min(axis=0))
            field[nearest] += values[keep].mean()
            count[nearest] += 1
        field /= np.maximum(count, 1)
    else:
        unknown = support.copy()
        unknown[indices] = False
        field[indices] = values
        if np.any(unknown):
            degree = np.asarray(adj.sum(axis=1)).ravel()
            if mode == "E":
                degree[: len(volumes)] += volumes / HISTORY
            laplacian = (diags(degree) - adj).tocsr()
            block = laplacian[unknown][:, unknown]
            rhs = (adj @ field)[unknown]
            field[unknown] = spsolve(block, rhs)
            residual = np.max(abs(block @ field[unknown] - rhs))
            if residual > 1e-8 * max(1.0, np.max(abs(rhs))):
                raise ValueError("Unresolved thermal field")
    if not np.isfinite(field).all() or np.max(abs(field)) > np.max(abs(values)) + 1e-7:
        raise ValueError("Thermal interpolation out of bounds")
    return field[: len(volumes)]


def anchors_for(sites, donors, targets):
    return [
        (sites[s], donors[s]["difference"], side)
        for side, group in enumerate(GROUPS)
        for s in group
        if s not in targets and "difference" in donors[s]
    ]


def adjust(net, control, adj, donors, mode):
    if len(donors) < 2:
        return None, {"skipped": "too few donors"}
    v = np.r_[np.bincount(net.channel_of, control.v), control.vp]
    assert len(v) == len(net.up) + net.pools
    increments = infer(adj, v, donors, mode)
    state = snapshot(control)
    state.c += np.where(state.v > 0, increments[net.channel_of], 0.0)
    state.cp += np.where(state.vp > 0, increments[len(net.up) :], 0.0)
    energy = float(v @ increments)
    maximum = float(np.max(abs(increments)))
    info = {
        "peak": maximum,
        "donors": len(donors),
        "affected": int(np.count_nonzero((v > 0) & (increments != 0))),
    }
    if maximum > 3 or any(
        not np.isfinite(c).all() or np.any((v > 0) & ((c < -2) | (c > 45))) for c, v in stores(state)
    ):
        return None, dict(**info, skipped="safety limit")
    err = abs(state.mass() - control.mass() - energy) / max(1.0, abs(control.mass()))
    assert err < 1e-12
    return state, dict(**info, adjustment_J=energy * RHO_CP, relative_update_error=err)


def run(work, root, key):
    case = read_case(work, key)
    ref, cache, cfg, data, grid, w, _geo, clock = case
    meta = json.loads((root / (key + ".json")).read_bytes())
    assert meta["water"] == cache and meta["control_hash"] == ref["heat_sha256"]
    assert meta["issue"] == data["issue"] and meta["end"] == clock[-1]
    sites = meta["stations"]
    assert sites == {s["site"]: grid.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    ix = int(np.searchsorted(clock, meta["issue"]))
    net = grid.net
    adj = connections(net, w, ix)
    _, control, warm = pass_water(case, 1, ix)
    assert warm == meta["budgets"]["warm"]
    with np.load(root / (key + ".npz"), allow_pickle=False) as saved:
        assert saved["sites"].tolist() == list(SITES) and np.array_equal(saved["times"], clock[ix + 3 :: 3])
        forecasts = {mode: saved["base"].copy() for mode in ("base", *MODES)}
    meta["groups"] = {}
    meta["graph"] = {
        "size": adj.shape[0],
        "edges": adj.nnz // 2,
        "components": connected_components(adj, directed=False)[0],
    }
    meta["budgets"] = {"warm": warm, "base": meta["budgets"]["base"]}
    for i, targets in enumerate(FOLDS):
        sources = [s for s in SITES if s not in targets]
        anchors = anchors_for(sites, meta["donors"], targets)
        assert not {sites[t] for t in targets}.intersection(a[0] for a in anchors)
        entry = meta["groups"][str(i)] = {"targets": targets, "sources": sources, "modes": {}}
        for mode in MODES:
            updated, details = adjust(net, control, adj, anchors, mode)
            entry["modes"][mode] = details
            print(key, mode, i, details, flush=True)
            if updated is None:
                continue
            branch, _, budget = pass_water(case, ix, len(clock) - 1, updated)
            meta["budgets"][mode + str(i)] = budget
            for s in targets:
                forecasts[mode][:, SITES.index(s)] = branch[1:, sites[s]]
    out = root / "graph"
    np.savez(out / (key + ".npz"), times=clock[ix + 3 :: 3], sites=SITES, **forecasts)
    (out / (key + ".json")).write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")
    print(key, "finished", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
