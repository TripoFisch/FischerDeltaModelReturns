"""Geometric access to the New Hope grid. No shared upstream stage imposed downstream."""

import heapq
import json
from pathlib import Path
import sys
import numpy as np
from shapely.geometry import LineString, Point
from fdmr_plugins import flooded
from imagery import KX, KY, where
from imagery import BLOCK, IDS, CORNERS, digest, HERE, root

meta = json.loads((HERE / "stations.json").read_bytes())
site = np.asarray(meta["location"])
station = np.asarray(meta["station"])
scale = np.asarray([KX, KY])
bed = np.asarray(BLOCK.bed)[IDS]
layout = flooded.layout(BLOCK.spec())
assert np.array_equal(layout.cells, IDS)


def network(directory):
    result = {}
    for name in ("mokelumne", "delta"):
        path = directory / (name + ".json")
        raw = json.loads(path.read_bytes())
        distance, i = min(
            (LineString((np.array(line) - site) * scale).distance(Point(0, 0)), i)
            for i, line in enumerate(raw["lines"])
            if len(line) > 1
        )
        element = raw["elements"][i]
        result[name] = dict(
            sha256=digest(path),
            nearest_element=i,
            distance_m=distance,
            element_start_m=element["start_m"],
            element_end_m=element["end_m"],
            channel_id=element.get("id"),
        )
        if name == "delta":
            result[name]["node"] = min(
                raw["nodes"],
                key=lambda n: np.linalg.norm(
                    (np.array([n["lon"], n["lat"]]) - station) * scale
                ),
            )
    return result


def minimum_levels(z, source, a, b):
    """Flood fill by lowest possible maximum path elevation. Missing paths stay infinite."""
    adj = [[] for _ in z]
    for left, right in zip(a, b, strict=True):
        adj[left].append(right)
        adj[right].append(left)
    levels = np.full(len(z), np.inf)
    levels[source] = z[source]
    queue = [(z[source], source)]
    while queue:
        h, k = heapq.heappop(queue)
        if h > levels[k]:
            continue
        for j in adj[k]:
            level = max(h, z[j])
            if level < levels[j]:
                levels[j] = level
                heapq.heappush(queue, (level, j))
    return levels


def calculate(directory):
    net = network(directory)
    node = net["delta"]["node"]["id"]
    dist = np.linalg.norm((CORNERS - site) * scale, axis=1)
    # Require a boundary cell with a missing lateral neighbour. No fictitious
    # river discharge is introduced. This is a potential connection only.
    degree = np.bincount(np.r_[layout.face_a, layout.face_b], minlength=len(IDS))
    j = int(np.argmin(np.where(degree < 4, dist, np.inf)))
    levels = minimum_levels(bed, j, layout.face_a, layout.face_b)
    report = dict(
        geometry=net,
        incident=meta["incident"],
        site=site.tolist(),
        ground_m2=len(IDS) * BLOCK.dx**2,
        nearest_site_cell=int(IDS[j]),
        ground_centre_distance_m=float(dist[j]),
        ground_elevation_m=float(bed[j]),
        maximum_entry_head_m=float(levels[np.isfinite(levels)].max()),
        inaccessible_cells=int(np.isinf(levels).sum()),
        banks={},
        stage_reference={},
    )
    rows = []
    for n, faces, z in BLOCK.breaches:
        f = []
        for (cell, side), h in zip(faces, z, strict=True):
            midpoint = (
                np.array(where(cell))
                + np.array([(-1, 0), (1, 0), (0, -1), (0, 1)][side])
                * 0.5
                * BLOCK.dx
                / scale
            )
            d = float(np.linalg.norm((midpoint - site) * scale))
            f.append(d)
            rows.append((n, h, d))
        report["banks"][str(n)] = dict(
            faces=len(z),
            min_crest_m=min(z),
            max_crest_m=max(z),
            closest_to_site_m=min(f),
        )
    report["nearest_bank_distance_m"] = min(x[2] for x in rows)
    report["within_one_cell"] = sum(1 for x in rows if x[2] <= BLOCK.dx)
    local_crest = report["banks"][str(node)]["min_crest_m"]
    seen = np.load(root / "states.npz", allow_pickle=False)["1986-03-21"][0] == 1
    for when, ft in [
        ("recorded_peak", meta["historical_peak_ft"]),
        ("breach_day_high", meta["days"]["1986-02-20"]["high_ft"]),
        ("breach_day_low", meta["days"]["1986-02-20"]["low_ft"]),
    ]:
        for label, offset in (("adjusted", meta["offset_ft"]), ("raw_stress", 0)):
            h = (ft + offset) * 0.3048
            reached = levels < h
            report["stage_reference"][when + "_" + label] = dict(
                level_m=h,
                nearest_gauge_bank_margin_m=local_crest - h,
                intact_local_open=h > local_crest,
                geometric_reach=int(reached.sum()),
                includes_march_wet=int((reached & seen).sum()),
                also_includes_march_nonwet=int((reached & ~seen).sum()),
            )
    # A channel step and a separate blocked pocket exercise the minimax criterion.
    sample = minimum_levels(np.array([0.0, 4.0, 0.0, 1.0]), 0, [0, 1], [1, 2])
    assert np.array_equal(sample, np.array([0.0, 4.0, 4.0, np.inf]))
    return report


if __name__ == "__main__":
    result = calculate(Path(sys.argv[2]))
    print(json.dumps(result, indent=2))
    (HERE / "path.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
