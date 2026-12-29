"""Independently recover reach distances from a split one-dimensional channel graph."""

import csv
import heapq
import itertools
import json
import os
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from cutoff import VAL, digest, save

ROOT = Path(os.environ["RESEARCH"])
EARLY = VAL / "bay_reaches_20261229"
EXTRACT = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"


def topology():
    path = ROOT / "input" / "extract.zip"
    assert digest(path) == EXTRACT
    with ZipFile(path) as z:
        network = json.loads(z.read("geometry.json"))
    with (EARLY / "aligned-locations.csv").open() as f:
        gauges = list(csv.DictReader(f))
    labels = [r["site"] for r in gauges]
    assert (
        len(labels) == len(set(labels)) == 43
        and labels[5:7] == ["PCT", "CSE"]
        and labels[11] == "MAL"
    )
    graph = defaultdict(list)
    edges = []
    for item in network["elements"]:
        channel = item["id"]
        length = item["end_m"] - item["start_m"]
        points = [(0.0, str(item["up"])), (1.0, str(item["down"]))]
        for r in gauges:
            if int(r["channel"]) == channel:
                points.append((float(r["fraction"]), r["site"]))
        points.sort()
        a, b = item.get("bottom_m") or (0.0, 0.0)
        for (x, up), (y, dn) in itertools.pairwise(points):
            dist = max(0.01, length * (y - x))
            bed = -(a + (b - a) * (x + y) * 0.5)
            for src, dst in [(up, dn), (dn, up)]:
                graph[src].append((dist, dst, bed, channel))
            edges.append((up, dn, dist))

    def shortest(start):
        d = {start: 0.0}
        paths = {start: []}
        queue = [(0.0, start)]
        while queue:
            length, here = heapq.heappop(queue)
            if length > d[here]:
                continue
            for dist, dst, bed, ch in graph[here]:
                if length + dist < d.get(dst, np.inf):
                    d[dst] = length + dist
                    paths[dst] = paths[here] + [(dist, bed, ch)]
                    heapq.heappush(queue, (d[dst], dst))
        return paths

    paths = {label: shortest(label) for label in labels}
    link = {}
    for origin in labels:
        link[origin] = {}
        for destination in labels:
            if origin == destination or destination not in paths[origin]:
                continue
            p = paths[origin][destination]
            d = sum(x for x, h, c in p)
            wet = all(h > 0 for x, h, c in p)
            # Reference depth reproducing the piecewise long-wave delay.
            equiv = (d / sum(x / np.sqrt(h) for x, h, c in p)) ** 2 if wet else None
            link[origin][destination] = {
                "m": d,
                "depth": equiv,
                "channels": [c for x, h, c in p],
            }
    checks = []
    with (EARLY / "aligned-edges.csv").open() as f:
        for r in csv.DictReader(f):
            if r["case"] == "oct03" and r["metric"] == "path":
                a, b = r["target"], r["donor"]
                checks.append(abs(link[a][b]["m"] - float(r["path_m"])))
    summary = {
        "geometry": EXTRACT,
        "n_edges": len(edges),
        "stations": labels,
        "checked": len(checks),
        "max_m": max(checks),
        "earlier": digest(EARLY / "aligned-locations.csv"),
        "cover": sum(len(v) for v in link.values()),
        "port": link["PCT"]["MAL"],
        "collinsville": link["MAL"]["CSE"],
    }
    return link, summary


if __name__ == "__main__":
    save("paths", topology()[1])
