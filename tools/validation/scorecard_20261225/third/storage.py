"""Distribute Eastern Scheldt storage along the basin, conserving plan area and gate openings."""

from unittest.mock import patch

import numpy as np
import zeeland
from fdmr_plugins import open_network
from support import ROOT, save
from survey import dutch, tile


def split(d):
    grid, geo = tile("scheldt")
    y, x = np.indices(grid.shape)
    mx, my = geo["ModelTransformation"][:2]
    lon, lat = mx[3] + (x + 0.5) * mx[0], my[3] + (y + 0.5) * my[1]
    config, _ = open_network.load(ROOT / "regions/rhine-meuse", "tidal")
    nodes = ["os-roompot", "os-zierikzee", "os-stavenisse", "os-marollegat"]
    points = {
        j["id"]: (j["lon"], j["lat"]) for j in config["junctions"] if j["id"] in nodes
    }
    details = {}
    for p in config["pools"]:
        if not p["id"].startswith("oosterschelde-"):
            continue
        name = p["id"]
        i = d.net.pool_names.index(name)
        (z, a), links, terminal = d.net.pools[i]
        _, c, _, _, _ = links[0]
        west, south, east, north = p["bbox"]
        # Raster coverage supplies fractions, not a second estimate of area.
        wet = (grid < 0) & (lon >= west) & (lon < east) & (lat >= south) & (lat < north)
        distance = np.array(
            [
                np.hypot((lon[wet] - lo) * np.cos(np.deg2rad(la)), lat[wet] - la)
                for lo, la in points.values()
            ]
        )
        n = np.bincount(distance.argmin(0), minlength=4)
        shares = {s: float(k / n.sum()) for s, k in zip(points, n) if k > 0}
        details[name] = {"weights": shares, "area": a[0], "opening": c}
        assert abs(sum(shares.values()) - 1) < 1e-10
        for k, (node, part) in enumerate(shares.items()):
            j = d.net.node_ids.index(node)
            partpool = (
                (z, [v * part for v in a]),
                [(j, c * part, c * part, -1, [])],
                terminal,
            )
            if not k:
                d.net.pools[i] = partpool
                d.run.initial[2][i] = [d.run.initial[0][j], 0.0]
            else:
                d.run.initial[2].insert(len(d.net.pools), [d.run.initial[0][j], 0.0])
                d.net.pools.append(partpool)
                d.net.pool_names.append(name + "-" + node)
    return details


def main():
    driver = open_network.drive
    report = {}

    def distributed(*a, **kw):
        d = driver(*a, **kw)
        report["allocation"] = split(d)
        return d

    with patch.object(open_network, "drive", distributed):
        for p in ["pia", "ordinary"]:
            r = zeeland.run(p, "stage")
            report[p] = r
            print(
                p, [round(r[k]["rmse"] * 100, 2) for k in zeeland.INTERIOR], flush=True
            )
    save("storage", report)
    dutch(distribute=split)


if __name__ == "__main__":
    main()
