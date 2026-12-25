"""Strait and bay propagation tests with local geometry, orientation and drag."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import raritan
from bosporus import solve, wind_from
from fdmr_plugins import open_network
from support import ROOT, save


def channel_grid(refine=False):
    branches = json.loads((ROOT / "regions/bosporus/tidal.json").read_bytes())[
        "channels"
    ]
    cells = []
    angles = []
    upstream = "black-sea-north"
    for r in branches:
        if r["id"].startswith("halic-"):
            continue
        assert upstream == r["from"]
        upstream = r["to"]
        v = np.diff(np.array(r["coords"]), axis=0) * [np.cos(np.radians(41.1)), 1]
        dist = np.cumsum(np.linalg.norm(v, axis=1))
        n = max(1, round(r["length_m"] / (1500 if refine else 3000)))
        dx = r["length_m"] / n
        for j in range(n):
            sec = min(r["sections"], key=lambda p: abs(p["at_m"] - dx * (j + 0.5)))
            cells.append((sec["z"], sec["w"], sec["p"], dx))
            angles.append(v[np.searchsorted(dist, dist[-1] * (j + 0.5) / n)])
    n = len(cells)

    def angle(v):
        return float(np.degrees(np.arctan2(*v)) % 360)

    # Interior faces are followed by the two boundary faces in the storage order.
    # Momentum must see the boundary flux at both end cells.
    faces = [
        (
            j,
            j + 1,
            0.5 * (cells[j][3] + cells[j + 1][3]),
            angle(angles[j] + angles[j + 1]),
            j - 1 if j else n - 1,
            j + 1 if j < n - 2 else n,
        )
        for j in range(n - 1)
    ]
    faces.extend(
        [
            (-1, 0, 0.5 * cells[0][3], angle(angles[0]), -1, 0),
            (n - 1, -2, 0.5 * cells[-1][3], angle(angles[-1]), n - 2, -1),
        ]
    )
    x = np.cumsum([r[-1] for r in cells])
    # Keep the sampling section near C150's km 12.4 interface on both grids.
    index = int(np.argmin(np.abs(x[:-1] - 12400.0)))
    return cells, faces, index


def bos():
    out = {}
    for grid in ["sections", "refined"]:
        geom = channel_grid(grid == "refined")
        for drag in [0.0022, 0.001, 0.00022]:
            for direction, wind in [
                ("calm", (0.0, 0.0)),
                ("sw", wind_from(14, 225)),
                ("ne", wind_from(14, 45)),
            ]:
                key = f"{grid}_{drag}_{direction}"
                r = solve(0.30, wind, geometry=geom, observed=True, drag=drag)
                r["cell_count"] = len(geom[0])
                r["section_m"] = sum(c[3] for c in geom[0][: geom[2] + 1])
                out[key] = r
                print(key, r["mean_last12h"].round(), flush=True)
    save("bends", out)


def sandy():
    drive = open_network.drive
    for n in (0.020, 0.023, 0.026, 0.030):

        def bay(*args, n=n, **kwargs):
            d = drive(*args, **kwargs)
            for name in ("raritan-bay-east", "raritan-bay-west"):
                i = d.net.channel_ids.index(name)
                a, b, length, _, secs = d.net.channels[i]
                d.net.channels[i] = (a, b, length, n, secs)
            return d

        with patch.object(open_network, "drive", bay):
            raritan.main(
                output="sandy_" + str(round(n * 1000)), gauges=("8530973", "8519483")
            )


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        {"bos": bos, "sandy": sandy}[arg]()
