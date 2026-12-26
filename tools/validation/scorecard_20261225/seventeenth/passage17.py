"""Constrain the low-flow channel from the archived New York navigation lines."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from support import DATA

CHANNELS = (
    "arthur-kill-south",
    "arthur-kill-north",
    "shooters-bergen",
    "kill-van-kull",
)
FILE = DATA / "seventeenth" / "channels.json"


def extract(filename):
    raw = json.loads(Path(filename).read_bytes())
    assert raw["datum"] == "NAVD88"
    entries = {r["id"]: r for r in raw["channels"] if r["id"] in CHANNELS}
    assert set(entries) == set(CHANNELS)
    FILE.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf8")


def restore(x, y, z):
    dx = 111195 * np.cos(np.radians(40.54))
    entries = json.loads(FILE.read_bytes())
    # Use the existing deep core only. Never add its width to the raster.
    # A contiguous opening is a scenario because the survey is incomplete.
    out = z.copy()
    for r in entries.values():
        pts = np.asarray(r["coords"]) * [dx, 111195]
        length = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        s = np.linspace(0, length[-1], 1 + int(length[-1] / 10))
        path = np.column_stack([np.interp(s, length, v) for v in pts.T])
        valid = np.flatnonzero(
            (x * dx >= pts[:, 0].min() - 200) & (x * dx <= pts[:, 0].max() + 200)
        )
        iy = np.flatnonzero(
            (y * 111195 >= pts[:, 1].min() - 200)
            & (y * 111195 <= pts[:, 1].max() + 200)
        )
        xx, yy = np.meshgrid(x[valid] * dx, y[iy] * 111195)
        dist, idx = cKDTree(path).query(np.column_stack([xx.ravel(), yy.ravel()]))
        cuts = r["sections"]
        # Representative width two metres above the bed at each section.
        # Keep a conservative central strip no wider than 150 m.
        at = [v["at_m"] for v in cuts]
        depth = [-v["z"][0] - 2.0 for v in cuts]
        width = [
            min(150.0, np.interp(-h, v["z"], v["w"]))
            for h, v in zip(depth, cuts, strict=True)
        ]
        pos = s[idx] / length[-1] * r["length_m"]
        bed = -np.interp(pos, at, depth)
        w = np.interp(pos, at, width)
        a = out[np.ix_(iy, valid)].ravel()
        sel = (2 * dist <= w) & (a < 4.0)
        a[sel] = np.minimum(a[sel], bed[sel])
        out[np.ix_(iy, valid)] = a.reshape(xx.shape)
    return out


if __name__ == "__main__":
    extract(sys.argv[1])
