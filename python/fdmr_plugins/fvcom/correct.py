"""Making a 2D field carry a given net outflow (specification 7.4).

Where a mesh meets a channel network, the two must agree on how much water
leaves on net, or parcels pile up or thin out at the join. A tidal model's net
flow there can be set by how it treats its own boundary rather than by the
river: a model whose upstream edge is an open tidal boundary can draw water
inland on net where the river pushes it out (one region's case is recorded in
its bay.toml).

Each hour, the depth-weighted potential solve carries the crossing discharge
residuals to the open sea. Sources are spread over each crossing's wet area.
The triangle gradients give interior currents. Their nodal averages lose the
normal velocity at boundary faces, so recover that velocity at the boundary
from the prescribed edge fluxes, including the sea's FEM reactions and zero
added flow through land. The same added velocity is used for every depth view.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from .mesh import Coarse

class _PotentialFlow:
    """Geometry of a linear finite-element potential solve with an open sea."""

    def __init__(self, c, sea):
        self.tri = tri = c.tri
        self.n = len(c.x)
        a, b, d = tri.T
        x, y = np.asarray(c.x, dtype=float), np.asarray(c.y, dtype=float)
        oriented = (x[b] - x[a]) * (y[d] - y[a]) - (x[d] - x[a]) * (y[b] - y[a])
        if np.any(oriented == 0):
            raise ValueError("degenerate triangle in current correction")
        self.area = np.abs(oriented) / 2
        gx = np.stack([y[b] - y[d], y[d] - y[a], y[a] - y[b]], axis=1) / oriented[:, None]
        gy = np.stack([x[d] - x[b], x[a] - x[d], x[b] - x[a]], axis=1) / oriented[:, None]
        self.gradient = np.stack((gx, gy), axis=2)
        self.stiffness = self.area[:, None, None] * (self.gradient @ self.gradient.transpose(0, 2, 1))
        self.rows = np.repeat(tri, 3, axis=1).ravel()
        self.cols = np.tile(tri, (1, 3)).ravel()
        self.node_area = np.bincount(tri.ravel(), np.repeat(self.area, 3), minlength=self.n)
        self.sea = np.asarray(sea, dtype=int)
        self.xy = np.stack((x, y), axis=1)

    def _wet_elements(self, depth):
        """Integrate positive depth over the wet polygon within each triangle.

        With two wet vertices the only resolved potential difference is along
        their edge. Extend its linear profile across the wet part of the cell.
        A cell with one wet vertex connects no pair of potential unknowns.
        """
        levels = depth[self.tri]
        wet = levels > 0
        count = wet.sum(axis=1)
        gradient = self.gradient.copy()
        gradient[count < 3] = 0
        area = np.where(count == 3, self.area, 0.)
        volume = area * levels.mean(axis=1)
        rows = np.flatnonzero(count == 2)
        i, j = np.nonzero(wet[rows])[1].reshape(-1, 2).T
        a, b = levels[rows, i], levels[rows, j]
        d = -levels[rows, 3 - i - j]  # depth deficit at the dry vertex
        # Split the wet quadrilateral along a diagonal. The subtriangle
        # touching both wet nodes has mean depth (a+b)/3, the other b/3.
        first = a / (a + d)
        second = (d / (a + d)) * (b / (b + d))
        area[rows] = self.area[rows] * (first + second)
        volume[rows] = self.area[rows] * (first * (a + b) + second * b) / 3
        side = self.xy[self.tri[rows, j]] - self.xy[self.tri[rows, i]]
        along = side / (side * side).sum(axis=1)[:, None]
        gradient[rows, i] = -along
        gradient[rows, j] = along
        return gradient, area, volume[:, None, None] * (gradient @ gradient.transpose(0, 2, 1))

    def solve(self, depth, join, inflow):
        """Return projected velocities and FEM discharge reactions at sea nodes."""
        uv, reaction, _ = self.solve_with_pressure(depth, join, inflow)
        return uv, reaction

    def solve_with_pressure(self, depth, join, inflow):
        """Keep the solved potential when building a historical pressure basis."""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        from scipy.sparse.linalg import spsolve

        wet = depth > 0
        shares = wet[join].astype(float)
        shares /= np.maximum(shares.sum(axis=1, keepdims=True), 1.)
        rhs = np.bincount(join.ravel(), (shares * inflow[:, None]).ravel(), minlength=self.n)
        gradient, area, node_area = self.gradient, self.area, self.node_area
        if wet.all():
            element_k = self.stiffness * depth[self.tri].mean(axis=1)[:, None, None]
        else:
            gradient, area, element_k = self._wet_elements(depth)
            node_area = np.bincount(self.tri.ravel(), np.repeat(area, 3), minlength=self.n)
        k = coo_matrix((element_k.ravel(), (self.rows, self.cols)), shape=(self.n, self.n)).tocsr()
        # Explicit zero entries for dry triangles must not connect the wet graph.
        k.eliminate_zeros()
        _, component = connected_components(k, directed=False)
        open_faces = self.sea[depth[self.sea].mean(axis=1) > 0]
        fixed = np.unique(open_faces)
        fixed = fixed[wet[fixed]]
        drains = np.isin(component, component[fixed])
        if np.any((shares * np.abs(inflow[:, None]) > 0) & ~drains[join]):
            raise ValueError("a forced crossing has no wet path to the open sea")
        free = np.setdiff1d(np.flatnonzero(wet & drains), fixed)
        phi = np.zeros(self.n)
        if len(free):
            phi[free] = spsolve(k[free][:, free].tocsc(), rhs[free])
        if not np.isfinite(phi).all():
            raise ValueError("a potential-flow component has no open sea")
        velocity = -np.einsum("ti,tij->tj", phi[self.tri], gradient)
        uv = self.nodal_velocity(velocity, area, node_area)
        uv[:, ~wet] = 0
        return uv, rhs - k @ phi, phi

    def nodal_velocity(self, velocity, area, node_area):
        """Project triangle velocities to nodes by contributing water area."""
        return np.stack([np.bincount(self.tri.ravel(), np.repeat(v * area, 3), minlength=self.n)
                         for v in velocity.T]) / np.where(node_area > 0, node_area, 1)


def unit_outflow(c: Coarse, join: Sequence[Sequence[int]], sea: Sequence[Sequence[int]]) -> tuple[np.ndarray, np.ndarray]:
    """Unconstrained nodal projection of a 1 m³/s steady element solution."""
    join = np.asarray(join, dtype=int)
    a, b = join.T
    area = np.hypot(c.x[a] - c.x[b], c.y[a] - c.y[b]) * np.maximum((c.depth[a] + c.depth[b]) / 2, 0.)
    if area.sum() == 0:
        raise ValueError("dry crossing cannot carry unit outflow")
    uv, _ = _PotentialFlow(c, sea).solve(c.depth, join, area / area.sum())
    return uv[0].astype(np.float32), uv[1].astype(np.float32)


class _BoundaryTrace:
    """Recover nodal velocities with the prescribed edge-mean normal speeds.

    Averaging triangle gradients to nodes loses the Neumann boundary condition.
    Restore it by the minimum squared change of boundary-node velocities,
    leaving each interior node at the physical potential-flow solution.
    """

    def __init__(self, coarse, join, sea):
        from scipy.sparse import coo_matrix
        from scipy.sparse.linalg import factorized

        from .flux import edge_normals
        from .mesh import boundary_edges

        self.edges = boundary_edges(coarse.tri)
        index = {tuple(ab): i for i, ab in enumerate(self.edges)}
        self.join = np.array([index[tuple(sorted(ab))] for ab in join], dtype=int)
        self.sea = np.array([index[tuple(sorted(ab))] for ab in sea], dtype=int)
        if not len(self.sea) or np.intersect1d(self.join, self.sea).size:
            raise ValueError("correction requires distinct join and open sea edges")
        normals = edge_normals(coarse, self.edges)[:, 2:]
        self.length = np.linalg.norm(normals, axis=1)
        a, b = self.edges.T
        n = len(coarse.x)
        cols = np.column_stack((a, b, n + a, n + b)).ravel()
        rows = np.repeat(np.arange(len(a)), 4)
        vals = np.repeat(0.5 * normals / self.length[:, None], 2, axis=1).ravel()
        self.normal = coo_matrix((vals, (rows, cols)), shape=(len(a), 2 * n)).tocsr()
        self.solve = factorized((self.normal @ self.normal.T).tocsc())

    def recover(self, uv, area, join_inflow, sea_reaction, wet_nodes):
        # Each Dirichlet node's reaction is its discharge to sea. Divide
        # across its wet open faces in proportion to their water sections.
        a, b = self.edges[self.sea].T
        wet = area[self.sea]
        at_node = np.bincount(np.r_[a, b], np.tile(wet, 2), minlength=uv.shape[1])
        sea_nodes = np.unique(self.edges[self.sea])
        if np.any((at_node[sea_nodes] == 0) & (np.abs(sea_reaction[sea_nodes]) > 1e-8)):
            raise ValueError("nonzero discharge through a dry open sea")
        share = np.divide(sea_reaction, at_node, out=np.zeros_like(sea_reaction), where=at_node > 0)
        want = np.zeros(len(area))
        want[self.sea] = share[a] + share[b]
        want[self.join] = np.divide(-join_inflow, area[self.join], out=np.zeros_like(join_inflow), where=area[self.join] > 0)
        velocity = uv.ravel()
        if wet_nodes.all():
            velocity += self.normal.T @ self.solve(want - self.normal @ velocity)
        else:
            # A partially wet edge can take its normal correction only at
            # the wet end. Dry faces have zero flux for any normal velocity.
            from scipy.sparse.linalg import lsmr

            dofs = np.tile(wet_nodes, 2)
            normal = self.normal[area > 0][:, dofs]
            residual = want[area > 0] - normal @ velocity[dofs]
            if np.any(residual):
                velocity[dofs] += lsmr(normal, residual, atol=1e-12, btol=1e-12)[0]
        if not np.allclose((self.normal @ velocity)[area > 0], want[area > 0], rtol=1e-7, atol=1e-8):
            raise ValueError("could not reconstruct the boundary-normal velocity")
        return uv


def water_distances(c: Coarse, sources: Sequence[int]) -> np.ndarray:
    """Distance (m) from each source node to every node, travelling along the
    mesh's edges: through water, never across land. Shape (sources, nodes)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra

    e = np.concatenate([c.tri[:, [0, 1]], c.tri[:, [1, 2]], c.tri[:, [2, 0]]])
    e = np.unique(np.sort(e, axis=1), axis=0)
    w = np.hypot(c.x[e[:, 0]] - c.x[e[:, 1]], c.y[e[:, 0]] - c.y[e[:, 1]])
    n = len(c.x)
    g = coo_matrix((np.concatenate([w, w]), (np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]))), shape=(n, n)).tocsr()
    return dijkstra(g, indices=list(sources))


