"""A documented release traced back from the stations that saw it (#196).

The viewer's "Where did this come from?" runs the published flows backward
in the browser (`fdmr_compute::backtrace`). This runs the same engine on a
published network reach from Python (`fdmr_py.NetworkParcels`), so that a
past release, rebuilt on that year's flows, can be traced back from where it
was measured and scored:

- **forward**, from the release, the dye's arrival at each station, against
  when it was measured there (do the flows carry it right?);
- **back**, from each station at the times it was measured there, weighted by
  what was measured:
  - *the time*: when the water traced back passed the release place
    (`density_at`: the share of the parcels within `WINDOW_M` of it, each
    hour), its peak and its centre against the release time;
  - *the place*: where the water traced back was at the release time, as the
    distance along the channels from the release place (`along`), its
    median and the share within a few kilometres;
  - *the source*: the share booked to each inflow by the end.

A single release seen at stations downstream of it fixes the place given the
time and the time given the place, not both: water at a station at one time
was all along its path at earlier times (the README of
tools/validation/backtrace says how this is scored, and why).
"""

from __future__ import annotations

import heapq
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# The viewer's network dispersion, m2/s (ui/src/compute/worker.ts NETWORK_DISPERSION).
DISPERSION = 50.0
# How near the release place the water traced back counts as there, m.
WINDOW_M = 1000.0
EARTH_M = 6_371_000.0


@dataclass
class Reach:
    """A published network reach (docs/format.md): its geometry and day files."""

    geometry: dict
    folder: Path
    up: list[int]
    down: list[int]
    length: list[float]
    nodes: int
    sea: list[int]
    pools: int
    link_pool: list[int]
    link_node: list[int]
    days: list[str] = field(default_factory=list)

    @property
    def channels(self) -> int:
        return len(self.up)


def load_reach(geometry: Path, folder: Path) -> Reach:
    """A network reach from its geometry file and its folder of day files,
    indexed as the viewer indexes it (ui/src/compute/worker.ts loadNetwork)."""
    g = json.loads(Path(geometry).read_text(encoding="utf-8"))
    node_ix = {n["id"]: i for i, n in enumerate(g["nodes"])}
    pool_ix = {p["id"]: i for i, p in enumerate(g.get("pools") or [])}
    links = g.get("links") or []
    days = sorted(p.name[: -len(".fdf")] for p in Path(folder).glob("*.fdf") if p.name.count(".") == 1)
    return Reach(
        geometry=g, folder=Path(folder),
        up=[node_ix.get(e["up"], 0) for e in g["elements"]],
        down=[node_ix.get(e["down"], 0) for e in g["elements"]],
        length=[float(e["end_m"]) for e in g["elements"]],
        nodes=len(g["nodes"]),
        sea=[i for i, n in enumerate(g["nodes"]) if n.get("kind") == "stage_boundary"],
        pools=len(pool_ix),
        link_pool=[pool_ix.get(lk["pool"], 0) for lk in links],
        link_node=[node_ix.get(lk["node"], 0) for lk in links],
        days=days,
    )


def engine(reach: Reach, start: float, seed: int, dispersion: float = DISPERSION):
    """The network engine at `start` (s), every day file loaded."""
    import fdmr_py

    e = fdmr_py.NetworkParcels(reach.up, reach.down, reach.length, reach.nodes, reach.sea, reach.pools,
                               reach.link_pool, reach.link_node, float(start), int(seed), float(dispersion))
    for d in reach.days:
        e.load_channels(str(reach.folder / f"{d}.fdf"))
        e.load_nodes(str(reach.folder / f"{d}.nodes.fdf"))
        if reach.link_pool:
            e.load_links(str(reach.folder / f"{d}.links.fdf"))
    return e


