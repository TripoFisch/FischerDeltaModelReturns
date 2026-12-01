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

from dataclasses import dataclass, field

import numpy as np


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


@dataclass
class Points:
    """Every channel's state at the start and at each output (`simulate`
    with points): levels and flows at its points, the area at its two ends,
    and the water it holds as the solver counts it."""

    z: list  # per channel, (records, points) m
    q: list  # per channel, (records, points) m3/s, positive downstream
    area: np.ndarray  # (records, channels, 2) m2
    volume: np.ndarray  # (records, channels) m3


def simulate(net: Network, run: Run, every: int = 1, tolerance: float = 1e-4, points: bool = False):
    """Run our solver over the window: node levels (outputs, nodes), channel
    end flows (outputs, channels, 2), and each element's unknowns followed by
    the water it holds, every `every` steps. With `points`, also every
    channel's `Points`, the start first."""
    import fdmr_py

    z, q, e, p = fdmr_py.saint_venant_run(
        net.nodes, net.channels, net.pools, net.links, net.flooded, run.initial, run.dt, run.steps, every,
        run.theta, tolerance, run.stage, run.inflow, run.params, points=points, midpoints=net.midpoints,
    )
    out = np.array(z), np.array(q).reshape(len(q), -1, 2), np.array(e)
    if not points:
        return out
    flat = np.array(p)
    del p
    return (*out, points_from(flat, net.channels))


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
    ends = np.stack(ends, axis=1)  # (records, channels, 3)
    return Points(zs, qs, ends[:, :, :2], ends[:, :, 2])
