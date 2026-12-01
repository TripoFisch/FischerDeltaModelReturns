"""DWR's QUAL inputs and a DSM2 tidefile, translated for our own transport
block (`fdmr_plugins.transport`, #124): a driver, as `driver` is for flow.

The water comes from a tidefile in DSM2's format, HYDRO's or one written
from our own solver (`tidefile.from_solver`), read as QUAL reads it
(ref:dsm2, hdf_tidefile/hdf5_read.f90; `tidefile` lists what each record
holds):

- each channel: its ends' flows over each 5-minute interval ("channel
  flow"), and its water at each record, its mean area ("channel avg area")
  times its length;
- each reservoir: its water from its level ("reservoir height") by DWR's
  area table, integrated as HYDRO integrates it (`study.table_volume`), and
  each connection's flow over the interval ("reservoir flow", positive out);
- every flow from outside over the interval ("qext flow"), at its node or
  reservoir.

What the water carries comes from QUAL's own study file (qual_ec.inp), read
with DWR's input system as the flow driver reads HYDRO's (`driver.read`):
NODE_CONCENTRATION and RESERVOIR_CONCENTRATION give the concentration of
each named inflow (a flow from outside with none carries none, as in QUAL),
and of the water entering at a level boundary; each series is taken at each
record's time as DSM2 takes it (`operate.series_on_steps`). The run starts at
QUAL's start (run_start_date) with QUAL's starting concentration
(init_conc). Feet become metres here.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from fdmr_plugins.transport import CELL_LENGTH, Network, Transport, Water

from . import driver, operate, study
from .fields import interval_s, tidefile_start
from .network import ACRE, CFS, FT, _s

NODE, RESERVOIR = 2, 3  # geometry/qext attached_obj_type
CHUNK = 2016  # records read at a time (a week of 5-minute records)


@dataclass
class Grid:
    """A tidefile's network for the transport block, with the names to read it by."""

    net: Network
    node_ids: list  # DWR's node numbers, in the block's order
    channel_ids: list
    pool_names: list
    qext_names: list
    qext_at: np.ndarray  # per external flow, the node or pool index it joins
    qext_pool: np.ndarray  # per external flow, True where it joins a pool
    vol_tables: list  # per pool, its RESERVOIR_VOL rows (ft, acres)
    lengths_ft: np.ndarray
    t0: int  # UTC time of the tidefile's record 0
    dt: int


def grid(tidefile: Path, cell_length: float = CELL_LENGTH) -> Grid:
    import h5py

    with h5py.File(tidefile, "r") as f:
        inp, geo, data = f["hydro/input"], f["hydro/geometry"], f["hydro/data"]
        ch = inp["channel"][:]
        ids: list = []
        index: dict = {}

        def node(n: int) -> int:
            if n not in index:
                index[n] = len(ids)
                ids.append(n)
            return index[n]

        up = [node(int(u)) for u in ch["upnode"]]
        down = [node(int(d)) for d in ch["downnode"]]
        pools = [_s(x).lower() for x in geo["reservoir_names"][:]]
        openings = [(pools.index(_s(r["res_name"]).lower()), node(int(r["ext_node_no"]))) for r in geo["reservoir_node_connect"][:]]
        stage = [node(int(r["ext_node_no"])) for r in geo["stage_boundaries"][:]]
        q = geo["qext"][:]
        names = [_s(r["name"]).lower() for r in q]
        is_pool = np.array([int(r["attached_obj_type"]) == RESERVOIR for r in q])
        at = np.array([pools.index(_s(r["attach_obj_name"]).lower()) if p else node(int(_s(r["attach_obj_name"])))
                       for r, p in zip(q, is_pool)], dtype=int)
        vol = inp["reservoir_vol"][:]
        tables = [sorted((float(r["elev"]), float(r["area"])) for r in vol if _s(r["res_name"]).lower() == p) for p in pools]
        ds = data["channel flow"]
        t0, dt = tidefile_start(ds.attrs["start_time"][0]), int(interval_s(ds.attrs["interval"][0]))
    net = Network(len(ids), up, down, ch["length"].astype(float) * FT, ch["dispersion"].astype(float) * FT, len(pools),
                  openings, stage, cell_length)
    return Grid(net, ids, [int(c) for c in ch["chan_no"]], pools, names, at, is_pool, tables,
                ch["length"].astype(float), t0, dt)


