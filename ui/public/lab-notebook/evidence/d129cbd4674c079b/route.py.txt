"""Trace directed ditch paths without turning unmapped crossings into junctions."""

from collections import defaultdict, Counter
from heapq import heapify, heappop, heappush
from pathlib import Path
import math
import sys
import json

import numpy as np
from scipy import ndimage
import rasterio
from rasterio.features import rasterize
from shapely.geometry import Point, shape, LineString

from address import HERE, digest, query
from receivers import load
from frame import inside, index, z, imagery
from terrain import active


def receiver(name):
    return bool(
        name
        and (
            name == "Beaver Slough"
            or name == "Mokelumne River"
            or name.endswith(" Mokelumne River")
        )
    )


def key(xy):
    # Only shared endpoints join independent features. Rounding removes
    # centimetre noise. Crossing lines or merely adjacent samples do not join.
    return tuple(round(v, 7) for v in xy[:2])


def corridor(vertices, transform, height, width):
    """Cells crossed for nonzero distance along each segment, in line order."""
    points = [(~transform) * tuple(p[:2]) for p in vertices]

    def cell(x, y):
        return int(y) * width + int(x) if 0 <= x < width and 0 <= y < height else -1

    pixels = [cell(*points[0])]
    for (x, y), (u, v) in zip(points, points[1:]):
        trials = [0.0, 1.0]
        for a, b in ((x, u), (y, v)):
            if a == b:
                continue
            trials.extend(
                (s - a) / (b - a)
                for s in range(math.floor(min(a, b)) + 1, math.ceil(max(a, b)))
            )
        trials.sort()
        for start, stop in zip(trials, trials[1:]):
            if stop - start < 1e-12:
                continue
            t = (start + stop) / 2
            node = cell(x + t * (u - x), y + t * (v - y))
            if node != pixels[-1]:
                pixels.append(node)
    last = cell(*points[-1])
    if last != pixels[-1] or len(pixels) == 1:
        pixels.append(last)
    return pixels


def levels(beds, links, outlets, unknown):
    """Route backwards from receivers. One-way lines stay one-way."""
    upstream = defaultdict(list)
    for a, b, direction in links:
        if direction == 1:
            upstream[b].append(a)
        elif unknown and direction == 0:
            upstream[b].append(a)
            upstream[a].append(b)
    result = [math.inf] * len(beds)
    heap = []
    for v in outlets:
        result[v] = beds[v]
        heap.append((beds[v], v))
    heapify(heap)
    while heap:
        cost, v = heappop(heap)
        if cost > result[v]:
            continue
        for u in upstream[v]:
            rise = max(cost, beds[u])
            if rise < result[u]:
                result[u] = rise
                heappush(heap, (rise, u))
    return np.asarray(result)


def spread(bed, ground, drain_threshold):
    """Least high point along a face-connected path followed by a ditch path.

    The downstream part can impose a positive threshold at a ditch contact.
    A lower nearby receiver may still offer an easier overland route.
    """
    ar = np.pad(np.where(ground, bed, np.inf), 1, constant_values=np.inf)
    lower = np.pad(np.where(ground, drain_threshold, np.inf), 1, constant_values=np.inf)
    envelope = lower.ravel().tolist()
    elevations = ar.ravel().tolist()
    queue = [(envelope[p], p) for p in np.flatnonzero(np.isfinite(lower)).tolist()]
    heapify(queue)
    offsets = (-ar.shape[1], ar.shape[1], -1, 1)
    while queue:
        x, k = heappop(queue)
        if x > envelope[k]:
            continue
        for d in offsets:
            other = k + d
            high = max(x, elevations[other])
            if high < envelope[other]:
                envelope[other] = high
                heappush(queue, (high, other))
    return np.asarray(envelope).reshape(ar.shape)[1:-1, 1:-1]