def spread(dist: np.ndarray, misfit: np.ndarray, near_m: float = 1000.0) -> np.ndarray:
    """A correction at every node from misfits (measured less modelled) at
    stations: inverse-distance-squared weights by distance through the water
    (`water_distances`), so each station speaks for the water nearest it and
    a station across land counts for little. `near_m` softens the weight
    within a station's own reach. A station whose misfit is NaN is left out.
    Shape: (nodes,)."""
    ok = np.isfinite(misfit)
    if not ok.any():
        return np.zeros(dist.shape[1])
    w = 1.0 / (dist[ok] + near_m) ** 2  # zero where a node is not reached
    s = w.sum(axis=0)
    return np.where(s > 0, (w * misfit[ok][:, None]).sum(axis=0) / np.where(s > 0, s, 1.0), 0.0)


def running_mean(x: np.ndarray, w: int) -> np.ndarray:
    """Running mean over w samples. Within half a window of either end, where
    a full window does not fit, the nearest full-window value is held: a mean
    over a fragment of a tide is no mean."""
    x = np.asarray(x, dtype=float)
    w = max(1, int(w))
    if len(x) <= w:
        return np.full(len(x), x.mean() if len(x) else 0.0)
    m = np.convolve(x, np.ones(w) / w, mode="same")
    half = w // 2
    m[:half] = m[half]
    m[len(m) - half:] = m[len(m) - half - 1]
    return m


