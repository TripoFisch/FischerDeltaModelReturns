"""Reconstruct channel distances independently of any measured salt signal."""

import csv
import hashlib
import heapq
import itertools
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

VAL = Path(__file__).resolve().parent.parent
OLD = VAL / "bay_reaches_20261229"
META = VAL / "delta_turner_maps_20261230/map.json"
SUPPORT = VAL / "salt_front_diagnosis_20261230/support.csv"
CHAINS = {
    "west": "PCT MAL CSE",
    "sacramento": "CSE SSI EMM RVB LIB SRH",
    "san_joaquin": "CSE ANH JER FAL PPT",
    "suisun": "GZL HUN MSL NSL BDL",
    "south": "JER OBI HOL ORI OH4 VCU",
    "turner": "FAL TRN VIC",
    "direct": "CSE EMM",
}


def digest(p):
    with p.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def graph(elements, sites):
    insert = defaultdict(list)
    for m in sites:
        insert[int(m["channel"])].append((float(m["fraction"]), m["site"]))
    edges = defaultdict(list)
    for r in elements:
        chan = r["id"]
        points = [
            (0.0, "j" + str(r["up"])),
            *insert.pop(chan, []),
            (1.0, "j" + str(r["down"])),
        ]
        points.sort(key=lambda pair: (pair[0], not pair[1].startswith("j")))
        length = r["end_m"] - r["start_m"]
        assert length > 0
        for (a, u), (b, v) in itertools.pairwise(points):
            assert 0 <= a <= b <= 1
            cost = max(0.01, (b - a) * length)
            edges[u].append((v, cost, chan))
            edges[v].append((u, cost, -chan))
    assert not insert
    return edges


def paths(edges, start):
    queue = [(0.0, start, ())]
    visited = {}
    while queue:
        total, u, route = heapq.heappop(queue)
        if u in visited:
            continue
        visited[u] = (total, route)
        for v, w, step in edges[u]:
            if v not in visited:
                next_route = route if route and route[-1] == step else (*route, step)
                heapq.heappush(queue, (total + w, v, next_route))
    return visited


def table(path):
    with path.open() as src:
        return list(csv.DictReader(src))


def resolve(file):
    assert digest(file) == json.loads(META.read_bytes())["archive_sha256"]
    with zipfile.ZipFile(file) as z:
        elements = json.loads(z.read("geometry.json"))["elements"]
    loc = OLD / "aligned-locations.csv"
    archive = OLD / "aligned-edges.csv"
    samples = table(loc)
    support = {r["site"]: r for r in table(SUPPORT)}
    edges = graph(elements, samples)
    allpaths = {m["site"]: paths(edges, m["site"]) for m in samples}
    assert len(allpaths) == 43 and set(allpaths) == set(support)
    count = 0
    for e in table(archive):
        d = allpaths[e["target"]][e["donor"]][0]
        assert abs(d - float(e["path_m"])) < 1.0e-4, (
            e["target"],
            e["donor"],
            d,
            e["path_m"],
        )
        count += 1
    rows = []
    for label, line in CHAINS.items():
        stops = line.split()
        for u, v in itertools.pairwise(stops):
            length, ids = allpaths[u][v]
            flags = []
            for s in (u, v):
                r = support[s]
                if not r["nearest_channel"]:
                    flags.append(s + " no anchor")
                elif r["nearest_channel"] != r["channel"]:
                    flags.append(s + " alternate axis")
                elif abs(float(r["along_hydraulic_m"])) > 500:
                    flags.append(s + " offset")
            rows.append(
                {
                    "group": label,
                    "a": u,
                    "b": v,
                    "metres": round(length, 2),
                    "channels": list(ids),
                    "flags": flags,
                }
            )
    return {
        "inputs": {p.name: digest(p) for p in (loc, archive, file, SUPPORT)},
        "matches": count,
        "routes": rows,
    }


if __name__ == "__main__":
    print(json.dumps(resolve(Path(sys.argv[1])), indent=1))