def check():
    edges = [(0, 1, 1), (1, 2, 1), (3, 1, 0)]
    terrain = [1.0, 3.0, 0.0, 0.0, 4.0]
    np.testing.assert_array_equal(
        levels(terrain, edges, [2], False), [3.0, 3.0, 0.0, np.inf, np.inf]
    )
    np.testing.assert_array_equal(
        levels(terrain, edges, [2], True), [3.0, 3.0, 0.0, 3.0, np.inf]
    )
    np.testing.assert_array_equal(
        levels(terrain, edges, [0], True), [1.0, np.inf, np.inf, np.inf, np.inf]
    )
    f = np.array([[1.0, 0.0, 2.0, 0.0]])
    targets = np.array([[5.0, np.inf, np.inf, 1.0]])
    np.testing.assert_array_equal(
        spread(f, np.ones_like(f, bool), targets), [[2.0, 2.0, 2.0, 1.0]]
    )
    np.testing.assert_array_equal(
        spread(f, np.array([[True, False, True, True]]), targets),
        [[5.0, np.inf, 2.0, 1.0]],
    )
    unit = rasterio.Affine.identity()
    assert corridor([(0.5, 1.5), (3.5, 1.5)], unit, 4, 4) == [4, 5, 6, 7]
    assert corridor([(3.5, 1.5), (0.5, 1.5)], unit, 4, 4) == [7, 6, 5, 4]
    assert corridor([(-1.0, 0.25), (2.5, 0.25)], unit, 4, 4) == [-1, 0, 1, 2]
    assert corridor([(0.25, 0.25), (2.5, 2.5)], unit, 4, 4) == [0, 5, 10]


