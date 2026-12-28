"""Starting the transport block's salt from the gauges: optimal
interpolation along the channels (#192).

A forecast starts from the model's own state: the salt its run has carried
since its start. Operational estuary forecasts correct that state toward the
latest measurements first (data assimilation; gauges and satellites in a
highly variable estuary-shelf model, Lai et al. 2021, ref:lai2021assim).
This is the cheapest form, optimal interpolation with fixed covariances;
an ensemble, its spread kept by perturbing the rivers and the sea at the
boundaries (Matsuzaki and Inoue 2022, ref:matsuzaki2022), is the step after
if fixed covariances prove too crude. It runs on the block's own network
and in the block contract's terms (docs/contract.md): the gauged points are
(name, channel index, distance m from the channel's upstream end), so it
knows no place's name and serves any region's network.

**The innovation.** At each gauge, the measured mean over a window before
the analysis (a tidal day, 25 hours, by default) against the model's mean at
the same times, as their log ratio (`space="log"`, the default: conductance
spans two orders of magnitude between the rivers and the bay, and its errors
grow with it) or their difference (`space="linear"`). In log space the
ratio is of each mean's excess over `base` (0 by default): the river water's
own conductance, say, so that a gauge finding the sea's salt 40% short does
not also make the rivers' water 40% saltier where the correction reaches it
(on a synthetic estuary, a pure log correction learned at a salty gauge
made a fresh gauge upstream worse). Comparing tidal-day
means leaves the tide's timing out: a model a little early or late on the
tide is not corrected as if it were too salty or too fresh, and the analysis
moves the field while the model keeps its own swing through the tide. A gauge
with readings over less than `min_share` of the window, or an innovation
beyond `max_innovation` (log units: a factor of 3 by default, a gauge fault
rather than the model's error), is left out of that analysis.

**The analysis.** The increment everywhere is

    dx = B_xo (B_oo + r I)^-1 d

with d the gauges' innovations, B's correlations exp(-s / L), s the distance
along the channels (the shortest way through the junctions, a pool's
openings counting as one place, the pool being well mixed), L the
correlation length, and r the ratio of a gauge's error variance (its own
error and how well one point stands for its channel) to the model's. So a
gauge corrects the water it is joined to, not the water across a levee; one
gauge's correction is 1 / (1 + r) of its innovation at the gauge, falling
off along the channels; and where gauges are close their corrections are
shared out, not added. Beyond `cutoff` L (5% at 3 L) nothing changes. The
distance takes no account of which way the water flows: what lies upstream of
a gauge is corrected as much as what lies downstream. On a network with loops
the shortest-path kernel need not be positive definite; r > 0 keeps the
gauges' system solvable, and a singular one is solved by least squares.

In log space each cell's, node's and pool's excess over `base` is
multiplied by exp(dx) (water at or below `base` is left as it is), so fresh
water stays fresh and nothing turns negative; in linear
space dx is added and the result kept at or above 0. Either way the
analysis adds or removes salt: the block counts it apart (`Transport.added`),
so the mass check still closes (`fdmr_plugins.dsm2.qual_driver.run`).

Gauges held out (never given to `Assimilation`) score the forecast honestly:
the region's side keeps them apart (`fdmr_runner.assimilation`).
"""

from __future__ import annotations

import copy
import math

import numpy as np

from . import Network, Transport
from .observation import sample, station

LENGTH = 10_000.0  # m: the correlation length along the channels
RATIO = 0.25  # a gauge's error variance over the model's: one gauge's correction is 0.8 of its innovation
WINDOW_H = 25.0  # h: a tidal day, over which gauge and model are compared
MIN_SHARE = 0.5  # the least share of the window's readings a gauge needs
MAX_INNOVATION = math.log(3.0)  # log units: beyond a factor of 3, a gauge fault, not the model's error
CUTOFF = 3.0  # correlation lengths beyond which nothing changes (exp(-3), 5%)
SPACES = ("log", "linear")


