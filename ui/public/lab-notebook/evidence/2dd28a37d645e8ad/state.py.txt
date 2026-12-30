"""Our own solver's water as the transport block takes it, with no tidefile
between them (#156, #179).

Our solver (fdmr_math::saint_venant through `fdmr_plugins.tidal_network`)
gives, at its start and at each step's end, every channel's points (levels,
flows) and the water it holds, and each pool's level, openings' flows and
water (`simulate(..., every=1, points=True)`; gates operated,
`fdmr_plugins.dsm2.operate.simulate`). Over each step, weighting the means of accepted subdivisions by their
duration when the stepped solver supplies them:

- a channel's end flows are the step's means as the solver's scheme weights
  them, theta at the step's end and 1 - theta at its start, so that its water
  changes by exactly what crosses its ends (fdmr_math's `channel_volumes`);
- a pool's openings' flows are weighted the same way, and its water is the
  solver's own count of it;
- a flow from outside at a node is weighted the same way (the node passes it
  straight into the channels' weighted end flows), and one straight into a
  pool uses the hydraulic parameter at the end of each accepted interval.
  When the driver supplies instantaneous pump samples, first prepare the
  same weighted parameters it sent to the pool. The raw records stay intact
  for `fdmr_plugins.dsm2.tidefile.from_solver`.

The solver balances each node at each record, so the step means balance too,
from the first step's end: its start is the region's own (DWR's CHANNEL_IC,
say), which need not balance at a node, and the first step's mean leans on
it. On the DSM2 driver's small study that was 0.08 m3/s at a junction, a
mass check's error of 2e-5 that later steps do not add to.

A gate on a channel end is a link (or, operated, a gate) from the end, on a
node of its own, to the junction: it carries the end's flow and holds no
water, so for the block the two nodes are one, as on DWR's grid.

A flooded area (a 2D block: flooded ground beside the network, #125, or a
flooded island, #121) is a place the block carries salt through, cell by
cell (#174, `fdmr_plugins.transport.Basin`): the solver counts the water
each of its faces passes, so each step's water through a face is the
difference of two counts (`fdmr_plugins.tidal_network.BlockWater`), and
each cell changes by exactly what its faces passed. Its bank faces pass
what the network gave the area over the step, theta-weighted as the
channels' end flows are, so the node balances.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import CELL_LENGTH, Basin, Network


@dataclass
class State:
    """The water over a run, record 0 its start (SI)."""

    t0: int  # UTC time of record 0
    dt: float
    flow: np.ndarray  # (records, channels, 2) m3/s, each record the mean over the step ending there
    volume: np.ndarray  # (records, channels) m3
    pool_volume: np.ndarray  # (records, pools) m3
    opening_flow: np.ndarray  # (records, openings) m3/s into the pool, the step's mean, in the network's column order
    qext: np.ndarray  # (records, external flows) m3/s, over the step ending at each record
    # Per flooded area (#174): its cells' water at each record (records, cells) m3, and its faces' flows
    # over the step ending at each record (records, faces) m3/s, the faces between cells (west or south to
    # east or north) then its bank faces (into the area), as `fdmr_plugins.transport.Water` takes them.
    basin_volume: list = field(default_factory=list)
    basin_flow: list = field(default_factory=list)

    @property
    def records(self) -> int:
        return self.volume.shape[0]


CHUNK = 4096  # records blended at a time, so no whole-run temporaries are made


def _blended(now, theta: float, dtype) -> np.ndarray:
    """Each record's step mean from values at the records (`now`, records
    first): theta at its end and 1 - theta at its start; record 0 its own."""
    n = now.shape[0]
    out = np.empty(now.shape, dtype=dtype)
    out[0] = now[0]
    for a in range(1, n, CHUNK):
        b = min(a + CHUNK, n)
        out[a:b] = theta * np.asarray(now[a:b], dtype=float) + (1.0 - theta) * np.asarray(now[a - 1:b - 1], dtype=float)
    return out


def _part_weights(parts, dt: float, theta: float):
    """Integrate the scheme over the accepted intervals, including unequal parts.

    An internal endpoint is the right side of one interval and the left side
    of the next. Direct sources into pools use only right endpoints.
    """
    seconds, flows, elements = zip(*parts)
    widths = np.asarray(seconds, dtype=float) / dt
    if len(parts) < 2 or not np.all(widths > 0) or not np.isclose(widths.sum(), 1., rtol=1e-12, atol=0):
        raise ValueError("invalid durations for divided step")
    right = theta * widths
    right[:-1] += (1. - theta) * widths[1:]
    left = (1. - theta) * widths[0]
    times = np.cumsum(widths)
    return left, right @ np.asarray(flows), right @ np.asarray(elements), right @ times, widths @ times


def from_solver(net, run, e: np.ndarray, points, pool_sizes: list[int] | None = None,
                qext_pool: np.ndarray | None = None, dtype=np.float32) -> State:
    """The water of a solver run with every step kept (`points`, every=1).
    `pool_sizes`: each pool's unknowns where its gated openings add their
    devices' flows (`fdmr_plugins.dsm2.operate.pool_sizes`); none, its level
    and its openings' flows. `qext_pool`: per column of `run.qext`, the pool
    the flow goes straight into, -1 for one at a node (none: all at nodes).
    Kept in 32-bit floats by default, as a tidefile keeps them: a whole live
    run's then fits beside the cycles. Nothing refers back to `points`, which
    can be let go."""
    n = run.steps + 1
    if net.flooded and len(getattr(points, "blocks", [])) != len(net.flooded):
        raise ValueError("the flooded areas' water is needed cell by cell: simulate with points, stepped "
                         "(the driver's operate.simulate)")
    if points.volume.shape[0] != n or e.shape[0] != run.steps:
        raise ValueError("the transport block needs every step: simulate with every=1 and points")
    theta = float(run.theta)
    flow = np.empty((n, len(points.q), 2), dtype=dtype)
    for c, q in enumerate(points.q):
        flow[:, c, 0] = _blended(q[:, 0], theta, dtype)
        flow[:, c, 1] = _blended(q[:, -1], theta, dtype)
    qx = np.zeros((n, 0)) if run.qext is None else run.qext
    where = np.full(qx.shape[1], -1, dtype=int) if qext_pool is None else np.asarray(qext_pool, dtype=int)
    qext = _blended(qx, theta, dtype)
    at_pool = where >= 0
    # The two Delta readers retain instantaneous records for the tidefile,
    # but pass weighted direct inflows to the hydraulic pool. Other drivers
    # may supply those parameters directly. Keep the prepared endpoints
    # separate: a divided step must not change the next step's starting rate.
    pool_rates = np.asarray(qx[:, at_pool], dtype=float)
    pump_weight = getattr(run, "pool_qext_theta", None)
    if pump_weight is not None and pool_rates.size:
        pool_rates = _blended(pool_rates, pump_weight, np.float64)
    qext[:, at_pool] = pool_rates
    # Without subdivision the original vectorized blend stays bit-for-bit
    # unchanged. The time integral of an adaptive step needs its inner states.
    parts = {}
    for i, rows in getattr(points, "flow_parts", {}).items():
        if not 1 <= i < n:
            raise ValueError("divided step outside the kept records")
        left, ends, el, node_weight, pool_weight = _part_weights(rows, run.dt, theta)
        prev = np.array([[q[i-1, 0], q[i-1, -1]] for q in points.q], dtype=float).reshape(-1, 2)
        flow[i] = left * prev + ends.reshape(prev.shape)
        parts[i] = left, el
        # Forcings vary linearly between records. The solver holds the first
        # forcing through its first step. A pool uses the right-end value.
        prior = max(1, i - 1)
        old = np.asarray(qx[prior], dtype=float)
        qext[i] = old + node_weight * (qx[i] - old)
        qext[i, at_pool] = pool_rates[prior] + pool_weight * (pool_rates[i] - pool_rates[prior])
    pool_volume = np.empty((n, len(net.pools)), dtype=dtype)
    cols = _opening_columns(net)
    opening_flow = np.zeros((n, sum(len(c) for c in cols)), dtype=dtype)
    off = 0
    for p, pool in enumerate(net.pools):
        k = len(pool[1])
        size = pool_sizes[p] if pool_sizes else 1 + k
        start = run.initial[2][p]
        mine = [_blended(np.concatenate([[start[1 + j]], e[:, off + 1 + j]]), theta, dtype) for j in range(k)]
        for j, m in enumerate(mine):
            for i, (left, el) in parts.items():
                index = off + 1 + j
                prev = start[1 + j] if i == 1 else e[i-2, index]
                m[i] = left * prev + el[index]
            opening_flow[:, cols[p][j]] = m
        pool_volume[1:, p] = e[:, off + size]
        # The water at the start: the first step's, less what came in over it.
        came = sum(float(m[1]) for m in mine) + float(qext[1, where == p].sum())
        pool_volume[0, p] = float(e[0, off + size]) - run.dt * came
        off += size + 1  # its unknowns, then the water it holds
    basin_volume, basin_flow = [], []
    for spec, b in zip(net.flooded, getattr(points, "blocks", [])):
        lay = flooded_layout(spec)
        if b.volume.shape[1] != len(lay.cells) or b.passed.shape[1] != lay.faces + len(lay.bank_cell):
            raise ValueError("a flooded area's water is not on its layout")
        if b.dry:
            # Keep never-wet blocks compact through conversion too (#227).
            basin_volume.append(np.broadcast_to(np.zeros((), dtype=dtype), b.volume.shape))
            basin_flow.append(np.broadcast_to(np.zeros((), dtype=dtype), b.passed.shape))
            continue
        flows = np.array(b.passed, dtype=dtype)  # in the kept precision: no whole-run 64-bit copy
        flows /= dtype(run.dt)
        flows[:, lay.faces:] *= lay.bank_sign.astype(dtype)  # bank faces: into the area
        basin_volume.append(np.asarray(b.volume, dtype=dtype))
        basin_flow.append(flows)
    return State(int(run.t0), float(run.dt), flow, np.array(points.volume, dtype=dtype), pool_volume, opening_flow, qext,
                 basin_volume, basin_flow)


def _opening_columns(net) -> list[list[int]]:
    """Each pool's openings' columns: the network's own (`pool_columns`, as a
    reference run such as HYDRO's tidefile records them), or pool by pool in
    turn."""
    if getattr(net, "pool_columns", None):
        return [list(c) for c in net.pool_columns]
    out, k = [], 0
    for pool in net.pools:
        out.append(list(range(k, k + len(pool[1]))))
        k += len(pool[1])
    return out


def network(net, dispersion: np.ndarray, boundary_nodes: list[int], cell_length: float = CELL_LENGTH,
            gates: list | None = None) -> tuple[Network, np.ndarray]:
    """The block's network from the solver's: per channel its DWR (or other)
    dispersion length `dispersion` (m), the solver's nodes whose level is set
    from outside `boundary_nodes`. A gate's own node is merged into the node
    its link joins; `gates`, more such pairs (own node, junction) where the
    gates are operated (`fdmr_plugins.dsm2.operate.setup` turns the links into
    gates). Returns the network and, per solver node, its block node."""
    parent = list(range(net.nodes))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, *_ in list(net.links) + list(gates or []):
        ra, rb = find(a), find(b)
        if ra != rb:
            # Keep the junction (a node that is not a gate's own) as the one standing for both.
            own_a = isinstance(net.node_ids[ra], tuple)
            parent[ra if own_a else rb] = rb if own_a else ra
    roots = sorted({find(i) for i in range(net.nodes)})
    index = {r: k for k, r in enumerate(roots)}
    node_of = np.array([index[find(i)] for i in range(net.nodes)], dtype=int)
    up = [node_of[c[0]] for c in net.channels]
    down = [node_of[c[1]] for c in net.channels]
    cols = _opening_columns(net)
    openings: list = [None] * sum(len(c) for c in cols)
    for p, pool in enumerate(net.pools):
        for j, o in enumerate(pool[1]):
            openings[cols[p][j]] = (p, int(node_of[o[0]]))
    bn = sorted({int(node_of[b]) for b in boundary_nodes})
    basins = []
    for spec in net.flooded:
        lay = flooded_layout(spec)
        breach_node = np.array([int(br[0]) for br in spec[5]], dtype=int)
        basins.append(Basin(len(lay.cells), lay.face_a, lay.face_b, lay.bank_cell, node_of[breach_node[lay.bank_breach]]))
    return Network(len(roots), up, down, [c[2] for c in net.channels], np.asarray(dispersion, dtype=float),
                   len(net.pools), openings, bn, cell_length, basins), node_of


def flooded_layout(spec: tuple):
    """A flooded area's cells and faces (`fdmr_plugins.flooded.layout`)."""
    from fdmr_plugins.flooded import layout

    return layout(spec)
