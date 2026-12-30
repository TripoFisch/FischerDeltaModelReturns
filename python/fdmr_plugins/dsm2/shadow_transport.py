"""Carry warmed EC from HYDRO onto the shadow solver's own network and water (#227)."""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

from fdmr_plugins.transport import Transport, state

from . import qual_driver as qd
from .network import FT


@dataclass
class Result:
    grid: qd.Grid
    water: state.State
    times: np.ndarray  # UTC seconds, starting with the solver's initial record
    channel_ec: np.ndarray
    pool_ec: np.ndarray
    basin_ec: list[np.ndarray]  # one (samples, cells) array per flooded block
    checks: dict
    stations: list  # QUAL's station names and locations on the solver grid
    station_ec: np.ndarray
    channel_level: np.ndarray  # m, solver end stages on the same clock as channel_ec
    quality: dict = field(default_factory=dict)  # independent operated tracer layers


@dataclass
class Prepared:
    """Warmed, conservative initial EC on the expanded solver's own water."""
    grid: qd.Grid
    water: state.State
    sources: qd.Sources
    initial: Transport
    checks: dict
    stations: list


def _solver_grid(base, net, run, joins, gates):
    if (list(run.qext_names) != base.qext_names
            or (0 if run.qext is None else run.qext.shape[1]) != len(base.qext_names)):
        raise ValueError("the solver's external flows differ from HYDRO's qext column order")
    # As in tidal_network.add_river, move the whole junction's external water to the head.
    heads = {node: ("river", name) for name, node in joins.items()}
    flows = []
    for name, at, pool in zip(base.qext_names, base.qext_at, base.qext_pool):
        obj = base.pool_names[at] if pool else base.node_ids[at]
        flows.append((name, obj if pool else heads.get(obj, obj), pool))
    disp = dict(zip(base.channel_ids, base.net.dispersion / FT))
    # A carried reach inherits the first DSM2 channel's dispersion length at its junction
    # (tools/validation/flooded_ground/transport.py).
    at_node = {}
    for cid, u, d in zip(base.channel_ids, base.net.up, base.net.down):
        for i in (u, d):
            at_node.setdefault(base.node_ids[i], disp[cid])
    for cid in net.channel_ids:
        if cid not in disp:
            if not isinstance(cid, tuple) or cid[0] != "river" or cid[1] not in joins:
                raise ValueError(f"no dispersion or initial water quality for added channel {cid!r}")
            disp[cid] = at_node[joins[cid[1]]]
    return qd.solver_grid(net, run, disp, flows, gates=gates)


def _concentration(mass, volume):
    """Give mass to the solver's starting water, including an empty store."""
    if np.any((volume <= 0) & (mass != 0)) or np.any(volume < 0):
        raise ValueError("cannot transfer EC mass into a store without water")
    return np.divide(mass, volume, out=np.zeros_like(mass, dtype=float), where=volume > 0)


