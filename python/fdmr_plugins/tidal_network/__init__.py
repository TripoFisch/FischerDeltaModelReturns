"""A tidal channel network as our own solver takes it (fdmr_math::saint_venant,
#118): channels, pools, links and flooded blocks, its forcing over a window of
steps, and running it.

Everything here is in the block contract's terms (docs/contract.md): SI
units (m, m2, m3/s), levels on the region's stated datum, times in seconds
since 1970 UTC. Nothing here knows where a network came from: a driver
translates a source's inputs into it, such as DWR's DSM2 inputs
(`fdmr_plugins.dsm2.driver`) or a finished HYDRO run (`fdmr_plugins.dsm2.network`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


G = 9.81  # m/s2: the Saint-Venant solver's gravity (fdmr_math::G)


@dataclass
class Network:
    """The network as the binding takes it, with names for its parts."""

    nodes: int
    channels: list  # (up, down, length m, manning, [(z, width, perim)])
    pools: list  # ((z, area), [(node, coef_in, coef_out, param or -1, [(channel, end, cos)])], inflow param or -1)
    links: list  # (from node, to node)
    node_ids: list  # external node number, or ("gate", name) for a gate's own node
    channel_ids: list
    pool_names: list
    gate_names: list  # one per link, in order
    flooded: list = field(default_factory=list)  # 2D blocks (fdmr_plugins.flooded.Block.spec())
    flooded_names: list = field(default_factory=list)
    # Per pool, its openings' columns in a reference run's record (a driver's own).
    pool_columns: list = field(default_factory=list)
    # Per channel, a section at the middle of each reach between its points
    # (one fewer than its sections), or [] for none; or [] for every channel.
    # A reach with one is integrated at its ends and its middle, as DSM2's
    # HYDRO integrates its reaches (`fdmr_math::saint_venant::Channel`, #143).
    midpoints: list = field(default_factory=list)


def hydro_grid(virtual: list) -> tuple[list, list]:
    """A channel's virtual cross-sections as HYDRO computes on them (#143):
    its computational points at every other one, from the first, and the
    ones between them at its reaches' middles. DSM2 makes two virtual
    sections to each reach (`sections.virtual`) and integrates each reach at
    its ends and its middle (hydrolib/floweq1d.f90, three quadrature points
    by default, common/common_vars.f90; ref:dsm2)."""
    if len(virtual) % 2 == 0 or len(virtual) < 3:
        raise ValueError(f"{len(virtual)} virtual sections: HYDRO makes an odd number, at least 3")
    return virtual[::2], virtual[1::2]


@dataclass
class Run:
    """Forcing and start over a window of steps, and a reference answer where one is known."""

    t0: int  # UTC time of the start
    dt: float
    steps: int
    theta: float
    stage: list = field(default_factory=list)  # (node, series)
    inflow: list = field(default_factory=list)  # (node, series)
    params: list = field(default_factory=list)  # (element, param, series)
    initial: tuple = ()
    truth_flow: np.ndarray | None = None  # (steps, channels, 2) m3/s, the reference's end flows
    truth_stage: np.ndarray | None = None  # (steps, channels, 2) m
    truth_pool: np.ndarray | None = None  # (steps, pools) m
    # Every external flow at each record's time, one by one in the driver's
    # order (steps + 1, flows), m3/s, the start first: what the inflows and
    # pools' flows above are made from (#138).
    qext: np.ndarray | None = None
    qext_names: list[str] = field(default_factory=list)  # external flow identity in each qext column
    # None means the direct pool columns already contain hydraulic parameters.
    # Otherwise the driver prepared them from instantaneous records with this
    # weight, which can differ from the channel scheme after grid refinement.
    pool_qext_theta: float | None = None


def _section_at(sec: tuple, levels: list) -> tuple:
    """A cross-section's width and wetted perimeter at the given levels: none
    below its bed, its top width carried up as walls above its table."""
    z, w, p = sec
    ws, ps = [], []
    for e in levels:
        if e < z[0]:
            ws.append(0.0)
            ps.append(0.0)
        elif e > z[-1]:
            ws.append(w[-1])
            ps.append(p[-1] + 2.0 * (e - z[-1]))
        else:
            ws.append(float(np.interp(e, z, w)))
            ps.append(float(np.interp(e, z, p)))
    return ws, ps


def _blend(a: tuple, b: tuple, f: float) -> tuple:
    """The section a fraction f of the way from a to b: at each level of
    either, the two widths and perimeters there mixed linearly (a channel's
    sections are interpolated between so)."""
    levels = sorted(set(a[0]) | set(b[0]))
    wa, pa = _section_at(a, levels)
    wb, pb = _section_at(b, levels)
    return (levels, [(1 - f) * x + f * y for x, y in zip(wa, wb)], [(1 - f) * x + f * y for x, y in zip(pa, pb)])


def refine(net: Network, run: Run, max_dx: float | None = None, substeps: int = 1, theta: float | None = None) -> tuple[Network, Run]:
    """The same network and window on a finer grid in space and time, model
    wide (#41; Sridharan et al. 2018, appendix C, ref:sridharan2018dsm2):
    every channel gets points at most `max_dx` m apart, each a section mixed
    from its two nearest; each step is cut into `substeps`, with the
    forcing drawn linearly between its records; `theta` replaces the run's
    time weighting. Run with `simulate(..., every=substeps)` to come back to
    the run's own records. A channel given middle sections (`Network.midpoints`)
    keeps them where it is not refined; where it is, they join its points'
    sections first, each at its reach's middle, and the finer points are mixed from all of them."""
    channels, inits, mids = [], [], []
    for k, ((up, down, length, n, secs), (zs, qs)) in enumerate(zip(net.channels, run.initial[1])):
        mid = net.midpoints[k] if net.midpoints else []
        m = len(secs)
        m2 = max(m, int(np.ceil(length / max_dx)) + 1) if max_dx else m
        if m2 == m:
            channels.append((up, down, length, n, secs))
            inits.append((zs, qs))
            mids.append(mid)
            continue
        mids.append([])
        if mid:
            # Every section in order along the channel, points and middles alike.
            both = [None] * (2 * m - 1)
            both[::2], both[1::2] = secs, mid
            t0 = np.linspace(0.0, 1.0, m)
            zs = np.interp(np.linspace(0.0, 1.0, 2 * m - 1), t0, zs).tolist()
            qs = np.interp(np.linspace(0.0, 1.0, 2 * m - 1), t0, qs).tolist()
            secs, m = both, 2 * m - 1
            m2 = max(m2, m)
        t, t2 = np.linspace(0.0, 1.0, m), np.linspace(0.0, 1.0, m2)
        new = []
        for f in t2:
            i = min(int(f * (m - 1)), m - 2)
            new.append(_blend(secs[i], secs[i + 1], (f - t[i]) / (t[i + 1] - t[i])))
        channels.append((up, down, length, n, new))
        inits.append((np.interp(t2, t, zs).tolist(), np.interp(t2, t, qs).tolist()))
    k = max(1, int(substeps))

    def finer(v: list) -> list:
        if k == 1:
            return v
        a = np.asarray(v, dtype=float)
        prev = np.concatenate([a[:1], a[:-1]])  # a record holds the value at its step's end
        frac = np.arange(1, k + 1) / k
        return (prev[:, None] + (a - prev)[:, None] * frac[None, :]).ravel().tolist()

    net2 = Network(net.nodes, channels, net.pools, net.links, net.node_ids, net.channel_ids, net.pool_names, net.gate_names,
                   list(net.flooded), list(net.flooded_names), list(net.pool_columns),
                   mids if any(mids) else [])
    run2 = Run(
        run.t0, run.dt / k, run.steps * k, run.theta if theta is None else theta,
        [(nd, finer(s)) for nd, s in run.stage], [(nd, finer(s)) for nd, s in run.inflow],
        [(e, j, finer(s)) for e, j, s in run.params],
        (run.initial[0], inits, run.initial[2]), run.truth_flow, run.truth_stage, run.truth_pool,
        run.qext,  # on the run's own records: written back only from runs on them
        run.qext_names, pool_qext_theta=run.pool_qext_theta,
    )
    return net2, run2


def add_ground(net: Network, run: Run, block, name: str) -> list[str]:
    """Put ground beside the water (#125) into a network: a flooded-area block
    (fdmr_plugins.flooded.Block) whose breaches name the network's own node
    numbers (`node_ids`) and stand on banks. It starts from still water at
    its nodes' lowest starting level, so ground behind a bank above that
    level starts dry. It takes no parameters (no wind): a block that did
    would need its element's index, which in an operated network counts
    the gates (fdmr_plugins.dsm2.operate) as well as the pools. Returns its
    assumptions."""
    index = {nid: i for i, nid in enumerate(net.node_ids)}
    missing = sorted({b[0] for b in block.breaches} - index.keys())
    if missing:
        raise ValueError(f"{name}: the network has no node {', '.join(map(str, missing))}")
    spec = list(block.spec())
    spec[5] = [(index[n], faces, crest) for n, faces, crest in spec[5]]
    nz, chans, els = run.initial
    level = min(nz[index[b[0]]] for b in block.breaches)
    els.append([level])
    net.flooded.append(tuple(spec))
    net.flooded_names.append(name)
    return list(block.assumptions)


def _area_perim(sec: tuple, level: float) -> tuple:
    """A section's wetted area and perimeter at a level (its widths integrated up)."""
    z, w, p = sec
    if level <= z[0]:
        return 0.0, 0.0
    zz = [v for v in z if v < level] + [level]
    ws, ps = _section_at(sec, zz)
    area = sum(0.5 * (ws[k] + ws[k + 1]) * (zz[k + 1] - zz[k]) for k in range(len(zz) - 1))
    return area, ps[-1]


def normal_level(sec: tuple, q: float, slope: float, manning: float) -> float:
    """The level at which a section carries `q` in uniform flow down `slope` (Manning)."""
    lo, hi = sec[0][0], sec[0][-1] + 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        a, p = _area_perim(sec, mid)
        carried = a * (a / p) ** (2.0 / 3.0) * math.sqrt(slope) / manning if p > 0 else 0.0
        lo, hi = (mid, hi) if carried < q else (lo, mid)
    return 0.5 * (lo + hi)


def steady_levels(sections: list, gaps: list[float], flow: float, manning: float, downstream: float) -> list[float]:
    """A carried river's steady start, upstream from its joining node's level.

    Solve the solver's discrete momentum equation at constant positive flow:
    advection + level gradient + Manning friction = 0. Its end-point area
    and friction quadrature is essential: independent normal depths at the
    sections do not balance the reaches between them. Carried channels have
    no midpoint sections. This changes neither the flow nor the downstream
    stage, and crosses named reach boundaries just like an interior point.
    """
    if not math.isfinite(flow) or flow <= 0 or not math.isfinite(downstream):
        raise ValueError("a steady river start needs positive finite flow and a finite downstream stage")
    if len(sections) < 2 or len(gaps) != len(sections) - 1 or any(dx <= 0 for dx in gaps):
        raise ValueError("a steady river start needs one positive gap between each pair of sections")

    def water(sec, level):
        area, perimeter = _area_perim(sec, level)
        if area <= 0 or perimeter <= 0:
            raise ValueError("a steady river start needs wet sections, including at the downstream stage")
        conveyance = area * (area / perimeter) ** (2 / 3) / manning
        return area, area * flow * flow / conveyance ** 2

    levels = [downstream]
    b, fb = water(sections[-1], downstream)
    for j in range(len(sections) - 2, -1, -1):
        zb, dx = levels[-1], gaps[j]

        def residual(za):
            a, fa = water(sections[j], za)
            return flow * flow * (1 / b - 1 / a) / dx + G * (a + b) * (zb - za) / (2 * dx) + G * (fa + fb) / 2

        lo = sections[j][0][0] + 1e-6  # bracket just above the bed; never a substituted water depth
        hi = max(zb, lo + 1)
        for _ in range(64):
            if residual(hi) <= 0:
                break
            hi = lo + 2 * (hi - lo)
        else:
            raise ValueError(f"cannot bracket a steady river level at point {j}")
        for _ in range(70):
            mid = (lo + hi) / 2
            if residual(mid) > 0:
                lo = mid
            else:
                hi = mid
        za = (lo + hi) / 2
        levels.append(za)
        b, fb = water(sections[j], za)
    return levels[::-1]


def _under(sec: tuple, below: tuple) -> tuple:
    """A section whose ground is a water surface, given a channel under it:
    `below`'s table under the section's bed, and at each level from there up
    the wider of the two."""
    zb = [v for v in below[0] if v < sec[0][0]]
    levels = zb + list(sec[0])
    wa, pa = _section_at(sec, levels)
    wb, pb = _section_at(below, levels)
    return (levels, [max(a, b) for a, b in zip(wa, wb)], [max(a, b) for a, b in zip(pa, pb)])


def add_river(net: Network, run: Run, river: dict) -> list[str]:
    """Carry a river into a network as channels of our solver (#175): from a
    new node at its head, where its inflow is measured, through a node at
    each of its gauges, to the network's node it joins (`river["node"]`). The
    node's whole inflow is moved to the head. `river`: a built river
    (fdmr_runner.river_channels), its `reaches` in order, each with its
    points equally spaced along it, each point's section's table (`z`, `w`,
    `p`) and `bed`. Where a point's ground is a water surface, its bed at or
    below the tide's reach (`river["tide_m"]`), and at the first point above
    those, its section below that is the network's own at the node (`_under`).
    It starts in steady flow at its first inflow, balancing the solver's
    momentum equation upstream from the node's actual starting level.
    Its nodes are ("river", reach) and ("river", reach, gauge).
    Returns its assumptions."""
    index = {nid: i for i, nid in enumerate(net.node_ids)}
    if river["node"] not in index:
        raise ValueError(f"{river['reach']}: the network has no node {river['node']}")
    node = index[river["node"]]
    moved = [s for n, s in run.inflow if n == node]
    if not moved:
        raise ValueError(f"{river['reach']}: node {river['node']} takes no inflow to move to the river's head")
    # Below 3DEP's water surface (a point's bed at or below the tide's reach, `tide_m`), the river's
    # channel is the network's own surveyed section where the river joins it: the deepest channel end there.
    ends = [(c[4][0] if c[0] == node else c[4][-1]) for c in net.channels if node in (c[0], c[1])]
    under = min(ends, key=lambda sec: sec[0][0]) if ends else None
    tide = river.get("tide_m")
    n = float(river["manning"])
    q0 = max(float(moved[0][0]), 0.01)
    # The points that take it: those whose ground is the tide's water, and the first above them, where
    # 3DEP's ground steps down to that water: at low tide the flow would run critical over the step, which
    # our solver does not carry.
    pts = [pt for r in river["reaches"] for k, pt in enumerate(r["points"]) if not (k == 0 and r is not river["reaches"][0])]
    take = set()
    if under is not None and tide is not None:
        tidal = [k for k, pt in enumerate(pts) if pt["bed"] <= tide and under[0][0] < pt["bed"]]
        take = set(tidal) | ({min(tidal) - 1} if tidal and min(tidal) > 0 else set())
    reaches, joined, k0 = [], 0, 0
    for i, r in enumerate(river["reaches"]):
        secs = []
        for k, pt in enumerate(r["points"]):
            sec = (list(pt["z"]), list(pt["w"]), list(pt["p"]))
            if k0 + k in take and under[0][0] < pt["bed"]:
                sec = _under(sec, under)
                joined += 1
            secs.append(sec)
        reaches.append((r, secs, float(r["length_m"])))
        k0 += len(r["points"]) - 1
    # Solve one profile along the whole river, with a gauge's point counted once.
    flat, gaps = [], []
    for i, (_, secs, length) in enumerate(reaches):
        for k, sec in enumerate(secs):
            if i > 0 and k == 0:
                continue
            flat.append(sec)
            if k > 0:
                gaps.append(length / (len(secs) - 1))
    nz, chans, els = run.initial
    levels = steady_levels(flat, gaps, q0, n, nz[node])
    nz, chans = list(nz), list(chans)
    up = net.nodes
    net.nodes += 1
    net.node_ids.append(("river", river["reach"]))
    nz.append(levels[0])
    run.inflow = [(up if nd == node else nd, s) for nd, s in run.inflow]
    k = 0
    for r, secs, length in reaches:
        if r["to"] is None:
            down = node
        else:
            down = net.nodes
            net.nodes += 1
            net.node_ids.append(("river", river["reach"], r["to"]))
            nz.append(levels[k + len(secs) - 1])
        net.channels.append((up, down, length, n, secs))
        net.channel_ids.append(("river", river["reach"], r["to"] or river["node"]))
        if net.midpoints:
            net.midpoints.append([])
        chans.append((levels[k:k + len(secs)], [q0] * len(secs)))
        k += len(secs) - 1
        up = down
    run.initial = (nz, chans, els)
    total = sum(length for _, _, length in reaches)
    return list(river["assumptions"]) + [
        f"{river['reach']}: the inflow at node {river['node']} enters at the river's head, {total / 1000:.1f} km upstream",
        f"{river['reach']}: starts in steady flow at {q0:.1f} m3/s, balancing the solver's momentum equation"] + ([
        f"{river['reach']}: {joined} points whose 3DEP ground is water within the tide's reach ({tide} m), and the first "
        f"above them, take the network's own section at node {river['node']} below their ground"] if joined else [])


@dataclass
class Points:
    """Every channel's state at the start and at each output (`simulate`
    with points): levels and flows at its points, the area at its two ends,
    and the water it holds as the solver counts it."""

    z: list  # per channel, (records, points) m
    q: list  # per channel, (records, points) m3/s, positive downstream
    area: np.ndarray  # (records, channels, 2) m2
    volume: np.ndarray  # (records, channels) m3
    # Per flooded area (#174), with a stepped run's points (`fdmr_plugins.dsm2.operate.simulate`): its
    # water cell by cell, and what each face passed over each step (`BlockWater`).
    blocks: list = field(default_factory=list)
    # Only subdivided time steps need the internal flows. Keys are end records.
    flow_parts: dict = field(default_factory=dict)


@dataclass
class BlockWater:
    """A flooded area's water over a run, cell by cell (#174): each cell's
    water at each record (m3), and the water each face passed over the step
    ending at each record (m3, east or north; record 0 none), in its
    `fdmr_plugins.flooded.Layout`'s order, the faces between cells first,
    then the breaches' faces. A cell changes by exactly what its faces
    passed."""

    volume: np.ndarray  # (records, cells)
    passed: np.ndarray  # (records, faces + breach faces)

    @classmethod
    def empty(cls, records: int, cells: int, faces: int, dtype=np.float64) -> BlockWater:
        """Zero histories occupy one scalar each until water or passage is recorded (#227)."""
        return cls(np.broadcast_to(np.zeros((), dtype=dtype), (records, cells)),
                   np.broadcast_to(np.zeros((), dtype=dtype), (records, faces)))

    @property
    def dry(self) -> bool:
        """True only for compact histories with neither water nor face passage."""
        return (self.volume.strides == (0, 0) and self.passed.strides == (0, 0)
                and not self.volume[0].any() and not self.passed[0].any())

    def record(self, index: int, held, passed) -> None:
        """Keep a record, allocating each history at its first nonzero value.

        Face passage is independent of ending volume: a step can pass water
        through a cell and leave it dry. Earlier zero rows remain intact.
        """
        for name, values in (("volume", held), ("passed", passed)):
            history = getattr(self, name)
            if not history.flags.writeable:
                if not np.any(values):
                    continue
                history = history.copy()
                setattr(self, name, history)
            history[index] = values


def _output_arrays(net: Network, z: list, q: list, e: list) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pack completed records, retaining the schema when the first output is not due."""
    if not z:
        # The wrapper uses ungated pools, links and flooded blocks. Each
        # element returns its public unknowns followed by stored volume.
        width = sum(2 + len(pool[1]) for pool in net.pools) + 2 * len(net.links)
        width += sum(1 + len(block[5]) for block in net.flooded)
        return np.empty((0, net.nodes)), np.empty((0, len(net.channels), 2)), np.empty((0, width))
    return np.array(z), np.array(q).reshape(len(q), len(net.channels), 2), np.array(e)


def simulate(net: Network, run: Run, every: int = 1, tolerance: float = 1e-4, points: bool = False,
             flooded_scheme: str = "semi-implicit"):
    """Run our solver over the window: node levels (outputs, nodes), channel
    end flows (outputs, channels, 2), and each element's unknowns followed by
    the water it holds, every `every` steps. With `points`, also every
    channel's `Points`, the start first, and with flooded areas (every
    step kept) their water cell by cell (`Points.blocks`), the run stepped
    from Python as `fdmr_plugins.dsm2.operate.simulate` steps it.
    `flooded_scheme`: how the flooded areas step their free surface
    ("semi-implicit", or "explicit" as #121 built them, #174)."""
    import fdmr_py

    if points and net.flooded:
        if every != 1:
            raise ValueError("a flooded area's water cell by cell needs every step (every=1)")
        return _stepped(net, run, tolerance, flooded_scheme)
    z, q, e, p = fdmr_py.saint_venant_run(
        net.nodes, net.channels, net.pools, net.links, net.flooded, run.initial, run.dt, run.steps, every,
        run.theta, tolerance, run.stage, run.inflow, run.params, points=points, midpoints=net.midpoints,
        flooded_scheme=flooded_scheme,
    )
    out = _output_arrays(net, z, q, e)
    if not points:
        return out
    flat = np.array(p)
    del p
    return (*out, points_from(flat, net.channels))


def _stepped(net: Network, run: Run, tolerance: float, flooded_scheme: str):
    """`simulate` with points, stepped one step at a time, keeping each
    flooded area's water cell by cell (#174)."""
    import fdmr_py

    sv = fdmr_py.SaintVenant(net.nodes, net.channels, net.pools, net.links, net.flooded, run.initial, run.dt,
                             run.steps, run.theta, tolerance, run.stage, run.inflow, run.params,
                             midpoints=net.midpoints, flooded_scheme=flooded_scheme)
    n = run.steps
    p0 = sv.points()
    flat = np.empty((n + 1, len(p0)))
    flat[0] = p0
    blocks, counts = [], []
    for k in range(len(net.flooded)):
        held, count = sv.block_water(k)
        b = BlockWater.empty(n + 1, len(held), len(count))
        b.record(0, held, np.zeros(len(count)))
        blocks.append(b)
        counts.append(np.array(count))
    zs, qs, es = [], [], []
    flow_parts = {}
    for i in range(n):
        parts = sv.step([], [])
        # The grid integrates every accepted interval. Channel transfers
        # must cover those same intervals, including unequal subdivisions.
        if parts > 1 and hasattr(sv, "flow_parts"):
            flow_parts[i + 1] = sv.flow_parts()
            if len(flow_parts[i + 1]) != parts:
                raise ValueError("incomplete flow history for divided step")
        zs.append(sv.node_levels())
        qs.append(sv.end_flows())
        es.append(sv.elements())
        flat[i + 1] = sv.points()
        for k, b in enumerate(blocks):
            held, now = sv.block_water(k)
            now = np.array(now)
            b.record(i + 1, held, now - counts[k])
            counts[k] = now
    pts = points_from(flat, net.channels)
    pts.blocks = blocks
    pts.flow_parts = flow_parts
    return (*_output_arrays(net, zs, qs, es), pts)


def points_from(flat: np.ndarray, channels: list) -> Points:
    """`Points` from the binding's channel state, one row per record (each
    channel's point levels, then its point flows, then its two end areas
    and the water it holds). The channels are views into `flat`, so a
    float32 array (the shadow's, fdmr_runner.shadow) stays float32."""
    zs, qs, ends, off = [], [], [], 0
    for c in channels:
        m = len(c[4])
        zs.append(flat[:, off:off + m])
        qs.append(flat[:, off + m:off + 2 * m])
        ends.append(flat[:, off + 2 * m:off + 2 * m + 3])
        off += 2 * m + 3
    if off != flat.shape[1]:
        raise ValueError(f"the channel state has {flat.shape[1]} values a record, the channels {off}")
    ends = np.stack(ends, axis=1) if ends else np.empty((len(flat), 0, 3), dtype=flat.dtype)
    return Points(zs, qs, ends[:, :, :2], ends[:, :, 2])