def along_channels(net: Network, points: list[tuple[int, float]]) -> dict[str, np.ndarray]:
    """The distance (m) along the channels from each point (channel index,
    distance m from its upstream end) to every cell's centre, node, pool and
    point: (points, cells), (points, nodes), (points, pools) and (points,
    points). A pool's openings are one place (the pool is well mixed)."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra

    nn, npl = net.nodes, net.pools
    edges: dict[tuple[int, int], float] = {}

    def edge(a: int, b: int, w: float) -> None:
        if a == b:
            return
        key = (min(a, b), max(a, b))
        edges[key] = min(edges.get(key, math.inf), w)

    for c in range(len(net.n)):
        edge(int(net.up[c]), int(net.down[c]), float(net.length[c]))
    for p, node in getattr(net, "openings", []):
        edge(int(node), nn + int(p), 1e-6)  # csgraph takes an explicit 0 as no edge
    size = nn + npl
    if edges:
        ij = np.array(list(edges.keys()))
        w = np.array(list(edges.values()))
        g = csr_matrix((w, (ij[:, 0], ij[:, 1])), shape=(size, size))
    else:
        g = csr_matrix((size, size))
    ends = sorted({int(net.up[c]) for c, _ in points} | {int(net.down[c]) for c, _ in points})
    d_end = dijkstra(g, directed=False, indices=ends) if ends else np.zeros((0, size))
    row = {e: k for k, e in enumerate(ends)}
    centre = (np.arange(net.cells) - net.first[net.channel_of] + 0.5) * net.dx  # each cell's centre along its channel
    ln = net.length[net.channel_of]
    cells, nodes, pools = [], [], []
    for c, x in points:
        up, dn, length = int(net.up[c]), int(net.down[c]), float(net.length[c])
        to = np.minimum(x + d_end[row[up]], (length - x) + d_end[row[dn]])  # to every node and pool
        dc = np.minimum(to[net.up[net.channel_of]] + centre, to[net.down[net.channel_of]] + ln - centre)
        same = net.channel_of == c
        dc[same] = np.minimum(dc[same], np.abs(centre[same] - x))
        cells.append(dc)
        nodes.append(to[:nn])
        pools.append(to[nn:])
    cells_a = np.array(cells).reshape(len(points), net.cells)
    nodes_a = np.array(nodes).reshape(len(points), nn)
    pools_a = np.array(pools).reshape(len(points), npl)
    pts = np.zeros((len(points), len(points)))
    for k, (c, x) in enumerate(points):
        for j, (c2, x2) in enumerate(points):
            pts[k, j] = _at(cells_a[j], nodes_a[j], net, c, x) if k != j else 0.0
    return {"cells": cells_a, "nodes": nodes_a, "pools": pools_a, "points": np.minimum(pts, pts.T)}


def _at(d_cells: np.ndarray, d_nodes: np.ndarray, net: Network, c: int, x: float) -> float:
    """A distance field's value at a point on channel c, x m along it: linear
    between its cells' centres, its end nodes' beyond them."""
    n, ln = int(net.n[c]), float(net.length[c])
    xs = (np.arange(n) + 0.5) * ln / n
    f = net.first[c]
    return float(np.interp(x, np.concatenate([[0.0], xs, [ln]]),
                           np.concatenate([[d_nodes[net.up[c]]], d_cells[f:f + n], [d_nodes[net.down[c]]]])))


class Gain:
    """The analysis's weights for a set of gauged points (name, channel
    index, distance m) on a network."""

    def __init__(self, net: Network, points: list, length: float = LENGTH, ratio: float = RATIO,
                 cutoff: float = CUTOFF) -> None:
        if length <= 0 or ratio <= 0:
            raise ValueError("the correlation length and the error ratio must be above 0")
        self.names = [p[0] for p in points]
        self.length, self.ratio = float(length), float(ratio)
        d = along_channels(net, [(int(p[1]), float(p[2])) for p in points])
        self.distance = d

        def corr(s: np.ndarray) -> np.ndarray:
            return np.where(s <= cutoff * length, np.exp(-s / length), 0.0)

        self.cells, self.nodes, self.pools = corr(d["cells"]), corr(d["nodes"]), corr(d["pools"])
        self.points = corr(d["points"])

    def increments(self, innovation: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Each cell's, node's and pool's increment from the gauges'
        innovations (NaN: left out)."""
        d = np.asarray(innovation, dtype=float)
        ok = np.isfinite(d)
        if not ok.any():
            return np.zeros(self.cells.shape[1]), np.zeros(self.nodes.shape[1]), np.zeros(self.pools.shape[1])
        b = self.points[np.ix_(ok, ok)] + self.ratio * np.eye(int(ok.sum()))
        try:
            w = np.linalg.solve(b, d[ok])
        except np.linalg.LinAlgError:
            w = np.linalg.lstsq(b, d[ok], rcond=None)[0]
        return self.cells[ok].T @ w, self.nodes[ok].T @ w, self.pools[ok].T @ w