def transfer(base, warm, grid, water, joins):
    """Restart on record zero, conserving each common channel's and pool's salt.

    River cells and new nodes start at the warmed EC of the river's junction.
    Initially wet ground uses the mean of its connected nodes' EC. A dry
    cell has no salt. Report both additions separately from the common mass.
    """
    for kind, old, new in (("channel", base.channel_ids, grid.channel_ids), ("pool", base.pool_names, grid.pool_names),
                           ("node", base.node_ids, grid.node_ids)):
        if len(set(old)) != len(old) or len(set(new)) != len(new):
            raise ValueError(f"duplicate {kind} identity in transport restart")
        missing = set(old) - set(new)
        if missing:
            raise ValueError(f"solver grid lost {kind} identities {missing}")
    if set(base.pool_names) != set(grid.pool_names):
        raise ValueError("no initial EC for a new solver pool")

    block = Transport(grid.net, water.volume[0], water.pool_volume[0], scheme=warm.scheme,
                      basin_volume=[v[0] for v in water.basin_volume])
    nodes = dict(zip(base.node_ids, warm.cn))
    for i, nid in enumerate(grid.node_ids):
        if nid not in nodes:
            if not isinstance(nid, tuple) or nid[0] != "river" or nid[1] not in joins:
                raise ValueError(f"no initial EC for solver node {nid!r}")
            block.cn[i] = nodes[joins[nid[1]]]
        else:
            block.cn[i] = nodes[nid]

    common = {c: i for i, c in enumerate(base.channel_ids)}
    river_mass = 0.0
    for j, cid in enumerate(grid.channel_ids):
        new = slice(grid.net.first[j], grid.net.last[j] + 1)
        if cid not in common:
            if not isinstance(cid, tuple) or cid[0] != "river" or cid[1] not in joins:
                raise ValueError(f"no initial EC for solver channel {cid!r}")
            block.c[new] = nodes[joins[cid[1]]]
            river_mass += float(block.v[new].sum() * block.c[new][0])
            continue
        i = common[cid]
        if ((base.node_ids[base.net.up[i]], base.node_ids[base.net.down[i]])
                != (grid.node_ids[grid.net.up[j]], grid.node_ids[grid.net.down[j]])):
            raise ValueError(f"channel {cid!r} has different end nodes on the solver grid")
        old = slice(base.net.first[i], base.net.last[i] + 1)
        mass = warm.c[old] * warm.v[old]
        if len(mass) != grid.net.n[j]:
            # Each grid divides the channel evenly. Interpolate cumulative mass at
            # the new faces, integrating exactly over overlapping pieces of each cell.
            faces = np.linspace(0, len(mass), grid.net.n[j] + 1)
            mass = np.diff(np.interp(faces, np.arange(len(mass) + 1), np.r_[0, mass.cumsum()]))
        block.c[new] = _concentration(mass, block.v[new])
    p = [base.pool_names.index(name) for name in grid.pool_names]
    block.cp[:] = _concentration(warm.cp[p] * warm.vp[p], block.vp)

    ground_mass = 0.0
    for b, v, c in zip(grid.net.basins, block.vb, block.cb):
        if np.any(v > 0):
            if not len(b.bank_node):
                raise ValueError("initially wet ground needs a bank node to supply its EC")
            c[v > 0] = block.cn[np.unique(b.bank_node)].mean()
            ground_mass += float(np.dot(v, c))
    common_mass = warm.mass()
    start = block.mass()
    residual = start - common_mass - river_mass - ground_mass
    if not np.isclose(residual, 0, atol=1e-11 * max(abs(start), abs(common_mass), 1.0)):
        raise ValueError(f"transport restart lost EC mass ({residual:g})")
    return block, {"common_mass": common_mass, "river_mass": river_mass, "ground_mass": ground_mass,
                   "mass_start": start, "unaccounted": residual}


def prepare(tidefile, first, net, run, e, points, pool_sizes, qual_main, tool, *, rivers=(), gates=(), step=900):
    """Warm on HYDRO and restart on all the solver's water, ready to branch.

    The returned initial state has not advanced on the solver water. Use an
    independent ``assimilate.snapshot`` for each continuation.
    """
    base = qd.grid(tidefile)
    if run.t0 != base.t0 + first * base.dt or run.dt != base.dt:
        raise ValueError("HYDRO and solver records do not align at the transport restart")
    if step <= 0 or step % base.dt:
        raise ValueError("EC sampling interval must be a positive multiple of the water step")
    if run.t0 % base.dt:
        raise ValueError("the solver's water steps must include the UTC publication times")
    joins = {r["reach"]: r["node"] for r in rivers}
    grid = _solver_grid(base, net, run, joins, gates)
    tq, conc0 = qd.qual_start(qual_main)
    begin = qd.record_of(base, tq)
    if not 0 <= begin <= first or tq != base.t0 + begin * base.dt:
        raise ValueError("QUAL's initial time must be a HYDRO record at or before the solver window")
    warm_times = base.t0 + base.dt * np.arange(first + 1, dtype=np.int64)
    warm_src = qd.sources(qual_main, base, warm_times, tool)
    _, _, warm, warm_check = qd.run(tidefile, warm_src, base, begin, first, [], conc0, every=first + 1)
    del warm_src
    water = state.from_solver(net, run, e, points, pool_sizes, qd.qext_pools(grid))
    block, restart = transfer(base, warm, grid, water, joins)

    times = grid.t0 + grid.dt * np.arange(water.records, dtype=np.int64)
    src = qd.sources(qual_main, grid, times, tool)
    stations = qd.stations_from(qual_main, grid)
    return Prepared(grid, water, src, block, {"warmup": warm_check, "transfer": restart}, stations)


