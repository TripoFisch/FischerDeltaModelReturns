"""Our solver's own water as a published network reach (docs/format.md,
network reaches), so parcels move on it as the browser moves them
(`fdmr_compute::network::NetworkTracer`; from Python `fdmr_py.NetworkParcels`),
with no tidefile between (#174).

The reach is the transport block's network (`fdmr_plugins.transport.state`):
its channels, its junctions (a gate's own node merged into its junction),
its pools and their openings. A flooded area (`Network.basins`) is laid out
as the tracer's own parts, so a parcel goes into it over a bank face and
back out, cell by cell, as its water does:

- each of its cells is a **pool** (its water the cell's), in which a parcel
  is well mixed and leaves at the rate the cell's water leaves, by the way
  it leaves (a face, or the bank);
- each face between two cells is a **junction** with a link to each cell:
  water passing it leaves one cell's pool and enters the other's;
- each bank face is a link between its cell's pool and the node outside.

So the parcels' chance of going each way is the water's, as in the
transport block's upwind cells (`upwind-implicit-cells`): one is the other's
random walk. Published as the network's own day files: channels (`flow_up`,
`flow_down`, `area`), junctions and pools (`inflow`, `export`, `withdrawal`,
`volume`) and links (`flow`, positive from the pool to its junction).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from . import Network
from .state import State

DAY = 86_400


@dataclass
class Layout:
    """The reach's parts: what the tracer is built from (as
    `fdmr_runner.backtrace.Reach` reads a published reach), and where each
    flooded area's cells and face junctions sit among its pools and
    junctions."""

    up: list
    down: list
    length: list
    nodes: int
    sea: list
    pools: int
    link_pool: list
    link_node: list
    basin_pool: list  # per flooded area, the pool of its first cell (its cells follow in order)
    basin_junction: list  # per flooded area, the junction of its first face

    @property
    def channels(self) -> int:
        return len(self.up)


def layout(net: Network) -> Layout:
    """The tracer's parts for the transport block's network: channels, then
    junctions (the network's nodes, then each flooded area's faces), pools
    (the network's, then each flooded area's cells) and links (the pools'
    openings, then each area's faces, two links each, then its bank faces)."""
    link_pool = [int(p) for p, _ in net.openings]
    link_node = [int(n) for _, n in net.openings]
    nodes, pools = net.nodes, net.pools
    basin_pool, basin_junction = [], []
    for b in net.basins:
        basin_pool.append(pools)
        basin_junction.append(nodes)
        for f, (a, c) in enumerate(zip(b.face_a, b.face_b)):
            link_pool += [pools + int(a), pools + int(c)]
            link_node += [nodes + f, nodes + f]
        link_pool += [pools + int(c) for c in b.bank_cell]
        link_node += [int(n) for n in b.bank_node]
        nodes += len(b.face_a)
        pools += b.cells
    return Layout(list(map(int, net.up)), list(map(int, net.down)), [float(x) for x in net.length], nodes,
                  [int(n) for n in net.boundary_nodes], pools, link_pool, link_node, basin_pool, basin_junction)


def _day_fields(net: Network, lay: Layout, water: State, rows: np.ndarray, qext_at: np.ndarray,
                qext_pool: np.ndarray, exports: np.ndarray) -> tuple[list, list, list]:
    """One day's channel, junction and link fields for the records `rows`."""
    steps = len(rows)
    q = np.asarray(water.flow[rows], dtype=float)
    area = np.asarray(water.volume[rows], dtype=float) / np.asarray(net.length)[None, :]
    # Preserve both velocity denominators and branch choices. A shared
    # daily integer scale can erase a small supply or change a narrow
    # channel's speed when the largest section changes across midnight.
    channels = [("flow_up", "m3/s", False, q[:, :, 0].ravel().tolist()),
                ("flow_down", "m3/s", False, q[:, :, 1].ravel().tolist()),
                ("area", "m2", False, area.ravel().tolist())]
    n_aux = lay.nodes + lay.pools
    inflow, export, withdrawal = (np.zeros((steps, n_aux)) for _ in range(3))
    volume = np.full((steps, n_aux), np.nan)
    qx = np.asarray(water.qext[rows], dtype=float)
    target = np.where(qext_pool, lay.nodes + qext_at, qext_at)
    np.add.at(inflow.T, target, np.clip(qx, 0, None).T)
    taken = np.clip(-qx, 0, None)
    np.add.at(export.T, target[exports], taken[:, exports].T)
    np.add.at(withdrawal.T, target[~exports], taken[:, ~exports].T)
    volume[:, lay.nodes:lay.nodes + net.pools] = np.asarray(water.pool_volume[rows], dtype=float)
    links = [np.asarray(-water.opening_flow[rows], dtype=float)]  # pool to its junction
    for k, b in enumerate(net.basins):
        p0 = lay.basin_pool[k]
        volume[:, lay.nodes + p0:lay.nodes + p0 + b.cells] = np.asarray(water.basin_volume[k][rows], dtype=float)
        fl = np.asarray(water.basin_flow[k][rows], dtype=float)
        qf, qb = fl[:, :len(b.face_a)], fl[:, len(b.face_a):]
        pair = np.empty((steps, 2 * len(b.face_a)))
        pair[:, 0::2] = qf  # out of cell a's pool into the face's junction
        pair[:, 1::2] = -qf  # and out of the junction into cell b's
        links += [pair, -qb]  # the bank: into the area is out of the junction
    junctions = [("inflow", "m3/s", False, inflow.ravel().tolist()),
                 ("export", "m3/s", False, export.ravel().tolist()),
                 ("withdrawal", "m3/s", False, withdrawal.ravel().tolist()),
                 ("volume", "m3", False, volume.ravel().tolist())]
    link = np.concatenate(links, axis=1)
    return channels, junctions, [("flow", "m3/s", False, link.ravel().tolist())]


def _ec_fields(ec):
    from fdmr_plugins.salinity import from_conductance

    flat = ec.ravel().tolist()
    salinity = from_conductance(flat)
    return [("ec", "uS/cm", True, flat), ("salinity", "psu", True, salinity.tolist())]


def write(net: Network, water: State, out_dir: Path, qext_at, qext_pool, exports=None, step: int | None = None,
          reach: str = "delta", *, records=None, quality=None, tracers=None, level=None, write_geometry: bool = True) -> Layout:
    """The reach's day files for every UTC day the water covers, every
    `step` s (its own records' step by default), into `out_dir`, with a
    `geometry.json` of its parts; returns its layout. `qext_at`,
    `qext_pool`: each external flow's node or pool (`qual_driver.Grid`);
    `exports`: which of them are exports (the tracer's Exported), the rest
    of what is taken being withdrawals. `records` may select a regularly
    spaced subset of the water. `quality` is (sample indices at those records,
    channel EC, pool EC, list of basin EC arrays), each array time first.
    Optional `tracers` share EC's sample indices. Pool columns include basin cells.
    Optional `level` holds solver water elevations in m, one row per selected
    record and one column per channel, on the same clock as the flow.
    A publisher supplying map geometry can omit the logical geometry file."""
    import fdmr_py

    lay = layout(net)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    qext_at, qext_pool = np.asarray(qext_at, dtype=int), np.asarray(qext_pool, dtype=bool)
    exports = np.zeros(len(qext_at), dtype=bool) if exports is None else np.asarray(exports, dtype=bool)
    step = int(step or water.dt)
    if step % int(water.dt):
        raise ValueError(f"a {step} s step is not a whole number of the water's {water.dt:g} s")
    every = step // int(water.dt)
    records = np.arange(0, water.records, every) if records is None else np.asarray(records, dtype=int)
    if not len(records) or records[0] < 0 or records[-1] >= water.records or np.any(np.diff(records) != every):
        raise ValueError("water records must cover a regular interval at the published step")
    if level is not None and (level.shape != (len(records), lay.channels) or not np.isfinite(level).all()):
        raise ValueError("channel levels must be finite and aligned to selected records")
    for name, layer in (tracers or {}).items():
        if (quality is None or name in ("ec", "salinity")
                or layer.channels.shape != quality[1].shape
                or layer.pools.shape != (quality[1].shape[0], lay.pools)
                or not np.isfinite(layer.channels).all() or not np.isfinite(layer.pools).all()):
            raise ValueError(f"{name} must be finite and aligned with EC")
    times = water.t0 + water.dt * records
    for d0 in range(int(times[0]) // DAY * DAY, int(times[-1]) + 1, DAY):
        rows = np.flatnonzero((times >= d0) & (times < d0 + DAY))
        if len(rows) == 0:
            continue
        t0, n = int(times[rows[0]]), len(rows)
        name = datetime.fromtimestamp(d0, timezone.utc).strftime("%Y-%m-%d")
        ch, jn, lk = _day_fields(net, lay, water, records[rows], qext_at, qext_pool, exports)
        if level is not None:
            ch.append(("level", "m", True, level[rows].ravel().tolist()))
        fdmr_py.write_field_file(str(out_dir / f"{name}.fdf"), reach, 1, len(net.up), 1, n, t0, step, ch)
        if quality is not None:
            sample, channel_ec, pool_ec, basin_ec = quality
            qr = sample[rows]
            fields = _ec_fields(channel_ec[qr])
            for key, layer in (tracers or {}).items():
                fields.append((key, layer.unit, True, layer.channels[qr].ravel().tolist()))
            fdmr_py.write_field_file(str(out_dir / f"{name}.quality.fdf"), f"{reach}:quality", 1, lay.channels, 1, n,
                                     t0, step, fields)
            pools = np.concatenate([pool_ec[qr], *(ec[qr] for ec in basin_ec)], axis=1)
            junction_ec = np.full((n, lay.nodes + lay.pools), np.nan)
            junction_ec[:, lay.nodes:] = pools
            jn.extend(_ec_fields(junction_ec))
            for key, layer in (tracers or {}).items():
                junction = np.full(junction_ec.shape, np.nan)
                junction[:, lay.nodes:] = layer.pools[qr]
                jn.append((key, layer.unit, True, junction.ravel().tolist()))
        fdmr_py.write_field_file(str(out_dir / f"{name}.nodes.fdf"), f"{reach}:nodes", 1, lay.nodes + lay.pools, 1, n,
                                 t0, step, jn)
        if lay.link_pool:
            fdmr_py.write_field_file(str(out_dir / f"{name}.links.fdf"), f"{reach}:links", 1, len(lay.link_pool), 1, n, t0,
                                     step, lk)
    if not write_geometry:
        return lay
    (out_dir / "geometry.json").write_text(json.dumps({
        "about": "Our solver's own water as a network reach (fdmr_plugins.transport.reach, #174): each flooded "
                 "area's cells are pools, its faces junctions linking them.",
        "elements": [{"up": u, "down": d, "end_m": ln} for u, d, ln in zip(lay.up, lay.down, lay.length)],
        "nodes": [{"id": i, "kind": "stage_boundary" if i in set(lay.sea) else "junction"} for i in range(lay.nodes)],
        "pools": [{"id": p} for p in range(lay.pools)],
        "links": [{"pool": p, "node": n} for p, n in zip(lay.link_pool, lay.link_node)],
        "basin_pool": lay.basin_pool, "basin_junction": lay.basin_junction,
    }) + "\n", encoding="utf-8")
    return lay


def tracer(lay: Layout, out_dir: Path, start: float, seed: int, dispersion: float, end: float | None = None):
    """The browser's network engine on a reach `write` wrote, with the days
    from `start` to `end` loaded (every day for no `end`): a whole run's
    days of a reach with flooded areas, each cell a pool, hold several GB."""
    import fdmr_py

    e = fdmr_py.NetworkParcels(lay.up, lay.down, lay.length, lay.nodes, lay.sea, lay.pools, lay.link_pool,
                               lay.link_node, float(start), int(seed), float(dispersion))
    first = datetime.fromtimestamp(int(start) // DAY * DAY, timezone.utc).strftime("%Y-%m-%d")
    last = datetime.fromtimestamp(int(end) // DAY * DAY, timezone.utc).strftime("%Y-%m-%d") if end is not None else None
    for p in sorted(Path(out_dir).glob("*.nodes.fdf")):
        day = p.name[: -len(".nodes.fdf")]
        if day < first or (last is not None and day > last):
            continue
        e.load_channels(str(Path(out_dir) / f"{day}.fdf"))
        e.load_nodes(str(p))
        if lay.link_pool:
            e.load_links(str(Path(out_dir) / f"{day}.links.fdf"))
    return e
