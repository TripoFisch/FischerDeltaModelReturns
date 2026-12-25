"""Represent each harbour complex as multiple inlets sharing the same surveyed area."""

import json
import math

from support import ROOT


def connect(cells, faces, layout):
    inventory = json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())[
        "pools"
    ]
    length = cells[0][-1]
    total = 0
    for site, station in (("botlek", 16866), ("city", 25323)):
        pool = next(p for p in inventory if p["id"] == site + "-harbours")
        node = int(station / length)
        offsets = [0]
        if layout in (site, "close", "even", "compact", "wide", "outer"):
            step = {"close": 1, "compact": 2, "even": 2, "wide": 4, "outer": 3}.get(
                layout, 3
            )
            offsets = [-step, step] if layout in ("even", "outer") else [-step, 0, step]
        area = pool["area_m2"] / len(offsets)
        width = math.sqrt(area)
        n = max(1, round(width / length))
        dx = width / n
        bed = pool["bed"]
        added = 0
        for offset in offsets:
            a = node + offset
            for i in range(n):
                b, f = len(cells), len(faces)
                cells.append(
                    (
                        [bed, 0.0, 5.0],
                        [width] * 3,
                        [width, width - 2 * bed, width + 2 * (5 - bed)],
                        dx,
                    )
                )
                faces.append(
                    (
                        a,
                        b,
                        dx if i else (length + dx) / 2,
                        180.0,
                        f - 1 if i else -1,
                        f + 1 if i + 1 < n else -1,
                    )
                )
                added += dx * width
                a = b
        assert abs(added - pool["area_m2"]) < 1e-6
        total += added
    return total