def locate(reach: Reach, lon: float, lat: float) -> tuple[int, float, float]:
    """The channel nearest (lon, lat), the fraction along it (0 at its upstream
    junction, by its drawn line) and how far the point is from it, m."""
    k = math.cos(math.radians(lat))
    best = (math.inf, 0, 0.0)
    for c, line in enumerate(reach.geometry["lines"]):
        p = np.array([((x - lon) * k, y - lat) for x, y in line]) * math.radians(1) * EARTH_M
        if len(p) < 2:
            continue
        a, b = p[:-1], p[1:]
        ab = b - a
        seg = np.hypot(ab[:, 0], ab[:, 1])
        s = np.clip(-(a * ab).sum(axis=1) / np.maximum(seg**2, 1e-9), 0.0, 1.0)
        q = a + ab * s[:, None]
        d = np.hypot(q[:, 0], q[:, 1])
        i = int(np.argmin(d))
        if d[i] < best[0]:
            total = float(seg.sum())
            along = float(seg[:i].sum() + s[i] * seg[i])
            best = (float(d[i]), c, along / total if total > 0 else 0.5)
    return best[1], best[2], best[0]


class Along:
    """Distances along the channels, m, from a point (channel `c`, `fraction`
    along it): every way water can go, either direction, pools included."""

    def __init__(self, reach: Reach, c: int, fraction: float):
        self.reach, self.c, self.f = reach, c, fraction
        n = reach.nodes + reach.pools
        adj: list[list[tuple[int, float]]] = [[] for _ in range(n)]
        for i, (u, v, L) in enumerate(zip(reach.up, reach.down, reach.length)):
            adj[u].append((v, L))
            adj[v].append((u, L))
        for q, j in zip(reach.link_pool, reach.link_node):
            adj[reach.nodes + q].append((j, 0.0))
            adj[j].append((reach.nodes + q, 0.0))
        d = np.full(n, np.inf)
        L = reach.length[c]
        heap = [(fraction * L, reach.up[c]), ((1 - fraction) * L, reach.down[c])]
        while heap:
            dist, u = heapq.heappop(heap)
            if dist >= d[u]:
                continue
            d[u] = dist
            for v, w in adj[u]:
                if dist + w < d[v]:
                    heapq.heappush(heap, (dist + w, v))
        self.node = d

    def of(self, el, fr) -> np.ndarray:
        """The distance of each place (channel or pool index, fraction), m."""
        el, fr = np.asarray(el, dtype=np.int64), np.asarray(fr, dtype=np.float64)
        r = self.reach
        n = r.channels
        out = np.full(len(el), np.inf)
        ch = el < n
        if ch.any():
            c = el[ch]
            L = np.asarray(r.length)[c]
            up, down = np.asarray(r.up)[c], np.asarray(r.down)[c]
            d = np.minimum(self.node[up] + fr[ch] * L, self.node[down] + (1 - fr[ch]) * L)
            same = c == self.c
            d[same] = np.minimum(d[same], np.abs(fr[ch][same] - self.f) * L[same])
            out[ch] = d
        pool = ~ch
        if pool.any():
            out[pool] = self.node[r.nodes + (el[pool] - n)]
        return out


def forward(reach: Reach, at: tuple[int, float], start: float, until: float, step: float,
            stations: dict[str, tuple[int, float]], parcels: int = 4000, seed: int = 1997,
            window_m: float = WINDOW_M) -> dict:
    """Release at `at` at `start`; each station's share of the parcels within
    `window_m` of it, every `step` s to `until`: its modelled passage."""
    e = engine(reach, start, seed)
    e.add_release(at[0], at[1], start, 1.0, parcels)
    near = {k: Along(reach, *p) for k, p in stations.items()}
    times, shares = [], {k: [] for k in stations}
    t = start
    while t <= until:
        e.step_to(t)
        el, fr = e.parcels()
        times.append(t)
        for k, a in near.items():
            shares[k].append(float((a.of(el, fr) <= window_m).sum()) / parcels)
        t += step
    return {"t": times, "share": shares}


def passage(times, shares) -> dict:
    """A passage's peak time, its centre (the share-weighted mean time) and
    its first time above a twentieth of its peak; None where nothing passed."""
    t, s = np.asarray(times, dtype=float), np.asarray(shares, dtype=float)
    if not len(s) or s.max() <= 0:
        return {"peak": None, "centre": None, "first": None, "peak_share": 0.0}
    return {"peak": float(t[int(np.argmax(s))]), "centre": float((t * s).sum() / s.sum()),
            "first": float(t[np.argmax(s >= s.max() / 20)]), "peak_share": float(s.max())}


