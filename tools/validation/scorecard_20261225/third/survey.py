"""Sample independent EMODnet bathymetry normal to each model reach.
This is a sensitivity to surveyed depth and LAT offset, not a datum transformation.
"""

from functools import lru_cache
from unittest.mock import patch

import numpy as np
import zeeland
from channels import channel_grid, solve, wind_from
from fdmr_plugins import open_network
from seabed_data import load
from support import ROOT, save


@lru_cache(None)
def tile(key):
    return load(key)


@lru_cache(None)
def channel_path(key, start, end):
    # Find the nearest channel deeper than 8 m around each junction and
    # trace a connected wet path between them. A shoal near the station
    # must not become an artificial bank-to-bank sill.
    from skimage.graph import route_through_array

    grid, geo = tile(key)
    mx, my = geo["ModelTransformation"][:2]
    y, x = np.indices(grid.shape)
    lon, lat = mx[3] + (x + 0.5) * mx[0], my[3] + (y + 0.5) * my[1]

    def snap(node):
        dist = 111195 * np.hypot(
            (lon - node[0]) * np.cos(np.deg2rad(node[1])), lat - node[1]
        )
        j, i = np.unravel_index(
            np.argmin(np.where(grid < -8, dist, np.inf)), grid.shape
        )
        if dist[j, i] > 3200:
            raise ValueError((node, dist[j, i]))
        return int(j), int(i)

    cost = np.where((grid < 0) & (grid > -150), 1 + 20 / np.maximum(-grid, 0.1), np.inf)
    p, _ = route_through_array(cost, snap(start), snap(end))
    j, i = np.array(p).T
    return np.stack([lon[j, i], lat[j, i]], axis=1)


def section(key, reach, fraction, half, offset, route=True):
    grid, geo = tile(key)
    xy = np.array(reach["coords"])
    if route:
        xy = channel_path(key, tuple(xy[0]), tuple(xy[-1]))
    scale = np.array([111195 * np.cos(np.deg2rad(xy[0, 1])), 111195])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0) * scale, axis=1))]
    x = fraction * d[-1]

    def at(t):
        return np.array([np.interp(t, d, v) for v in xy.T])

    step = (at(x + 500) - at(x - 500)) * scale
    normal = np.array([-step[1], step[0]]) / np.linalg.norm(step)
    across = np.arange(-half, half, 25.0) + 12.5
    lons, lats = (at(x) + across[:, None] * normal / scale).T
    mx, my = geo["ModelTransformation"][:2]
    i = np.floor((lons - mx[3]) / mx[0]).astype(int)
    j = np.floor((lats - my[3]) / my[1]).astype(int)
    if (
        i.min() < 0
        or j.min() < 0
        or i.max() >= grid.shape[1]
        or j.max() >= grid.shape[0]
    ):
        raise ValueError("transect outside tile")
    bed = grid[j, i]
    # Follow the connected wet interval nearest the line. Reject remote banks
    # and elevations flagged by missing pixels. Keep the width cap explicit.
    wet = np.isfinite(bed) & (bed < 0) & (bed > -150)
    segments = np.split(
        np.flatnonzero(wet), np.where(np.diff(np.flatnonzero(wet)) > 1)[0] + 1
    )
    choices = [p for p in segments if len(p) >= 8 and bed[p].min() < -2]
    if not choices:
        raise ValueError((reach["id"], fraction, bed.min()))
    p = min(choices, key=lambda q: min(abs(across[q])))
    bottom = bed[p] - offset
    z = np.unique(
        np.r_[bottom.min(), np.arange(np.ceil(bottom.min() + 0.01), 0), 0.0, 7.0]
    )
    w = np.array([25.0 * (bottom < h).sum() for h in z])
    per = np.r_[0.0, np.cumsum(np.hypot(np.diff(w), 2 * np.diff(z)))]
    return (z.tolist(), w.tolist(), per.tolist()), {
        "id": reach["id"],
        "fraction": fraction,
        "shift_m": float(np.min(abs(across[p]))),
        "width_m": w[-1],
        "deepest_m": -z[0],
        "area_m2": -25 * bottom.sum(),
        "capped": bool(p[0] == 0 or p[-1] == len(bed) - 1),
    }


