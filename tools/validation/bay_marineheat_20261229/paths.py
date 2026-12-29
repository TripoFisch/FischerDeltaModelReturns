"""Minimum tidal-excursion cost on the real, rotating, inlet-connected mesh."""

import itertools
from contextlib import chdir

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from moorings import CREEK, PIERS, known, lock, save
from moorings import heat_geometry as coast

AMPLITUDE = 0.6
PERIOD = 12.420601
OMEGA = 2 * np.pi / (3600 * PERIOD)
X = 544200.0
LAT = (37.78, 37.847)
GRID = ("original", "sleeve", "full")
POINTS = known("geometry")["grids"]


def target(mesh, grid, station):
    signal = POINTS[grid]["fields"]["hydraulic"]["sites"][station]
    if not signal["zero_wet"]:
        return None
    index = signal["contains"]
    nodes = mesh.tri[index]
    marker = np.array(signal["utm_m"])
    vertices = np.column_stack(coast.PROJ.transform(mesh.lon[nodes], mesh.lat[nodes]))
    mat = np.column_stack((vertices - marker, np.ones(3)))
    w = np.linalg.inv(mat)[2]
    assert w.min() >= -1.0e-9 and abs(w.sum() - 1.0) < 1.0e-9
    assert abs(mesh.depth[nodes] @ w - signal["inside_depth_m"]) < 1.0e-6
    return nodes, w


def segment(delta, velocity):
    length = np.linalg.norm(delta, axis=1)
    assert np.all(length > 0.0)
    projection = np.einsum("ij,ij->i", delta / length[:, None], velocity)
    norm = np.linalg.norm(velocity, axis=1)
    amp = abs(projection)
    assert (amp <= norm + 1.0e-10).all()
    along = np.divide(
        length * OMEGA / 2, amp, out=np.full_like(length, np.inf), where=amp > 1.0e-10
    )
    broad = np.divide(
        length * OMEGA / 2, norm, out=np.full_like(length, np.inf), where=norm > 1.0e-10
    )
    return {"length": length, "projected": along, "upper_speed": broad}, projection


