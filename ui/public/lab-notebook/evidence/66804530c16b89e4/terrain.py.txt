"""Trace the surveyed bed and configured faces on the native 99.9 m cells."""

import hashlib
import heapq
import json
import tomllib
from pathlib import Path

import numpy as np
from fdmr_plugins.flooded import KX, KY
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions" / "sf-bay-delta"
KEY = "mccormack_williamson"


def load():
    pool = REGION / "tidal_pools.toml"
    p = tomllib.loads(pool.read_text())["pool"][KEY]
    ground = REGION / p["ground"]
    data = json.loads(ground.read_bytes())
    nx, ny, dx = (data[k] for k in ("nx", "ny", "dx"))
    bed = np.array(data["bed"], dtype=float)
    valid = np.flatnonzero(np.isfinite(bed))
    index = {idx: i for i, idx in enumerate(valid)}
    assert len(bed) == nx * ny and len(valid) == 627
    ij = np.column_stack([valid % nx, valid // nx])
    origin = np.array([data["lon0"], data["lat0"]])
    scale = np.array([KX, KY])
    xy = origin + dx * (ij + 0.5) / scale
    meta = {
        "inputs": {
            f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in (ground, pool)
        },
        "cells": len(valid),
        "initial": float(p["start_m"]["value"]),
        "dx": dx,
        "openings": [],
    }
    queue = []
    for face in p["opening"]:
        at = np.array([face["at"]["lon"], face["at"]["lat"]])
        d, i = cKDTree((xy - at) * scale).query([0.0, 0.0], k=2)
        chosen = int(i[0])
        row = {
            "node": face["node"],
            "cell": int(valid[chosen]),
            "offset": d.round(3).tolist(),
            "crest": face["crest_m"],
        }
        meta["openings"].append(row)
        queue.append((chosen, float(face["crest_m"])))

    def propagate(spill):
        rank = np.full(len(valid), np.inf)
        active = []
        for i, sill in queue:
            init = max(sill, bed[valid[i]]) if spill else 0
            if rank[i] > init:
                rank[i] = init
                heapq.heappush(active, (init, i))
        while active:
            d, i = heapq.heappop(active)
            if d > rank[i]:
                continue
            v = valid[i]
            for j in (v - 1, v + 1, v - nx, v + nx):
                if j not in index or abs(j % nx - v % nx) > 1:
                    continue
                alt = max(d, bed[j]) if spill else d + dx
                if alt < rank[index[j]]:
                    rank[index[j]] = alt
                    heapq.heappush(active, (alt, index[j]))
        return rank

    spill = propagate(True)
    distance = propagate(False)
    z = bed[valid]
    meta.update(
        unreachable=int((~np.isfinite(spill)).sum()),
        below_initial=int((z <= meta["initial"]).sum()),
        connected_initial=int((spill <= meta["initial"]).sum()),
    )
    return xy, ij, z, spill, distance, meta


if __name__ == "__main__":
    print(json.dumps(load()[-1], indent=1))