def bos(route=True):
    reaches = open_network.load(ROOT / "regions/bosporus", "tidal")[1]["channels"]
    results = {}
    for fine in [False, True]:
        cells, faces, index = channel_grid(fine)
        samples = []
        for c in reaches:
            if c["id"].startswith("halic-"):
                continue
            count = max(1, round(c["length_m"] / (1500 if fine else 3000)))
            for j in range(count):
                s, meta = section("strait", c, (j + 0.5) / count, 1800, 0.0, route)
                k = len(samples)
                cells[k] = (*s, cells[k][-1])
                samples.append(meta)
        print(
            "strait",
            fine,
            [(round(s["deepest_m"]), int(s["width_m"])) for s in samples],
            flush=True,
        )
        out = {"sections": samples}
        for head in (0.30, 0.19):
            for direction, w in [
                ("calm", (0.0, 0.0)),
                ("sw", wind_from(14, 225)),
                ("ne", wind_from(14, 45)),
            ]:
                r = solve(head, w, geometry=(cells, faces, index), observed=True)
                print(fine, head, direction, r["mean_last12h"].round(), flush=True)
                out[f"{head}_{direction}"] = r
        results["fine" if fine else "coarse"] = out
    save("strait_route" if route else "strait", results)


def dutch(distribute=None):
    grid = open_network.load(ROOT / "regions/rhine-meuse", "tidal")[1]["channels"]
    drive = open_network.drive
    out = {}
    for offset in [0.0, 1.5]:
        samples = []

        def measured(*args, offset=offset, samples=samples, **kw):
            d = drive(*args, **kw)
            for reach in grid:
                name = reach["id"]
                if not name.startswith("os-"):
                    continue
                idx = d.net.channel_ids.index(name)
                _, _, length, _, old = d.net.channels[idx]
                area = 0.0
                for k, sec in enumerate(reach["sections"]):
                    f = sec["at_m"] / length
                    half = {
                        "os-roompot-zierikzee": 3200,
                        "os-zierikzee-stavenisse": 2800,
                        "os-stavenisse-marollegat": 2600,
                    }[name]
                    new, data = section("scheldt", reach, f, half, offset)
                    # Keep total MSL plan area fixed. Move channel water out of
                    # the adjacent storage pool when the new fairway is wider.
                    change = data["width_m"] - np.interp(0, sec["z"], sec["w"])
                    area += (
                        change
                        * length
                        / (len(old) - 1)
                        * (0.5 if k in (0, len(old) - 1) else 1)
                    )
                    old[k] = new
                    samples.append(data)
                pool = (
                    "oosterschelde-"
                    + ("kom" if name.endswith("marollegat") else "west")
                    + "-pool"
                )
                widths = d.net.pools[d.net.pool_names.index(pool)][0][1]
                widths[:] = [v - area for v in widths]
                assert min(widths) > 0
            if distribute:
                out[str(offset) + "_allocation"] = distribute(d)
            return d

        with patch.object(open_network, "drive", measured):
            for period in ("pia", "ordinary"):
                try:
                    r = zeeland.run(period, "stage")
                except ValueError as exc:
                    if not any(
                        s in str(exc) for s in ("ran dry at point", "no convergence in")
                    ):
                        raise
                    out[str(offset) + period] = {"rejected": str(exc)}
                    samples.clear()
                    continue
                print(
                    period,
                    offset,
                    [round(r[s]["rmse"] * 100, 2) for s in zeeland.INTERIOR],
                    flush=True,
                )
                out[str(offset) + period] = r
                out[str(offset) + "_sections"] = samples[:]
                samples.clear()
    save("scheldt_storage" if distribute else "scheldt", out)


if __name__ == "__main__":
    import sys

    for k in sys.argv[1:]:
        {"bos": bos, "original": lambda: bos(False), "dutch": dutch}[k]()