def tidal_mean(x: np.ndarray, per_hour: float, edges: str = "held") -> np.ndarray:
    """The subtidal part of a series sampled `per_hour` times an hour: Godin's
    filter, running means over 24, 24 and 25 hours in turn, which takes out the
    diurnal and semidiurnal tides far more cleanly than one long running mean
    (Godin 1972, ref:godin1972, *The Analysis of Tides*, University of Toronto Press).
    The engine's own (fdmr_math::signal::godin, through fdmr_py), so the
    published net flows and the browser's agree (#70).

    Within 36.5 hours of either end (fdmr_py.godin_edge) a full tidal window
    does not fit, and the nearest full-window value is held. With
    `edges="missing"` those values are NaN instead: for any series compared or
    published as a tidal mean (#71). A missing value inside the series makes
    only the windows it falls in missing."""
    import fdmr_py

    m = np.asarray(fdmr_py.godin(np.asarray(x, dtype=float).tolist(), float(per_hour)), dtype=float)
    if edges == "missing":
        e = min(int(fdmr_py.godin_edge(float(per_hour))), len(m))
        m[:e] = np.nan
        m[len(m) - e:] = np.nan
    elif edges != "held":
        raise ValueError(f"edges must be 'held' or 'missing', not {edges!r}")
    return m


