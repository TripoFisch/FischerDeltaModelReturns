"""DWR's Delta as a network for our own solver (fdmr_math::saint_venant, #118).

Read from a finished HYDRO run's tidefile, which holds every input table HYDRO
read, its virtual cross-sections, and what it applied at every step:

- channels: DWR's lengths and Manning's n, with HYDRO's virtual
  cross-sections as HYDRO computes on them (`tidal_network.hydro_grid`,
  #143): a point at each of its computational points (every other virtual
  section), and the virtual section between two points at the middle of
  their reach, where HYDRO integrates the reach;
- pools: DWR's reservoirs, each basin's area against level (RESERVOIR_VOL,
  acres against feet), joined to nodes through openings with DWR's
  coefficients (COEF_IN into the pool, COEF_OUT out of it);
- gates: a gate on a channel end becomes a link between that end, on a node of
  its own, and the node, carrying the flow HYDRO computed through it; a gate
  into a reservoir becomes an opening carrying HYDRO's flow. So gates are
  replayed, not operated: DWR's operating rules are not yet our own (#118);
- forcing: the stage boundary's level, every external flow as HYDRO applied it (after
  its operating rules), each at its node or reservoir, and each kept one by one
  for the tidefile written back (tidefile.py, #120);
- the start: HYDRO's levels and flows at the first step.

Everything is converted to SI at this edge (DSM2 works in feet).
"""

from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

import numpy as np

from fdmr_plugins.tidal_network import (  # noqa: F401
    Network, Points, Run, _blend, _section_at, hydro_grid, points_from, refine, simulate,
)

from .fields import interval_s, tidefile_start

FT = 0.3048
CFS = FT**3
ACRE = 4046.8564224
MIN_BASIN_AREA = 1.0  # m2: a basin's table may start at no area; the solver needs some
BREACH_REACH = 300.0  # m: the sounded water round an opening's node that gives its depth (#121)


def _s(b) -> str:
    return (b.decode() if isinstance(b, bytes) else str(b)).strip()


