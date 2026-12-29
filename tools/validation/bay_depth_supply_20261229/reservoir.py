"""Volume along the same graph used in the earlier wave time estimates."""

import csv
import heapq
import itertools
import json
from collections import defaultdict
from functools import lru_cache
from zipfile import ZipFile

from paths import EARLY, EXTRACT, ROOT, digest, topology


@lru_cache
def compiled():
    archive = ROOT / "input/extract.zip"
    assert digest(archive) == EXTRACT
    with ZipFile(archive) as z:
        data = json.loads(z.read("geometry.json"))
    with (EARLY / "aligned-locations.csv").open() as f:
        rows = list(csv.DictReader(f))
    graph = defaultdict(list)
    for element in data["elements"]:
        cid = element["id"]
        length = element["end_m"] - element["start_m"]
        width = element.get("width_m") or 0.0
        a, b = element.get("bottom_m") or [0.0, 0.0]
        points = [(0.0, str(element["up"])), (1.0, str(element["down"]))]
        points.extend(
            (float(r["fraction"]), r["site"]) for r in rows if int(r["channel"]) == cid
        )
        for (x, start), (y, end) in itertools.pairwise(sorted(points)):
            depth = -a - (b - a) * (x + y) / 2.0
            physical = length * (y - x)
            edge = {"channel": cid, "length": physical, "width": width, "depth": depth}
            for u, v in ((start, end), (end, start)):
                graph[u].append((max(0.01, physical), v, edge))
    links, details = topology()
    return graph, links, details["stations"]


@lru_cache
def paths(site):
    graph, links, names = compiled()
    name = names[site]
    dist = {name: 0.0}
    pending = [(0.0, name)]
    routes = {name: []}
    while pending:
        value, at = heapq.heappop(pending)
        if value > dist[at]:
            continue
        for d, other, edge in graph[at]:
            if value + d < dist.get(other, float("inf")):
                dist[other] = value + d
                routes[other] = routes[at] + [edge]
                heapq.heappush(pending, (dist[other], other))
    for target, q in links[name].items():
        assert abs(dist[target] - q["m"]) < 1.0e-5
        assert [r["channel"] for r in routes[target]] == q["channels"]
    return routes


def volume(site, donor):
    _, _, names = compiled()
    path = paths(site)[names[donor]]
    wet = all(x["depth"] > 0 and x["width"] > 0 for x in path if x["length"] > 0)
    value = sum(x["width"] * x["length"] * x["depth"] for x in path)
    return {
        "target": names[site],
        "upstream": names[donor],
        "volume": float(value) if wet and value > 0 else None,
        "parts": path,
    }