def match_crossings(coarse, join_edges: list[list[int]], open_edges: list[list[int]], cxy: np.ndarray, data: dict,
                    ts: np.ndarray, td: np.ndarray, Q: np.ndarray, seg: np.ndarray | None = None) -> dict:
    """Every hour's currents with flows added so that the mesh's flow through
    the join by each crossing is the network's flow in that channel there
    (moved here from the runner's Bay step, issue #58; specification 7.4).

    `join_edges`: the mesh's edges at the join; each counts toward the
    nearest crossing in `cxy` (mesh x, y), or toward the crossing `seg` gives it. The added flow uses the hour's wet cross-sections,
    with boundary-normal velocities recovered after projection. `data` maps each
    hour in `ts` to its fields {u, v, level}; `td`, `Q`: the network's flow
    at each crossing (m3/s, Delta to Bay positive), interpolated to the hours.

    Returns {data (corrected), seg (each edge's crossing), active (the
    crossings that have edges), noaa, target, after (flows by crossing,
    m3/s), added_speed (m/s, the largest current added), compare (a function
    of two flow series giving their net and tidal statistics)}."""
    from .flux import edge_flux, edge_normals

    e = join_edges
    en = edge_normals(coarse, e)
    mid = np.array([[(coarse.x[a] + coarse.x[b]) / 2, (coarse.y[a] + coarse.y[b]) / 2] for a, b in e])
    if seg is None:
        seg = np.array([int(np.argmin(np.hypot(*(cxy - m).T))) for m in mid])
    active = sorted(set(seg.tolist()))
    for s in np.setdiff1d(np.arange(Q.shape[1]), active):
        if np.any(np.interp(ts, td, Q[:, s]) != 0):
            raise ValueError(f"crossing {s} has nonzero flow and no handoff edge")
    if not active:
        raise ValueError("no active handoff edges")
    e = np.asarray(e, dtype=int)
    potential = _PotentialFlow(coarse, open_edges)
    trace = _BoundaryTrace(coarse, e, open_edges)
    boundary_a, boundary_b = trace.edges.T
    group = np.searchsorted(active, seg)
    data = dict(data)
    target = np.stack([np.interp(ts, td, Q[:, s]) for s in active], axis=1)  # Delta to Bay positive

    def by_crossing(flux_out: np.ndarray) -> np.ndarray:
        return np.array([-flux_out[seg == s].sum() for s in active])

    noaa = np.zeros((len(ts), len(active)))
    added_speed = 0.0
    for i, tt in enumerate(ts):
        d = dict(data[tt])
        lev = d["level"]
        noaa[i] = by_crossing(edge_flux(coarse, en, d["u"], d["v"], lev))
        depth = np.asarray(coarse.depth, dtype=float) + lev
        area = trace.length * np.maximum((depth[boundary_a] + depth[boundary_b]) / 2, 0)
        wet = area[trace.join]
        total = np.bincount(group, wet, minlength=len(active))
        residual = target[i] - noaa[i]
        if np.any((total == 0) & (residual != 0)):
            raise ValueError(f"nonzero discharge at dry crossing at {tt}")
        inflow = wet * np.divide(residual, total, out=np.zeros_like(residual), where=total > 0)[group]
        uv, sea_reaction = potential.solve(depth, e, inflow)
        du, dv = trace.recover(uv, area, inflow, sea_reaction, depth > 0)
        added_speed = max(added_speed, float(np.hypot(du, dv).max()))
        d["u"] = (d["u"] + du).astype(np.float32)
        d["v"] = (d["v"] + dv).astype(np.float32)
        if "u_views" in d:  # the same added flow in every view (#111): it is depth-uniform
            d["u_views"] = (d["u_views"] + du[None, :]).astype(np.float32)
            d["v_views"] = (d["v_views"] + dv[None, :]).astype(np.float32)
        data[tt] = d
    after = np.array([by_crossing(edge_flux(coarse, en, data[tt]["u"], data[tt]["v"], data[tt]["level"])) for tt in ts])
    if not np.allclose(after, target, rtol=2e-6, atol=0.01):
        raise ValueError("published nodal velocity misses the crossing flow budget")
    # Away from the record's ends, where the tidal filter holds its edge values.
    inner = slice(72, len(ts) - 72) if len(ts) > 200 else slice(None)

    def compare(a: np.ndarray, b: np.ndarray) -> dict:
        na, nb = tidal_mean(a, 1.0), tidal_mean(b, 1.0)
        ta, tb = (a - na)[inner], (b - nb)[inner]
        big = (np.abs(a) > 0.1 * max(float(np.abs(b).max()), 1.0))[inner]
        opposite = float(np.mean(np.sign(a[inner][big]) != np.sign(b[inner][big]))) if big.any() else 0.0
        return {"noaa_net": round(float(na[inner].mean()), 1), "dsm2_net": round(float(nb[inner].mean()), 1),
                "noaa_tidal": round(float(ta.std()), 1), "dsm2_tidal": round(float(tb.std()), 1),
                "tidal_correlation": round(float(np.corrcoef(ta, tb)[0, 1]), 3) if ta.std() > 0 and tb.std() > 0 else None,
                "opposite_share": round(opposite, 3)}

    return {"data": data, "seg": seg, "active": active, "noaa": noaa, "target": target, "after": after,
            "added_speed": added_speed, "compare": compare}