def back(reach: Reach, at: tuple[int, float], seen: float, until: float, step: float, release: Along,
         parcels: int = 4000, seed: int = 2031, window_m: float = WINDOW_M, keep: float | None = None) -> dict:
    """Trace back from `at` at time `seen` to `until`, every `step` s: the
    share of the parcels within `window_m` of the release place (`release`),
    the distance of every parcel from it at `keep` (a time, s, on a step),
    and the share booked to each source."""
    e = engine(reach, seen, seed)
    e.add_release(at[0], at[1], seen, 1.0, parcels)
    times, shares = [], []
    kept = None
    t = seen
    while t >= until:
        e.step_back_to(t)
        el, fr = e.parcels()
        times.append(t)
        d = release.of(el, fr)
        shares.append(float((d <= window_m).sum()) / parcels)
        if keep is not None and kept is None and t <= keep + 1e-6:
            kept = d
        t -= step
    sources: dict[int, float] = {}
    for node, _, mass in e.came_from():
        sources[node] = sources.get(node, 0.0) + mass
    return {"t": times, "share": shares, "distances_at_keep": kept, "sources": sources,
            "in_water": e.mass_in_water()}


def footprint(distances: np.ndarray | None, parcels: int, within_m: tuple[float, ...] = (2000.0, 5000.0)) -> dict:
    """Where the water traced back was at the release time: the median
    distance of the parcels still in the water from the release place, m, and
    the share of all the parcels within each distance."""
    if distances is None or not len(distances):
        return {"median_m": None, **{f"within_{int(w)}_m": 0.0 for w in within_m}, "in_water": 0.0}
    d = np.asarray(distances)
    return {"median_m": float(np.median(d)), **{f"within_{int(w)}_m": float((d <= w).sum()) / parcels for w in within_m},
            "in_water": len(d) / parcels}


def hourly(samples: list[tuple[float, float]], step: float = 3600.0) -> list[tuple[float, float]]:
    """A passage measured at (time s, value), drawn straight between its
    samples onto whole `step`s, the empty ones left out: the times to trace
    back from and their weights."""
    s = sorted(samples)
    t = np.array([a for a, _ in s], dtype=float)
    v = np.array([b for _, b in s], dtype=float)
    grid = np.arange(math.ceil(t[0] / step) * step, t[-1] + 1e-6, step)
    w = np.interp(grid, t, v)
    return [(float(a), float(b)) for a, b in zip(grid, w) if b > 0]


def from_curve(times, shares, step: float = 3600.0, least: float = 0.05, most: int = 72) -> list[tuple[float, float]]:
    """A modelled passage (`forward`'s shares) as times to trace back from and
    their weights: every whole `step` at which it is at least `least` of its
    peak, at most `most` of them, spread evenly."""
    t, s = np.asarray(times, dtype=float), np.asarray(shares, dtype=float)
    if not len(s) or s.max() <= 0:
        return []
    keep = [(float(a), float(b)) for a, b in zip(t, s) if abs(a / step - round(a / step)) < 1e-9 and b >= least * s.max()]
    if len(keep) > most:
        keep = [keep[round(i * (len(keep) - 1) / (most - 1))] for i in range(most)]
    return keep


def weighted(parts: list[tuple[float, dict]]) -> dict:
    """Backward results from several times at one station, weighted by what
    was measured at each: the shares at the release place summed on a common
    clock, the footprint's numbers averaged."""
    total = sum(w for w, _ in parts) or 1.0
    clock: dict[float, float] = {}
    for w, r in parts:
        for t, s in zip(r["t"], r["share"]):
            clock[t] = clock.get(t, 0.0) + w / total * s
    times = sorted(clock)
    out = {"t": times, "share": [clock[t] for t in times]}
    keys = [k for k in parts[0][1]["footprint"] if isinstance(parts[0][1]["footprint"][k], float)]
    out["footprint"] = {k: (sum(w * r["footprint"][k] for w, r in parts if r["footprint"][k] is not None) / total
                            if all(r["footprint"][k] is not None for _, r in parts) else None) for k in keys}
    srcs: dict[int, float] = {}
    for w, r in parts:
        for k, v in r["sources"].items():
            srcs[k] = srcs.get(k, 0.0) + w / total * v
    out["sources"] = srcs
    return out