def solve(tidefile, first, net, run, e, points, pool_sizes, qual_main, tool, *, rivers=(), gates=(), step=900,
          salt_start=None):
    """Warm on HYDRO, restart at the same instant and advance on all of the solver's water."""
    ready = prepare(tidefile, first, net, run, e, points, pool_sizes, qual_main, tool,
                    rivers=rivers, gates=gates, step=step)
    grid, water, src, block, stations = ready.grid, ready.water, ready.sources, ready.initial, ready.stations
    clock = grid.t0 + grid.dt * np.arange(water.records, dtype=np.int64)
    # Keep the restart and every published UTC sample, even if the restart falls between quarters.
    records = np.flatnonzero((clock % step == 0) | (clock == grid.t0))
    times = clock[records]
    row_of = {record: row for row, record in enumerate(records)}
    channel_ec = np.empty((len(times), len(grid.channel_ids)), np.float32)
    pool_ec = np.empty((len(times), grid.net.pools), np.float32)
    station_ec = np.empty((len(times), len(stations)), np.float32)
    basin_ec = []
    for basin, history in zip(grid.net.basins, points.blocks):
        shape = (len(times), basin.cells)
        basin_ec.append(np.broadcast_to(np.float32(0), shape) if history.dry else np.empty(shape, np.float32))

    def channel_means(tr):
        mass = np.bincount(grid.net.channel_of, tr.c * tr.v, len(grid.channel_ids))
        held = np.bincount(grid.net.channel_of, tr.v, len(grid.channel_ids))
        return np.divide(mass, held, out=np.zeros_like(mass), where=held > 0)

    # Keep pre-analysis means at the solver step for pairing with observation
    # timestamps. Initialize before sampling the issue, never before that step.
    begin, issue = 0, -1
    if salt_start:
        from fdmr_plugins.transport import salt_approach, salt_restart

        issue = int(np.searchsorted(clock, salt_start["issue"]))
        if issue <= 0 or issue >= len(clock) or clock[issue] != salt_start["issue"]:
            raise ValueError("conductivity initialization must fall on a solver step")
        lag = max((salt_restart.lag_seconds(s) for s in salt_start["stations"]), default=0)
        begin = max(0, issue - (salt_restart.WINDOW + lag) // grid.dt)
        prior = np.empty((issue - begin + 1, len(grid.channel_ids)))
        # The transport driver materializes external concentrations before
        # stepping. Set only the forecast tail of the private source here.
        inflows, status = salt_restart.held_source(clock, issue, src.conc, salt_start["stations"],
                                                  salt_start["readings"])
        if status:
            src = replace(src, conc=inflows)
            ready.checks["salt_supply"] = status

    def sample(record, tr, *_):
        values = None
        if begin <= record <= issue:
            values = channel_means(tr)
            prior[record - begin] = values
            if record == issue:
                analysis = salt_restart.initialize(grid, tr, clock[begin:issue+1], prior,
                                                   salt_start["stations"], salt_start["readings"],
                                                   split=salt_start.get("split"))
                if approach := salt_start.get("approach"):
                    # The marsh mixing calculation always uses the most recent tide.
                    window = slice(max(0, issue - salt_restart.WINDOW // grid.dt), issue+1)
                    salt_approach.extend(grid, tr, water.volume[window], water.flow[window],
                                         salt_start["stations"], analysis, approach)
                ready.checks["salt_start"] = dict(analysis, captured_at=salt_start["captured_at"])
                values = None
        if record not in row_of:
            return
        i = row_of[record]
        channel_ec[i] = channel_means(tr) if values is None else values
        pool_ec[i] = tr.cp
        station_ec[i] = [tr.cp[x] if c == "pool" else tr.at(c, x) for _, c, x in stations]
        for ec, c in zip(basin_ec, tr.cb):
            if ec.flags.writeable:
                ec[i] = c

    sample(0, block)
    _, _, _, check = qd.run(water, src, grid, 0, run.steps, [], start=block, every=water.records, tally=sample)
    if block.split is not None:
        ready.checks["salt_split"] = dict(salt_start["split"], seconds=float(block.split.seconds),
                                          shifted=float(block.split.shifted), unit="uS/cm m3")
    # Match the channel convention used for the gauge check. Use our own
    # operated endpoints (including the restart), never HYDRO depth or a
    # node shared across a gate. Store only the sampled records.
    level = np.empty_like(channel_ec)
    if len(points.z) != level.shape[1]:
        raise ValueError("channel stages differ from the solver grid")
    for c, z in enumerate(points.z):
        level[:, c] = (z[records, 0] + z[records, -1]) * .5
    if not np.isfinite(level).all():
        raise ValueError("nonfinite solver level")
    return Result(grid, water, times, channel_ec, pool_ec, basin_ec,
                  {**ready.checks, "solver": check}, stations, station_ec, level)