def read(tidefile: Path, first: int, steps: int) -> tuple[Network, Run]:
    """The network, and a run of `steps` steps from HYDRO's record `first`."""
    import h5py

    with h5py.File(tidefile, "r") as f:
        inp, geo, data = f["hydro/input"], f["hydro/geometry"], f["hydro/data"]
        scal = {_s(r["name"]): _s(r["value"]) for r in inp["scalar"][:]}
        flow_ds = data["channel flow"]
        dt = float(interval_s(flow_ds.attrs["interval"][0]))
        t_first = tidefile_start(flow_ds.attrs["start_time"][0]) + int(first * dt)
        win = slice(first + 1, first + 1 + steps)

        chans = inp["channel"][:]
        ch_ids = [int(c) for c in chans["chan_no"]]
        ch_index = {c: k for k, c in enumerate(ch_ids)}  # the tidefile's channel order
        ends = {c: [int(u), int(d)] for c, u, d in zip(ch_ids, chans["upnode"], chans["downnode"])}

        # Gates on channel ends: the end moves to a node of the gate's own.
        gates = inp["gate"][:]
        gate_links = []  # (name, channel, which end 0/1, the junction node)
        for g in gates:
            if _s(g["from_obj"]).lower() == "channel":
                c, node = int(_s(g["from_identifier"])), int(g["to_node"])
                end = 1 if ends[c][1] == node else 0
                ends[c][end] = ("gate", _s(g["name"]))
                gate_links.append((_s(g["name"]), c, end, node))

        node_ids: list = []
        index: dict = {}

        def node(n) -> int:
            if n not in index:
                index[n] = len(node_ids)
                node_ids.append(n)
            return index[n]

        # Sections at the virtual cross-sections.
        vx = geo["virtual_xsect"][:]
        by: dict = defaultdict(lambda: defaultdict(list))
        for r in vx:
            by[int(r["chan_no"])][int(r["vsecno"])].append((float(r["elevation"]), float(r["width"]), float(r["wet_p"])))
        channels, midpoints = [], []
        for k, (c, length, n) in enumerate(zip(ch_ids, chans["length"], chans["manning"])):
            # The table is keyed by HYDRO's internal channel index (1-based,
            # in the tidefile's channel order), not DWR's channel number.
            secs = []
            for v in sorted(by[k + 1]):
                rows = sorted(by[k + 1][v])
                z, w, p = [], [], []
                for e, wi, pe in rows:
                    if z and e * FT <= z[-1] + 1e-6:
                        continue
                    z.append(e * FT)
                    w.append(max(wi, 0.0) * FT)
                    p.append(max(pe, 0.0) * FT)
                secs.append((z, w, p))
            pts, mid = hydro_grid(secs)
            channels.append((node(ends[c][0]), node(ends[c][1]), float(length) * FT, float(n), pts))
            midpoints.append(mid)

        # Pools: basins, openings, and flows straight in.
        res_names = [_s(x) for x in geo["reservoir_names"][:]]
        vol = inp["reservoir_vol"][:]
        conn = {(_s(r["res_name"]).lower(), int(r["node"])): (float(r["coef_in"]), float(r["coef_out"])) for r in inp["reservoir_connection"][:]}
        rnc = geo["reservoir_node_connect"][:]  # one per column of "reservoir flow"
        res_flow = data["reservoir flow"]
        qext_geo = geo["qext"][:]
        qext = data["inst qext flow"]
        theta = float(scal.get("theta", 0.6))
        params: list = []
        pools = []
        pool_of = {}
        pool_open_cols: list = []  # per pool: (opening index, reservoir flow column, prescribed?)
        for name in res_names:
            rows = sorted((float(r["elev"]), float(r["area"])) for r in vol if _s(r["res_name"]).lower() == name.lower())
            z, a = [], []
            for e, ar in rows:
                if z and e * FT <= z[-1] + 1e-6:
                    continue
                z.append(e * FT)
                a.append(max(ar * ACRE, MIN_BASIN_AREA))
            pool_of[name.lower()] = len(pools)
            pools.append([(z, a), [], -1])
            pool_open_cols.append([])
        for col, r in enumerate(rnc):
            name = _s(r["res_name"]).lower()
            p = pool_of[name]
            n_ext = int(r["ext_node_no"])
            kind = _s(r["connection_type"]).lower()
            k = len(pools[p][1])
            if kind == "gate":
                pools[p][1].append((node(n_ext), 0.0, 0.0, len([x for x in pool_open_cols[p] if x[2]]), []))
                pool_open_cols[p].append((k, col, True))
            else:
                cin, cout = conn[(name, n_ext)]
                pools[p][1].append((node(n_ext), cin * FT * FT, cout * FT * FT, -1, []))
                pool_open_cols[p].append((k, col, False))
        elements_base = len(pools)
        rf = res_flow[win, :].astype(float) * CFS  # HYDRO: positive out of the reservoir
        for p, cols in enumerate(pool_open_cols):
            gate_k = 0
            for _, col, prescribed in cols:
                if prescribed:
                    params.append((p, gate_k, (-rf[:, col]).tolist()))
                    gate_k += 1
        # Each external flow at each record's time (#138). HYDRO adds a flow
        # at a node at the step's new time (hydrolib/netbnd.f90,
        # ApplyBoundaryValues), and one into a reservoir weighted theta at
        # the new time and 1 - theta at the old (hydrolib/reservoirs.f90).
        q_now = qext[first: first + 1 + steps, :].astype(float) * CFS
        q_all = q_now[1:]
        q_weighted = theta * q_now[1:] + (1.0 - theta) * q_now[:-1]
        into_pool = defaultdict(lambda: np.zeros(steps))
        for j, r in enumerate(qext_geo):
            if int(r["attached_obj_type"]) == 3:
                into_pool[_s(r["attach_obj_name"]).lower()] += q_weighted[:, j]
        for name, series in into_pool.items():
            p = pool_of[name]
            k = len([x for x in pool_open_cols[p] if x[2]])
            pools[p][2] = k
            params.append((p, k, series.tolist()))

        # External flows at nodes.
        inflow_by_node = defaultdict(lambda: np.zeros(steps))
        for r in geo["node_flow_connections"][:]:
            if _s(r["flow_type"]).lower() == "qext":
                inflow_by_node[int(r["ext_node_no"])] += q_all[:, int(r["flow_index"]) - 1]
        inflow = [(node(n), s.tolist()) for n, s in inflow_by_node.items()]

        # Gate links: HYDRO's flow through the gated channel end.
        q_end = flow_ds[win, :, :].astype(float) * CFS
        links = []
        gate_names = []
        for name, c, end, junction in gate_links:
            q = q_end[:, ch_index[c], end]
            own, j = node(("gate", name)), node(junction)
            links.append((own, j) if end == 1 else (j, own))
            gate_names.append(name)
            params.append((elements_base + len(links) - 1, 0, q.tolist()))

        # The level HYDRO held at the stage boundary.
        # HYDRO's "channel stage" is the depth above the bed at each end
        # (fields.py, checked 25 Nov 2026): the level is the bed plus it.
        stage_ds = data["channel stage"]
        bottom = geo["channel_bottom"][:].astype(float).T * FT  # (channels, 2)
        z_end = stage_ds[win, :, :].astype(float) * FT + bottom[None, :, :]
        sb = geo["stage_boundaries"][:]
        stage = []
        for b in sb:
            n_ext = int(b[2])
            for c in ch_ids:
                e = 1 if ends[c][1] == n_ext else 0 if ends[c][0] == n_ext else None
                if e is not None:
                    stage.append((node(n_ext), z_end[:, ch_index[c], e].tolist()))
                    break

        # The start: HYDRO's state at record `first`, its level and flow at
        # each computational point (our points); a channel whose points the
        # tidefile does not list starts linear between its ends.
        z0 = stage_ds[first, :, :].astype(float) * FT + bottom
        q0 = flow_ds[first, :, :].astype(float) * CFS
        at_points: dict = defaultdict(list)
        if "hydro_comp_point" in geo and "inst water surface" in data:
            for r in geo["hydro_comp_point"][:]:
                at_points[int(r["channel"]) - 1].append((float(r["distance"]), int(r["comp_index"]) - 1))
            ws0 = data["inst water surface"][first, :].astype(float) * FT
            qp0 = data["inst flow"][first, :].astype(float) * CFS
        nz = np.full(len(node_ids), np.nan)
        chan_init = []
        for k, (up, down, _, _, secs) in enumerate(channels):
            m = len(secs)
            pts = [i for _, i in sorted(at_points.get(k, []))]
            if len(pts) == m:
                zs, qs = ws0[pts], qp0[pts]
            else:
                f_ = np.linspace(0.0, 1.0, m)
                zs = z0[k, 0] + f_ * (z0[k, 1] - z0[k, 0])
                qs = q0[k, 0] + f_ * (q0[k, 1] - q0[k, 0])
            nz[up], nz[down] = zs[0], zs[-1]
            chan_init.append((zs.tolist(), qs.tolist()))
        for i in np.where(np.isnan(nz))[0]:
            nz[i] = np.nanmean(nz)  # a node joined only to pools: start level from its neighbours
        rh0 = data["reservoir height"][first, :].astype(float) * FT
        rf0 = res_flow[first, :].astype(float) * CFS
        el_init = []
        for p, cols in enumerate(pool_open_cols):
            u = [float(rh0[p])] + [0.0] * len(cols)
            for k, col, _ in cols:
                u[1 + k] = float(-rf0[col])
            el_init.append(u)
        for _, c, end, _ in gate_links:
            el_init.append([float(q0[ch_index[c], end])])
        truth_pool = data["reservoir height"][win, :].astype(float) * FT

    columns = [[col for _, col, _ in cols] for cols in pool_open_cols]
    net = Network(len(node_ids), channels, [tuple(p) for p in pools], links, node_ids, ch_ids, res_names, gate_names,
                  pool_columns=columns, midpoints=midpoints)
    run = Run(
        t_first, dt, steps, theta, stage, inflow, params,
        (nz.tolist(), chan_init, el_init), q_end, z_end, truth_pool, q_now, [_s(r["name"]).lower() for r in qext_geo],
        pool_qext_theta=theta,
    )
    return net, run