def pool_volume(tables: list, levels_ft: np.ndarray) -> np.ndarray:
    """Each pool's water, m3, at its level, by its area table as HYDRO integrates it."""
    return np.array([study.table_volume(t, float(z)) * ACRE * FT for t, z in zip(tables, levels_ft)])


@dataclass
class Sources:
    """What the inflows carry, at each record's time."""

    conc: dict  # external flow name -> concentration at each record
    boundary: dict  # node index -> concentration at each record
    names: list  # the QUAL rows read, for the record


def sources(qual_main: Path, g: Grid, times: np.ndarray, tool, variable: str = "ec") -> Sources:
    """The concentrations QUAL's study gives its inflows and level boundaries."""
    inputs = driver.read(qual_main)
    conc, boundary, names = {}, {}, []
    for key in ("NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION"):
        for r in inputs.rows(key):
            if r["VARIABLE"].lower() != variable:
                continue
            v = operate.series_on_steps((r["NAME"].lower(), r["FILLIN"].lower(), inputs.path(r["FILE"]), r["PATH"]), times, tool)
            name = r["NAME"].lower()
            if name in g.qext_names:
                conc[name] = np.asarray(v, dtype=float)
            elif key == "NODE_CONCENTRATION" and int(r["NODE_NO"]) in g.node_ids:
                n = g.node_ids.index(int(r["NODE_NO"]))
                if n in g.net.boundary_nodes:
                    boundary[n] = np.asarray(v, dtype=float)
            names.append(name)
    return Sources(conc, boundary, names)


def qual_start(qual_main: Path) -> tuple[int, float]:
    """QUAL's start (UTC; DSM2's dates are Pacific Standard Time) and
    starting concentration, from its study file."""
    from datetime import datetime, timezone

    from .dss import PST

    inputs = driver.read(qual_main)
    day = datetime.strptime(inputs.scalar("run_start_date"), "%d%b%Y").replace(tzinfo=timezone.utc)
    hhmm = inputs.scalar("run_start_time", "0000")
    t = int(day.timestamp()) + PST + 3600 * int(hhmm[:2]) + 60 * int(hhmm[2:])
    return t, float(inputs.scalar("init_conc", "0"))


def land_units(g: Grid) -> list[tuple[int, int, list[int]]]:
    """DWR's land units at nodes (island water use, managed wetlands): per
    node with a drain, (node index, the drain's flow column, the columns of
    what the unit takes: its diversion and seepage). DWR names them
    dicu_drain_N, dicu_div_N and dicu_seep_N."""
    col = {n: j for j, n in enumerate(g.qext_names)}
    out = []
    for j, n in enumerate(g.qext_names):
        if n.startswith("dicu_drain_") and not g.qext_pool[j]:
            unit = n[len("dicu_drain_"):]
            takes = [col[k] for k in (f"dicu_div_{unit}", f"dicu_seep_{unit}") if k in col and not g.qext_pool[col[k]]]
            if takes:
                out.append((int(g.qext_at[j]), j, takes))
    return out


def drain_names(g: Grid) -> list[str]:
    """The land drains `run` records with `drains`, in its order."""
    return [n for n in g.qext_names if n.startswith("dicu_drain_")]