def trace(prior, folder):
    check()
    records, report = query(prior, folder)
    areas, polys = load(folder)
    assert report == json.loads((HERE / "source.json").read_bytes())
    assert polys == json.loads((HERE / "water.json").read_bytes())
    shape_z = z.shape
    with rasterio.open(imagery.root / "terrain.tif") as raster:
        transform = raster.transform
    streams = [
        r for r in records.values() if r["ftype"] != 336 and receiver(r["gnis_name"])
    ]
    named = {
        key(p)
        for row in streams
        for p in [row["geom"]["coordinates"][0], row["geom"]["coordinates"][-1]]
    }
    river_shapes = [
        shape(p) for name, group in areas.items() if receiver(name) for p in group
    ]
    other_shapes = [
        shape(p) for name, group in areas.items() if not receiver(name) for p in group
    ]
    # A polygon crossed by a named stream is still an indirect geometric
    # association. Keep it separate from direct receiving-water contact.
    indirect = [
        p
        for p in other_shapes
        if any(p.intersects(LineString(s["geom"]["coordinates"])) for s in streams)
    ]
    external = ~ndimage.binary_fill_holes(active)
    hole = ~external & ~active
    gids = []
    junction = {}
    arcs = []
    named_nodes = set()
    indirect_nodes = set()
    departures = set()
    by_direction = Counter()
    cross = Counter()
    terrain = z.ravel()

    def add(p, xy=None):
        k = key(xy) if xy is not None else None
        if k in junction:
            assert gids[junction[k]] == p
            return junction[k]
        j = len(gids)
        gids.append(p)
        if k is not None:
            junction[k] = j
            if p >= 0 and external.flat[p]:
                if k in named or any(poly.covers(Point(xy)) for poly in river_shapes):
                    named_nodes.add(j)
                if any(poly.covers(Point(xy)) for poly in indirect):
                    indirect_nodes.add(j)
        return j

    shapes = []
    for row in records.values():
        if row["ftype"] != 336:
            continue
        assert row["geom"]["type"] == "LineString" and row["flowdir"] in (0, 1)
        shapes.append(row["geom"])
        xy = row["geom"]["coordinates"]
        pp = corridor(xy, transform, *shape_z)
        if any(p >= 0 and inside.flat[p] for p in pp):
            by_direction[str(row["flowdir"])] += 1
        v = [
            add(p, xy[0] if i == 0 else xy[-1] if i == len(pp) - 1 else None)
            for i, p in enumerate(pp)
        ]
        for a, b in zip(v, v[1:]):
            x, y = gids[a], gids[b]
            if x < 0 or y < 0:
                continue
            arcs.append((a, b, row["flowdir"]))
            for u, w in [(x, y), (y, x)]:
                if active.flat[u] and external.flat[w]:
                    departures.add((u, w))
                if active.flat[u] and hole.flat[w]:
                    cross["hole_transitions"] += 1
    all_lines = (
        rasterize(
            shapes, out_shape=shape_z, transform=transform, all_touched=True
        ).astype(bool)
        & inside
    )
    positions = np.asarray(gids)
    bed = [float(terrain[p]) if p >= 0 else math.inf for p in gids]
    outside = np.flatnonzero((positions >= 0) & external.ravel()[positions]).tolist()
    scores = dict(
        source=digest(HERE / "source.json"),
        receivers=digest(HERE / "water.json"),
        active_lines_by_direction=dict(by_direction),
        unique_exterior_crossings=len(departures),
        hole_transitions=cross["hole_transitions"],
        direct_exterior_nodes=len(named_nodes),
        indirect_exterior_nodes=len(indirect_nodes),
        outside_nodes=len(outside),
        all_contact_pixels=int(all_lines.sum()),
        all_contact_cells=int(len(np.unique(index[all_lines]))),
        cases={},
    )
    # Test ideal lift after the last crossing only. Require a separate path
    # through the exterior reaching a candidate receiving polygon. A route
    # cannot acquire this status by leaving the mask briefly and re-entering.
    is_external = (positions >= 0) & external.ravel()[positions]
    exterior_links = [
        (a, b, d) for a, b, d in arcs if is_external[a] and is_external[b]
    ]
    exterior_ok = np.isfinite(
        levels(bed, exterior_links, named_nodes | indirect_nodes, True)
    )
    inner = []
    lift_roots = set()
    for a, b, d in arcs:
        if active.flat[gids[a]] and active.flat[gids[b]]:
            inner.append((a, b, d))
        if active.flat[gids[a]] and exterior_ok[b]:
            lift_roots.add(a)
        if active.flat[gids[b]] and exterior_ok[a] and d == 0:
            lift_roots.add(b)
    scores["exterior_reachable_lift_pixels"] = int(len({gids[n] for n in lift_roots}))
    scores["lowest_lift_contact_m"] = (
        float(min(bed[n] for n in lift_roots)) if lift_roots else None
    )
    scores["highest_lift_contact_m"] = (
        float(max(bed[n] for n in lift_roots)) if lift_roots else None
    )
    results = {}
    for name, unknown, exits in [
        ("directed", False, named_nodes),
        ("directed_edge", False, outside),
        ("possible_named", True, named_nodes),
        ("possible_water", True, named_nodes | indirect_nodes),
        ("possible_lift", True, lift_roots),
        ("possible_edge", True, outside),
    ]:
        route = levels(bed, inner if name == "possible_lift" else arcs, exits, unknown)
        to = np.full(shape_z, np.inf)
        valid = (positions >= 0) & np.isfinite(route)
        np.minimum.at(to.ravel(), positions[valid], route[valid])
        to[~inside] = np.inf
        mask = np.isfinite(to)
        assert not np.any(mask & ~all_lines)
        stats = dict(
            contact_pixels=int(mask.sum()),
            contact_cells=int(len(np.unique(index[mask]))),
        )
        if mask.any():
            stats.update(
                minimum_path_high_m=float(to[mask].min()),
                median_path_high_m=float(np.median(to[mask])),
                median_rise_m=float(np.median(to[mask] - z[mask])),
            )
            results[name] = to
        scores["cases"][name] = stats
    return scores, all_lines, results


if __name__ == "__main__":
    print(trace(Path(sys.argv[2]), Path(sys.argv[3]))[0])