def add_facing(net: Network, geometry: dict, pool_water: dict) -> list:
    """Give each pool opening the channel ends facing it (#115), from the
    published network geometry (its channels' lines, by DWR's channel number)
    and each pool's mapped water (pool_water.json): the opening's direction
    is from its node to the middle of the pool's water within 1.5 km of it,
    and each channel's arriving direction is its line's last (or first)
    stretch toward the node. Openings of pools without mapped water are left
    as they are. Returns what it set: (pool, node, channel, end, cosine)."""

    kx, ky = 87_700.0, 111_000.0  # m per degree at 38 N
    lines = {e["id"]: (e, line) for e, line in zip(geometry["elements"], geometry["lines"])}
    where = {n["id"]: (n["lon"], n["lat"]) for n in geometry["nodes"]}
    index = {c: k for k, c in enumerate(net.channel_ids)}
    set_ = []
    for p, (name, pool) in enumerate(zip(net.pool_names, net.pools)):
        pts = [tuple(x) for x in pool_water.get(name, {}).get("points", [])]
        if not pts:
            continue
        for o, (node_i, cin, cout, prm, _) in enumerate(pool[1]):
            ext = net.node_ids[node_i]
            if prm >= 0 or ext not in where:
                continue
            at = where[ext]
            near = [q for q in pts if math.hypot((q[0] - at[0]) * kx, (q[1] - at[1]) * ky) < 1500.0]
            if not near:
                continue
            tx = sum(q[0] for q in near) / len(near)
            ty = sum(q[1] for q in near) / len(near)
            nx, ny = (tx - at[0]) * kx, (ty - at[1]) * ky
            nn = math.hypot(nx, ny)
            facing = []
            for cid, (e, line) in lines.items():
                if cid not in index or len(line) < 2 or ext not in (e["up"], e["down"]):
                    continue
                end = 1 if e["down"] == ext else 0
                a, b = (line[-2], line[-1]) if end == 1 else (line[1], line[0])
                vx, vy = (b[0] - a[0]) * kx, (b[1] - a[1]) * ky
                vn = math.hypot(vx, vy)
                if vn == 0 or nn == 0:
                    continue
                cos = (vx * nx + vy * ny) / (vn * nn)
                if cos > 0:
                    facing.append((index[cid], end, round(cos, 3)))
                    set_.append((name, ext, cid, end, round(cos, 3)))
            pool[1][o] = (node_i, cin, cout, prm, facing)
    return set_


