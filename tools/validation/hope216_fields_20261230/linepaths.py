"""Audit geometric reachability without turning undocumented crossings into culverts."""

from collections import defaultdict
from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import combinations
import shapely
from shapely.geometry import LineString
from shapely.ops import substring


@dataclass
class Path:
    distance: float
    max_gap: float
    joins: int
    pieces: list
    spans: list


def graph(paths, start, point, sinks, tolerance, planar=False):
    """Measure an undirected potential watercourse. Direction and control must come from elsewhere."""
    if (
        tolerance < 0
        or start in sinks
        or not paths
        or not sinks
        or any(
            g.is_empty or g.length <= 0 or g.geom_type != "LineString" for g in paths
        )
    ):
        raise ValueError("Distinct source and receiving paths required")
    nodes = [{0.0, p.length} for p in paths]
    origin = start, float(paths[start].project(point))
    nodes[start].add(origin[1])
    links = defaultdict(list)

    def connect(a, b, cost):
        links[a].append((cost, b))
        links[b].append((cost, a))

    def add(i, u, j, v):
        a = float(u)
        b = float(v)
        gap = paths[i].interpolate(a).distance(paths[j].interpolate(b))
        if gap <= tolerance + 1.0e-7:
            nodes[i].add(a)
            nodes[j].add(b)
            connect((i, a), (j, b), float(gap))

    for i, j in combinations(range(len(paths)), 2):
        a, b = paths[i], paths[j]
        if a.distance(b) > tolerance + 1.0e-7:
            continue
        for u in (0.0, a.length):
            for v in (0.0, b.length):
                add(i, u, j, v)
        if planar:
            for p in shapely.get_parts(a.intersection(b)):
                if p.geom_type == "Point":
                    add(i, a.project(p), j, b.project(p))
                elif p.geom_type == "LineString" and not p.is_empty:
                    for q in (p.interpolate(0), p.interpolate(p.length)):
                        add(i, a.project(q), j, b.project(q))
    for k, entries in enumerate(nodes):
        stops = sorted(entries)
        for a, b in zip(stops, stops[1:]):
            connect((k, a), (k, b), b - a)
    dist = {origin: 0.0}
    previous = {}
    queue = [(0.0, origin)]
    while queue:
        total, u = heappop(queue)
        if total > dist[u]:
            continue
        if u[0] in sinks:
            segments = []
            gaps = []
            changes = []
            while u != origin:
                v = previous[u]
                i, x = v
                j, y = u
                if i == j:
                    g = substring(paths[i], x, y)
                else:
                    g = LineString([paths[i].interpolate(x), paths[j].interpolate(y)])
                    gaps.append(g.length)
                    changes.append((i, j))
                if g.length > 0:
                    segments.append(g)
                u = v
            assert abs(sum(g.length for g in segments) - total) < 1.0e-5
            return Path(
                total, max(gaps, default=0.0), len(gaps), segments[::-1], changes[::-1]
            )
        for w, v in links[u]:
            new = total + w
            if new < dist.get(v, float("inf")):
                dist[v] = new
                previous[v] = u
                heappush(queue, (new, v))
    return None


def checks():
    a = LineString([(0, 0), (20, 0)])
    b = LineString([(10, -4), (10, 6)])
    c = LineString([(22, 0), (25, 0)])
    d = LineString([(21, 1), (24, 2)])
    origin = a.interpolate(2.0)
    assert graph([a, b], 0, origin, {1}, 1.0) is None
    assert graph([a, b], 0, origin, {1}, 1.0, True).distance == 8
    assert graph([a, c], 0, origin, {1}, 1.0) is None
    assert graph([a, c], 0, origin, {1}, 2.0).distance == 20
    assert graph([a, d], 0, origin, {1}, 1.0) is None
    assert graph([c, a], 1, origin, {0}, 2.0).distance == 20
    assert (
        graph([LineString(list(a.coords)[::-1]), c], 0, origin, {1}, 2.0).distance == 20
    )
    return dict(planar=True, disconnected=True, diagonal=True, order=True, reverse=True)