def station_correction(data: dict, have: list, days: list[int], field: str, nodes: list[int], dist: np.ndarray,
                       sts: list[dict], meas: np.ndarray) -> tuple[dict, dict]:
    """One field corrected by the stations' measured misfit (moved here from
    the runner's Bay step, issue #58): each day, at each station, the
    measured daily mean (`meas` [station, day]) less the model's at the
    station's node; spread over the mesh along the water (`spread`, `dist`);
    moved smoothly from day to day, and past the last measured day held at
    each station's mean misfit over its last three. Stations marked
    `check_only` steer nothing. Returns the hours and the field's summary:
    per station the mean misfit before, and the mean miss left when the
    station itself is left out."""
    from datetime import datetime, timezone

    from ..layers import keep_above

    DAY = 86_400
    summary: dict = {}
    model = np.full(meas.shape, np.nan)
    for j, d in enumerate(days):
        sel = [tt for tt in have if d <= tt < d + DAY]
        if len(sel) >= 18:
            model[:, j] = np.mean([data[tt][field][nodes] for tt in sel], axis=0)
    mis = meas - model
    last = np.array([np.nanmean(r[np.isfinite(r)][-3:]) if np.isfinite(r).any() else np.nan for r in mis])
    measured_to = max((j for j in range(len(days)) if np.isfinite(mis[:, j]).any()), default=-1)
    # Stations marked `check_only` (shore and harbour sensors that do not
    # stand for the open water at their node) steer nothing: the correction
    # is made from the others, and their miss after it is an independent check.
    steer = np.array([not st.get("check_only", False) for st in sts], dtype=bool)
    corr = np.array([spread(dist[steer], (mis[:, j] if j <= measured_to else last)[steer]) for j in range(len(days))])
    # Day by day, a station's misfit after the correction made without it.
    loo = {}
    for i, st in enumerate(sts):
        others = steer & (np.arange(len(sts)) != i)
        res = [mis[i, j] - spread(dist[others][:, [nodes[i]]], mis[others, j])[0] for j in range(len(days)) if np.isfinite(mis[i, j])]
        before = mis[i][np.isfinite(mis[i])]
        if len(before):
            loo[st["site"]] = {"name": st["name"], "days": len(before), "misfit": round(float(before.mean()), 2),
                               "left_out": round(float(np.mean(np.abs(res))), 2), **({"check_only": True} if not steer[i] else {})}
    centre = np.array(days) + DAY // 2
    for tt in have:
        p = np.interp(tt, centre, np.arange(len(days)))
        j = int(np.floor(p))
        f = p - j
        c = corr[j] if f == 0 or j + 1 >= len(days) else corr[j] * (1 - f) + corr[j + 1] * f
        v = data[tt][field] + c
        data[tt] = {**data[tt], field: (np.maximum(v, 0.0) if field == "salinity" else v).astype(np.float32)}
        # The same correction in every layer (issue #122): the stations
        # correct how salty or warm the water is, not its stratification, so
        # the layers keep NOAA's differences between them and their depth
        # mean stays the corrected field. Where the shift would take a layer's
        # salinity below zero, the stratification is reduced just enough
        # (fdmr_plugins.layers.keep_above).
        lk = f"{field}_layers"
        if lk in data[tt] and "layer_bounds" in data[tt]:
            vl = data[tt][lk] + c[None, :]
            if field == "salinity":
                vl = keep_above(vl, data[tt]["layer_bounds"], data[tt][field])
            data[tt] = {**data[tt], lk: vl.astype(np.float32)}
    summary[field] = {"stations": loo, "measured_to": (datetime.fromtimestamp(days[measured_to], timezone.utc).strftime("%Y-%m-%d") if measured_to >= 0 else None)}
    return data, summary[field]