def use_flooded(net: Network, run: Run, name: str, geometry: dict, pool_water: dict, dx: float = 100.0,
                bathymetry: dict | None = None, wind: tuple | None = None, vegetation: tuple | None = None) -> list:
    """Put a 2D flooded-area block (fdmr_plugins.flooded) in place of DWR's
    reservoir `name`: its water from the mapped water, its beds from measured
    soundings where `bathymetry` (tools/validation/solver/bathymetry.py) is
    given, else from DWR's own area against level, a breach at each of the
    reservoir's openings, as wide as DWR's coefficient over the basin's mean
    depth, Manning's n the mean of DWR's channels at its breaches. Optional:
    `wind`, the wind east and north at 10 m (m/s), one value per step of the
    run (fdmr_plugins.flooded.wind_series); `vegetation`, a mapped cover
    (tools/validation/solver/vegetation.py) and its type, (cover, (name,
    drag per unit depth at full cover, 1/m)). Returns what was assumed."""
    from fdmr_plugins import flooded

    p = net.pool_names.index(name)
    (levels, areas), openings, _ = net.pools[p]
    if any(o[3] >= 0 for o in openings):
        raise ValueError(f"{name} has a gated opening: not yet a flooded block")
    if bathymetry:
        # The water is where it was sounded: the bins tile it, so a cell is
        # wet if a bin's centre lies in it (the mapped water's outline would
        # widen it by the reach).
        nx, ny, lon0, lat0, wet = flooded.water_cells([(b[0], b[1]) for b in bathymetry["bins"]], dx, reach=0)
    else:
        nx, ny, lon0, lat0, wet = flooded.water_cells([tuple(x) for x in pool_water[name]["points"]], dx)
    if bathymetry:
        bed, filled = flooded.beds_from_soundings(nx, ny, dx, lon0, lat0, wet, bathymetry["bins"])
        bed_note = (f"{name}: beds from {bathymetry['source']} ({bathymetry['soundings']} soundings, "
                    f"{bathymetry['bin_m']:g} m bins); {filled} unsounded cells take their nearest sounded cell's")
    else:
        bed = flooded.beds_from_hypsometry(nx, ny, dx, wet, levels, areas)
        bed_note = f"{name}: beds laid out from DWR's area against level, deepest farthest from shore"
    # The basin's mean depth at a typical level, from DWR's table: volume over area at 0.5 m.
    z_mid = 0.5
    vol = sum(0.5 * (areas[k] + areas[k + 1]) * (min(levels[k + 1], z_mid) - levels[k])
              for k in range(len(levels) - 1) if levels[k] < z_mid)
    area_mid = next((areas[k] for k in range(len(levels)) if levels[k] >= z_mid), areas[-1])
    depth = max(vol / area_mid, 0.5)
    depth_note = f"a mean depth of {depth:.1f} m (DWR's table at {z_mid:g} m)"
    where = {n["id"]: (n["lon"], n["lat"]) for n in geometry["nodes"]}
    local = {}
    if bathymetry:
        # Measured depths at the same level: the sounded water's mean, and each
        # opening's own, the sounded water within BREACH_REACH of its node.
        wet_bins = [(b[0], b[1], z_mid - b[2]) for b in bathymetry["bins"] if b[2] < z_mid]
        depth = max(sum(d for *_, d in wet_bins) / len(wet_bins), 0.5)
        for node_i, *_ in openings:
            lon, lat = where[net.node_ids[node_i]]
            near = [d for x, y, d in wet_bins if math.hypot((x - lon) * flooded.KX, (y - lat) * flooded.KY) <= BREACH_REACH]
            if near:
                local[node_i] = max(sum(near) / len(near), 0.5)
        depth_note = (f"the sounded depth at {z_mid:g} m within {BREACH_REACH:g} m of each opening "
                      f"({', '.join(f'{local[o[0]]:.1f}' if o[0] in local else '-' for o in openings)} m; else the survey's mean, {depth:.1f} m)")
    ops = []
    for node_i, cin, cout, _, _ in openings:
        lon, lat = where[net.node_ids[node_i]]
        ops.append((node_i, lon, lat, max(cin, cout) / local.get(node_i, depth)))
    br = flooded.breaches(nx, ny, dx, lon0, lat0, wet, ops)
    at = {node_i for node_i, *_ in openings}
    ns = [c[3] for c in net.channels if c[0] in at or c[1] in at]
    n = sum(ns) / len(ns) if ns else 0.03
    block = flooded.Block(nx, ny, dx, bed, [n] * (nx * ny), br, lon0, lat0, [
        bed_note,
        f"{name}: breaches {', '.join(str(len(f)) for _, f in br)} cells wide ({dx:g} m cells), from DWR's coefficients over {depth_note}",
        f"{name}: Manning's n {n:.3f}, DWR's channels at its breaches",
    ])
    if vegetation:
        mapped, (kind, drag) = vegetation
        cover, unmapped = flooded.cover_from_bins(nx, ny, dx, lon0, lat0, wet, mapped["bins"])
        block.kind = [0 if w else -1 for w in wet]
        block.cover = cover
        block.vegetation = [(kind, drag)]
        wet_cover = [c for c, w in zip(cover, wet) if w]
        block.assumptions.append(
            f"{name}: {kind} cover from {mapped['source']} ({mapped['bin_m']:g} m bins), mean {sum(wet_cover) / len(wet_cover):.2f} "
            f"over the water; {unmapped} wet cells unmapped, taken bare; drag {drag:g} 1/m at full cover")
    # Out of the pools: its element goes, the elements after it move up.
    net.pools.pop(p)
    net.pool_names.pop(p)
    if net.pool_columns:
        net.pool_columns.pop(p)
    nz, chans, els = run.initial
    level = els.pop(p)[0]
    run.params = [(e - (e > p), k, s) for e, k, s in run.params if e != p]
    els.append([level])
    if wind:
        # The block's parameters 0 and 1 are the wind east and north, step by step.
        e = len(net.pools) + len(net.links) + len(net.flooded)
        run.params += [(e, 0, list(wind[0])), (e, 1, list(wind[1]))]
        net.flooded.append(block.spec((0, 1)))
    else:
        net.flooded.append(block.spec())
    net.flooded_names.append(name)
    if run.truth_pool is not None:
        run.truth_pool = np.delete(run.truth_pool, p, axis=1)
    wet_n = sum(1 for b in bed if b == b)
    return block.assumptions + [f"{name}: {wet_n} wet cells, {wet_n * dx * dx / 1e6:.2f} km2 (DWR's table: {max(areas) / 1e6:.2f} km2)"]