def apply(tr: Transport, inc: tuple[np.ndarray, np.ndarray, np.ndarray], space: str = "log",
          limit: float = MAX_INNOVATION, base: float = 0.0) -> float:
    """The increments put into the block's cells, nodes and pools (in log
    space, on the excess over `base`); returns the salt (concentration x m3)
    this added, also counted in `tr.added`."""
    if space not in SPACES:
        raise ValueError(f"no assimilation space {space!r}")
    before = tr.mass()
    dc, dn, dp = (np.asarray(x, dtype=float) for x in inc)
    if space == "log":
        def scaled(c: np.ndarray, d: np.ndarray) -> np.ndarray:
            return np.where(c > base, base + (c - base) * np.exp(np.clip(d, -limit, limit)), c)

        tr.c, tr.cn, tr.cp = scaled(tr.c, dc), scaled(tr.cn, dn), scaled(tr.cp, dp)
    else:
        tr.c, tr.cn, tr.cp = np.maximum(tr.c + dc, 0.0), np.maximum(tr.cn + dn, 0.0), np.maximum(tr.cp + dp, 0.0)
    added = tr.mass() - before
    tr.added += added
    return added


def snapshot(tr: Transport) -> Transport:
    """A copy of the block's state to carry on from (a forecast from a past
    moment, say), sharing its network. Driver-owned land state, when present,
    is copied with its accumulators and clock; branches cannot share it."""
    out = copy.copy(tr)
    for name in ("v", "c", "vp", "cp", "cn", "mix_scheme", "mix_dispersion", "mix_junction"):
        setattr(out, name, getattr(tr, name).copy())
    for name in ("vb", "cb"):
        setattr(out, name, [values.copy() for values in getattr(tr, name)])
    if hasattr(tr, "node_concentration_time"):
        out.node_concentration_time = tr.node_concentration_time.copy()
    # A second forecast must start with the saved tide, even if another
    # branch has already exchanged water at the mouth. Share only geometry.
    if getattr(tr, "tidal_return", None) is not None:
        out.tidal_return = copy.copy(tr.tidal_return)
        out.tidal_return.edge = tr.tidal_return.edge.copy()
    if getattr(tr, "split", None) is not None:
        # Ports and cells are immutable. Activity counters belong to each run.
        out.split = copy.copy(tr.split)
    if getattr(tr, "_land_restart", None) is not None:
        out._land_restart = tr._land_restart.copy()
    return out


def innovation(model: float, measured: float, space: str = "log", base: float = 0.0) -> float:
    """A gauge's innovation from the two means: the log ratio of their excess
    over `base`, or their difference."""
    if space == "log":
        return math.log((measured - base) / (model - base)) if model > base and measured > base else math.nan
    return measured - model