def seam(data: dict, coarse, nodes: list[int], series: dict, seam_m: float) -> dict:
    """The mesh's water quality made to meet the network's at the join, hour by
    hour (moved here from the runner's Bay step, issue #58): at each
    crossing's nearest node (`nodes`) the mesh takes the network's value in
    that channel (`series`: field -> (times, values[time, crossing])), and the
    difference fades out along the water over `seam_m` (weight
    (1 - d/seam_m)^2, the crossings' shares summed and kept to at most 1).
    Returns, per field, the mean step across each crossing before and after.

    Where an hour holds the field in layers too (`<field>_layers`, with the
    hour's `layer_bounds`), each layer meets the network the same way. The
    network is depth-averaged (one layer), so its value is first remapped to
    the mesh's layers (fdmr_plugins.layers: the well-mixed profile, the same
    value in each); the layers' depth mean then stays the depth-averaged
    field's."""
    from ..layers import SINGLE, keep_above, remap

    w = np.clip(1.0 - water_distances(coarse, nodes) / seam_m, 0.0, 1.0) ** 2  # (crossings, nodes)
    scale = np.maximum(w.sum(axis=0), 1.0)
    out = {}
    for field, (tq, vq) in series.items():
        have = [tt for tt in sorted(data) if field in data[tt]]
        if not have:
            continue
        before, after = [], []
        for tt in have:
            m = data[tt][field].astype(float)
            net_v = np.array([np.interp(tt, tq, vq[:, k]) for k in range(len(nodes))])
            step = net_v - m[nodes]
            ok = np.isfinite(step)
            before.append(np.where(ok, np.abs(step), np.nan))
            m = m + (w[ok] * step[ok][:, None]).sum(axis=0) / scale
            if field == "salinity":
                m = np.maximum(m, 0.0)
            data[tt] = {**data[tt], field: m.astype(np.float32)}
            after.append(np.where(ok, np.abs(net_v - m[nodes]), np.nan))
            lk = f"{field}_layers"
            if lk in data[tt] and "layer_bounds" in data[tt]:
                ml = data[tt][lk].astype(float)
                net_l = remap(net_v[None, ok], SINGLE, data[tt]["layer_bounds"])  # (layers, crossings with a value)
                step_l = net_l - ml[:, np.asarray(nodes)[ok]]
                ml = ml + (step_l @ w[ok]) / scale[None, :]
                if field == "salinity":
                    ml = keep_above(ml, data[tt]["layer_bounds"], m)
                data[tt] = {**data[tt], lk: ml.astype(np.float32)}
        b, a = np.nanmean(before, axis=0), np.nanmean(after, axis=0)
        out[field] = {"step_before": [None if not np.isfinite(x) else round(float(x), 2) for x in b],
                      "step_after": [None if not np.isfinite(x) else round(float(x), 2) for x in a]}
    return out


def vector_skill(wr: np.ndarray, wm: np.ndarray) -> dict:
    """Measured (`wr`) against modelled (`wm`) currents, as complex numbers
    u + iv: the pairs, both mean speeds, the RMS of the vector difference, and
    the complex correlation (Kundu 1976, ref:kundu1976): its magnitude (0 to
    1) and the angle the model's currents turn from the measured, degrees
    anticlockwise."""
    rho = np.mean(np.conj(wr) * wm) / np.sqrt(np.mean(np.abs(wr) ** 2) * np.mean(np.abs(wm) ** 2))
    return {
        "pairs": len(wr),
        "radar_mean_speed": round(float(np.mean(np.abs(wr))), 3), "mesh_mean_speed": round(float(np.mean(np.abs(wm))), 3),
        "rms_difference": round(float(np.sqrt(np.mean(np.abs(wr - wm) ** 2))), 3),
        "correlation": round(float(np.abs(rho)), 3), "veering_deg": round(float(np.degrees(np.angle(rho))), 1),
    }

