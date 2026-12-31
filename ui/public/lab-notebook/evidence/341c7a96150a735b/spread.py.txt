"""Stationary dispersive weights on the surveyed Delta channel graph.

Retain one mixing point at the centre of each measured channel. Eliminate
other channel nodes with the Schur complement of the weighted Laplacian.
For each receiver the other stations alone provide boundary conditions.
"""

import math
from collections import defaultdict

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu


def channels(geometry, pools):
    """Two identical half channels in series have the original conductance."""
    blocked = {s["channel"] for s in geometry["gates"] if "channel" in s}
    isolated = {s["pool"] for s in geometry["gates"] if "pool" in s}
    junctions = {e[k] for e in geometry["elements"] for k in ("up", "down")}
    if min(junctions) < 0:
        raise ValueError("expected nonnegative network junction ids")
    alias = {n: n for n in junctions}
    mixed = []
    if pools:
        for pool in geometry["pools"]:
            if pool["id"] in isolated or ":" in pool["id"] or len(pool["nodes"]) < 2:
                continue
            ports = set(pool["nodes"]) & junctions
            if len(ports) < 2:
                continue
            old = {alias[n] for n in ports}
            for n, v in alias.items():
                if v in old:
                    alias[n] = min(old)
            mixed.append(pool["id"])
    graph = []
    seen = set()
    for e in geometry["elements"]:
        cid = e["id"]
        if cid in seen or cid <= 0:
            raise ValueError("bad channel identifier")
        seen.add(cid)
        if cid in blocked or "bottom_m" not in e or "width_m" not in e:
            continue
        depth = -sum(e["bottom_m"]) / 2
        length = e["end_m"] - e["start_m"]
        if min(depth, length, e["dispersion_m"], e["width_m"]) <= 0:
            raise ValueError("nonpositive segment")
        conductance = 2 * e["width_m"] * depth * e["dispersion_m"] / length
        if not math.isfinite(conductance):
            raise ValueError("nonfinite conductance")
        graph.extend([(-cid, alias[e[k]], conductance) for k in ("up", "down")])
    return graph, sorted(mixed)


def harmonic(graph, sites):
    """Map each available site to all accessible first-hit donors."""
    keys = sorted({u for x, y, _ in graph for u in (x, y)})
    loc = {n: i for i, n in enumerate(keys)}
    if len(set(sites.values())) != len(sites):
        raise ValueError("ambiguous boundary")
    result = {site: {} for site in sites}
    if not keys:
        return result
    u, v, w = zip(*graph)
    a = [loc[x] for x in u]
    b = [loc[x] for x in v]
    matrix = coo_matrix(
        ([*w, *w, *(-np.array(w)), *(-np.array(w))], (a + b + a + b, a + b + b + a)),
        shape=(len(keys), len(keys)),
    ).tocsr()
    _, labels = connected_components(matrix, directed=False)
    groups = defaultdict(list)
    for site, cid in sites.items():
        if -cid in loc:
            groups[labels[loc[-cid]]].append((site, loc[-cid]))
    for component, offers in groups.items():
        if len(offers) < 2:
            continue
        boundary = [i for _, i in offers]
        interior = np.setdiff1d(np.flatnonzero(labels == component), boundary)
        reduced = matrix[boundary, :][:, boundary].toarray()
        if len(interior):
            bridge = matrix[interior, :][:, boundary].toarray()
            solve = splu(matrix[interior, :][:, interior].tocsc())
            reduced -= bridge.T @ solve.solve(bridge)
        np.testing.assert_allclose(reduced, reduced.T, atol=1e-9)
        # Zero net flux at receiver r gives c_r = -sum_{j!=r} L_rj c_j/L_rr.
        for i, (site, _) in enumerate(offers):
            row = -reduced[i] / reduced[i, i]
            row[i] = 0.0
            assert np.min(row) > -1e-10 and abs(float(np.sum(row)) - 1.0) < 1e-8
            row = np.where(row > 1.0e-12, row, 0.0)
            row /= row.sum()
            result[site] = {s: float(f) for (s, _), f in zip(offers, row) if f}
            assert (
                site not in result[site]
                and abs(sum(result[site].values()) - 1.0) < 1e-12
            )
    return result


def storage(hours, change, tau=25.0):
    """Exact well-mixed-store response to each piecewise linear change."""
    y = 0.0
    previous = 0.0
    last = 0.0
    result = []
    for hour, value in zip(hours, change, strict=True):
        step = hour - last
        if not 0 < step <= 6 or tau <= 0:
            raise ValueError("missing or reversed time interval")
        fraction = -math.expm1(-step / tau)
        y += (previous - y) * fraction + (value - previous) * (
            1 - tau * fraction / step
        )
        result.append(y)
        last, previous = hour, value
    return np.asarray(result)


def transfer(weights, changes):
    if len(weights) < 2:
        return None
    if min(weights.values()) <= 0 or abs(sum(weights.values()) - 1.0) > 1e-10:
        raise ValueError("bad mixing fractions")
    return sum(f * changes[site] for site, f in weights.items())