class Assimilation:
    """Analyses made as a run goes (`fdmr_plugins.dsm2.qual_driver.run`'s
    `assimilate`, called after each record's step as (record, block)).

    `points`: the gauges given to the analysis, (name, channel index,
    distance m); `observed`: their readings by the water's record, (records,
    points), NaN where none; `at`: the records after whose step an analysis
    is made; `window`: records before each analysis (that one included)
    whose means are compared; `base`: in log space, the concentration whose
    excess is corrected. Each analysis is logged (`log`)."""

    def __init__(self, net: Network, points: list, observed: np.ndarray, at: list[int], window: int,
                 length: float = LENGTH, ratio: float = RATIO, space: str = "log",
                 min_share: float = MIN_SHARE, max_innovation: float = MAX_INNOVATION,
                 cutoff: float = CUTOFF, gain: Gain | None = None, base: float = 0.0) -> None:
        if space not in SPACES:
            raise ValueError(f"no assimilation space {space!r}")
        if any(p[1] == "pool" for p in points):
            raise ValueError("assimilation gauges must have channel locations")
        self.points = [station(p if len(p) != 3 else (p[0], int(p[1]), float(p[2])), net)
                       for p in points]
        self.observed = np.asarray(observed, dtype=float)
        if self.observed.ndim != 2 or self.observed.shape[1] != len(self.points):
            raise ValueError("the readings need one column per gauge")
        self.at = sorted(int(a) for a in at)
        self._at = set(self.at)
        self.window = max(1, int(window))
        self.space, self.min_share, self.max_innovation = space, float(min_share), float(max_innovation)
        self.base = float(base)
        self.gain = gain or Gain(net, self.points, length, ratio, cutoff)
        self.need = np.zeros(len(self.observed), dtype=bool)  # records sampled for some window
        for a in self.at:
            self.need[max(0, a - self.window + 1): min(len(self.need), a + 1)] = True
        self.model: dict[int, np.ndarray] = {}
        self.log: list[dict] = []

    def __call__(self, r: int, tr: Transport) -> None:
        if 0 <= r < len(self.need) and self.need[r]:
            seen = np.isfinite(self.observed[r])
            if seen.any():
                self.model[r] = np.array([sample(tr, p) if s else np.nan for p, s in zip(self.points, seen)])
        if r in self._at:
            self.analyse(r, tr)

    def innovations(self, r: int) -> tuple[np.ndarray, list[dict]]:
        """Each gauge's innovation for an analysis after record r, and what it came from."""
        rows = [k for k in self.model if r - self.window < k <= r]
        out = np.full(len(self.points), np.nan)
        info = []
        expected = max(1, int(np.isfinite(self.observed[max(0, r - self.window + 1): r + 1]).any(axis=1).sum()))
        for j, point in enumerate(self.points):
            name = point[0]
            m = np.array([self.model[k][j] for k in rows])
            o = np.array([self.observed[k, j] for k in rows])
            both = np.isfinite(m) & np.isfinite(o)
            row = {"name": name, "readings": int(both.sum())}
            if both.sum() >= self.min_share * expected and both.any():
                mm, oo = float(m[both].mean()), float(o[both].mean())
                d = innovation(mm, oo, self.space, self.base)
                ratio = math.log(oo / mm) if mm > 0 and oo > 0 else math.inf  # a fault: the readings themselves
                row.update({"model": round(mm, 2), "measured": round(oo, 2)})
                if abs(ratio) > self.max_innovation:
                    row["left_out"] = "beyond the largest innovation"
                elif not np.isfinite(d):
                    row["left_out"] = "at or below the base"
                else:
                    out[j] = d
                    row["innovation"] = round(d, 6)
            else:
                row["left_out"] = "too few readings"
            info.append(row)
        return out, info

    def analyse(self, r: int, tr: Transport) -> dict:
        d, info = self.innovations(r)
        inc = self.gain.increments(d)
        added = apply(tr, inc, self.space, self.max_innovation if self.space == "log" else math.inf, self.base)
        entry = {"record": int(r), "gauges": info, "used": int(np.isfinite(d).sum()), "salt_added": added}
        self.log.append(entry)
        for k in [k for k in self.model if k <= r - self.window]:  # no later window reaches back past this one's
            if not any(a - self.window < k <= a for a in self.at if a > r):
                del self.model[k]
        return entry