def run(tidefile: Path, src: Sources, g: Grid, first: int, last: int, stations: list, conc0: float = 0.0,
        scheme: str = "tvd-van-leer", every: int = 3, progress=None, land: str = "prescribed",
        stores: dict[int, float] | None = None, drains: list | None = None,
        sources: dict[int, float] | None = None, store_start: dict[int, float] | None = None):
    """Carry the substance from record `first` to `last`, sampling each
    station every `every` records (15 minutes) at the record's time.
    Stations: (name, channel index, distance m) or (name, "pool", pool index).
    `land`: what the land's drains return (fdmr_plugins.transport.land):
    "prescribed", DWR's series, "salt-balance", or "soil-store" with `stores`,
    each land unit's root-zone store in m3 by the DSM2 node it drains to
    (`fdmr_plugins.transport.land.load_units`; a unit with none keeps its
    given series), and with "+" the land's own salt sources (#191,
    `fdmr_plugins.transport.land.parse_law`), whose rates by node are
    `sources` (`load_sources`, in concentration x m3/s); `store_start`, a
    soil store's concentration to start from by node (a pass before's
    `land_store_end`; the given drain's salinity where none). `drains`, a list: each sample's concentration in every
    land drain (`drain_names`), appended as the stations' are. Returns (record numbers
    sampled, (samples, stations) concentrations, the block, a mass check)."""
    import h5py

    from fdmr_plugins.transport.land import SaltBalance, SoilStore, parse_law

    land, own = parse_law(land)
    if own and sources is None:
        raise ValueError("the land's own salt needs each land unit's sources (fdmr_plugins.transport.land.load_sources)")
    if land == "soil-store" and not stores:
        raise ValueError("the soil-store law needs each land unit's store (the region's land.toml and land_units.json)")
    net = g.net
    units = land_units(g) if land != "prescribed" else []
    if land == "soil-store":
        number = {j: g.qext_names[j][len("dicu_drain_"):] for _, j, _ in units}
        units = [u for u in units if number[u[1]].isdigit() and stores.get(int(number[u[1]]), 0.0) > 0]
        add = np.array([(sources or {}).get(int(number[u[1]]), 0.0) for u in units]) if own else None
        c0 = (np.array([(store_start or {}).get(int(number[u[1]]), np.nan) for u in units])
              if store_start else None)
        law = SoilStore(np.array([stores[int(number[u[1]])] for u in units]), float(g.dt), add, c0) if units else None
    else:
        law = SaltBalance(len(units), float(g.dt)) if units else None
    u_node = np.array([u[0] for u in units], dtype=int)
    u_drain = np.array([u[1] for u in units], dtype=int)
    nq = len(g.qext_names)
    take = np.zeros((len(units), nq))  # each unit's diversion and seepage columns
    for k_u, (_, _, t) in enumerate(units):
        take[k_u, t] = 1.0
    all_drains = np.array([j for j, n in enumerate(g.qext_names) if n.startswith("dicu_drain_")], dtype=int)
    node_q = g.qext_at[~g.qext_pool]
    pool_q = g.qext_at[g.qext_pool]
    conc = np.zeros((last + 1, nq))
    for j, name in enumerate(g.qext_names):
        if name in src.conc:
            conc[:, j] = src.conc[name][: last + 1]
    bound = np.zeros((last + 1, net.nodes))
    for n, s in src.boundary.items():
        bound[:, n] = s[: last + 1]
    with h5py.File(tidefile, "r") as f:
        d = f["hydro/data"]
        flow, area, height, rflow, qext = (d["channel flow"], d["channel avg area"], d["reservoir height"],
                                           d["reservoir flow"], d["qext flow"])
        v0 = area[first, :].astype(float) * g.lengths_ft * FT ** 3
        tr = Transport(net, v0, pool_volume(g.vol_tables, height[first, :].astype(float)), conc0, scheme)
        m_start = tr.mass()
        rec, out = [], []
        k = first + 1
        while k <= last:
            b = min(k + CHUNK, last + 1)
            fl = flow[k:b].astype(float) * CFS
            vol = area[k:b].astype(float) * (g.lengths_ft * FT ** 3)[None, :]
            hp = height[k:b].astype(float)
            rf = -rflow[k:b].astype(float) * CFS  # into the reservoir
            qx = qext[k:b].astype(float) * CFS
            for i in range(b - k):
                r = k + i
                cr = conc[r]
                if law is not None:
                    taken = -(take @ qx[i])
                    cr = cr.copy()
                    cr[u_drain] = law.conc(cr[u_drain], taken, tr.cn[u_node], qx[i, u_drain])
                qn, qp = qx[i, ~g.qext_pool], qx[i, g.qext_pool]
                cn, cp = cr[~g.qext_pool], cr[g.qext_pool]
                # Inflows and outflows from outside apart, not netted at their node (#128).
                # By name: Water's fields grew (#128), and given by position the boundary's
                # concentrations went in as the nodes' outflows.
                w = Water(float(g.dt), vol[i], fl[i],
                          pool_volume=pool_volume(g.vol_tables, hp[i]), opening_flow=rf[i],
                          node_inflow=np.bincount(node_q, np.maximum(qn, 0.0), net.nodes),
                          node_load=np.bincount(node_q, np.maximum(qn, 0.0) * cn, net.nodes),
                          pool_inflow=np.bincount(pool_q, np.maximum(qp, 0.0), net.pools),
                          pool_load=np.bincount(pool_q, np.maximum(qp, 0.0) * cp, net.pools),
                          node_outflow=np.bincount(node_q, np.maximum(-qn, 0.0), net.nodes),
                          pool_outflow=np.bincount(pool_q, np.maximum(-qp, 0.0), net.pools),
                          boundary_conc=bound[r])
                tr.step(w)
                if (r - first) % every == 0:
                    rec.append(r)
                    out.append([tr.cp[s[2]] if s[1] == "pool" else tr.at(s[1], s[2]) for s in stations])
                    if drains is not None:
                        drains.append(cr[all_drains].copy())
            if progress is not None:
                progress(b - 1)
            k = b
    check = {"mass_start": m_start, "mass_end": tr.mass(), "in": tr.inn, "out": tr.out,
             "unaccounted": tr.mass() - m_start - tr.inn + tr.out, "substeps_most": tr.substeps}
    if isinstance(law, SoilStore):
        check.update({"land_units": len(units), "land_salt_taken": float(law.taken.sum()),
                      "land_salt_returned": float(law.returned.sum()), "land_salt_held_end": float(law.s.sum()),
                      "land_salt_added": float(law.added.sum()),
                      # each store's concentration at the end, by node: a next pass's start (#191)
                      "land_store_end": {int(number[j]): float(s / w) for (_, j, _), s, w in zip(units, law.s, law.w)}})
    return np.array(rec), np.array(out), tr, check


def stations_from(qual_main: Path, g: Grid, names: list[str] | None = None, variable: str = "ec") -> list:
    """QUAL's output stations (OUTPUT_CHANNEL, OUTPUT_RESERVOIR) as the block's:
    (name, channel index, distance m) or (name, "pool", pool index)."""
    inputs = driver.read(qual_main)
    want = None if names is None else {n.upper() for n in names}
    out = []
    for r in inputs.rows("OUTPUT_CHANNEL"):
        if r["VARIABLE"].lower() != variable or (want is not None and r["NAME"].upper() not in want):
            continue
        c = g.channel_ids.index(int(r["CHAN_NO"]))
        dist = g.lengths_ft[c] if r["DISTANCE"].lower() == "length" else float(r["DISTANCE"])
        out.append((r["NAME"].upper(), c, dist * FT))
    for r in inputs.rows("OUTPUT_RESERVOIR"):
        if r["VARIABLE"].lower() != variable or (want is not None and r["NAME"].upper() not in want):
            continue
        out.append((r["NAME"].upper(), "pool", g.pool_names.index(r["RES_NAME"].lower())))
    return out


def record_of(g: Grid, t: int) -> int:
    return (int(t) - g.t0) // g.dt