def route(mesh, grid):
    with chdir(coast.RIMS):
        wave = coast.history.pressure.NativeWave(mesh[0], mesh[1])
        result = wave.solve(OMEGA)
    m = mesh[0]
    n = len(m.x)
    center = target(m, grid, "9414290")
    assert center is not None
    scale = AMPLITUDE / abs(result.eta[center[0]] @ center[1])
    values = result.nodal * scale
    xy = np.column_stack((m.x, m.y))
    e = np.unique(np.sort(coast.history.mesh.edges_of(wave.tri), axis=1), axis=0)
    e = e[(m.depth[e] >= 0.1).all(1)]
    a, b = e.T
    x, _ = coast.PROJ.transform(m.lon, m.lat)
    ix = (np.minimum(x[a], x[b]) < X) & (np.maximum(x[a], x[b]) >= X)
    ix &= (m.lat[e].min(axis=1) > LAT[0]) & (m.lat[e].max(axis=1) < LAT[1])
    gate = np.flatnonzero(ix)
    assert len(gate) > 1
    delta = xy[b] - xy[a]
    distance, angle = segment(delta, 0.5 * (values[b] + values[a]))
    fraction = (X - x[a[gate]]) / (x[b[gate]] - x[a[gate]])
    assert min(fraction) >= 0 and max(fraction) <= 1
    access = target(m, grid, "9414750")
    assert access is not None
    for site in CREEK:
        assert target(m, grid, site) is None
    out = {
        "nodes": n,
        "amplitude_m": AMPLITUDE,
        "gate_edges": len(gate),
        "sea_m": float(scale),
        "pressure": result.budget,
        "paths": {s: {"supported": False} for s in CREEK},
    }
    edges = {(int(i), int(j)): k for k, (i, j) in enumerate(e)}
    for metric, weights in distance.items():
        # A partial cost for the two ends of every intersected edge starts
        # the path at the Gate instead of approximating the Gate by a node.
        starters = np.full(n, np.inf)
        np.minimum.at(starters, a[gate], weights[gate] * fraction)
        np.minimum.at(starters, b[gate], weights[gate] * (1 - fraction))
        launch = np.flatnonzero(np.isfinite(starters))
        rows = np.r_[a, np.full(len(launch), n)]
        cols = np.r_[b, launch]
        data = np.r_[weights, starters[launch]]
        graph = coo_matrix((data, (rows, cols)), shape=(n + 1, n + 1)).tocsr()
        cost, prev = dijkstra(
            graph, directed=False, indices=n, return_predecessors=True
        )
        for site in PIERS:
            nodes, w = target(m, grid, site)
            point = w @ xy[nodes]
            vel = w @ values[nodes]
            last, projected = segment(point - xy[nodes], 0.5 * (values[nodes] + vel))
            end = cost[nodes] + last[metric]
            j = int(end.argmin())
            assert np.isfinite(end[j])
            path = [int(nodes[j])]
            while path[-1] != n:
                assert len(path) <= n
                v = int(prev[path[-1]])
                assert v >= 0
                path.append(v)
            chain = path[-2::-1]
            assert len(chain) >= 1
            edge_ids = [
                edges[tuple(sorted((i, k)))] for i, k in itertools.pairwise(chain)
            ]
            directions = [
                sign if i < k else -sign
                for i, k, sign in zip(chain, chain[1:], angle[edge_ids])
            ]
            directions.append(projected[j])
            travel = distance["length"][edge_ids].sum() + last["length"][j]
            via = chain[0]
            contact = np.flatnonzero((a[gate] == via) | (b[gate] == via))
            ratio = np.where(
                a[gate[contact]] == via, fraction[contact], 1 - fraction[contact]
            )
            pick = int(np.argmin(ratio * weights[gate[contact]]))
            entry = gate[contact[pick]]
            subtotal = distance["length"][entry] * ratio[pick]
            travel += subtotal
            assert (
                abs(
                    weights[edge_ids].sum()
                    + last[metric][j]
                    + ratio[pick] * weights[entry]
                    - end[j]
                )
                < 1.0e-6
            )
            summary = {
                "cost": float(end[j]),
                "length_m": float(travel),
                "nodes": chain,
                "inlet_edge": e[entry].tolist(),
                "inlet_length_m": float(subtotal),
                "source_lonlat": [float(m.lon[via]), float(m.lat[via])],
                "start_speed_ms": float(np.linalg.norm(values[via])),
                "receiver_speed_ms": float(np.linalg.norm(vel)),
                "minimum_along_ms": float(min(abs(q) for q in directions)),
                "phase_coherence": float(
                    abs(np.sum(directions)) / max(1.0e-15, np.sum(np.abs(directions)))
                ),
            }
            if metric != "length":
                summary["weight"] = {
                    str(h): float(np.exp(-end[j] * AMPLITUDE / h))
                    for h in (0.30, 0.60, 0.90)
                }
            row = out["paths"].setdefault(site, {"supported": True})
            row[metric] = summary
    for site in PIERS:
        r = out["paths"][site]
        assert r["length"]["cost"] <= r["projected"]["length_m"] + 1.0e-6
        assert r["upper_speed"]["cost"] <= r["projected"]["cost"] + 1.0e-6
    print(
        grid,
        len(gate),
        [
            (
                s,
                out["paths"][s]["projected"]["cost"],
                out["paths"][s]["projected"]["length_m"],
            )
            for s in PIERS
        ],
        flush=True,
    )
    return out


def main():
    output = {
        "identity": lock("excursion"),
        "period_h": PERIOD,
        "x_utm": X,
        "lat": list(LAT),
        "grids": {},
    }
    for name in GRID:
        with chdir(coast.RIMS):
            m, edges, _ = coast.active_mesh(name)
        output["grids"][name] = route((m, edges), name)
    save("excursion", output)


if __name__ == "__main__":
    main()
