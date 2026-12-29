"""Conservative footprints for two restored marshes and their open borrow pond.

Outlines follow 2022 imagery in image coordinates, with a separate vertical
and planimetric check against the dated terrain. No automatic levee cuts.
"""

import json
import numpy as np
import shapely as sh
import h5py, zipfile
from datetime import date
from scipy.ndimage import label
from pyproj import Transformer
from coupled import package
from habitat import IN
from dutch_map import source, save, HERE
from fdmr_plugins.flooded import ground, KX, KY

# Shore side of visible berms. The managed northern Gilbert site is excluded.
FOOTPRINT = {
    "borrow": [
        (420, 216),
        (456, 181),
        (507, 175),
        (550, 145),
        (619, 182),
        (635, 215),
        (619, 224),
        (687, 309),
        (684, 432),
        (626, 391),
        (510, 356),
        (455, 330),
        (418, 282),
    ],
    "west": [
        (323, 87),
        (493, 98),
        (507, 115),
        (461, 153),
        (411, 165),
        (384, 208),
        (398, 282),
        (424, 322),
        (461, 349),
        (606, 403),
        (689, 475),
        (685, 572),
        (632, 580),
        (621, 637),
        (480, 641),
        (463, 724),
        (153, 714),
        (250, 485),
        (327, 471),
        (322, 328),
        (273, 299),
        (275, 227),
    ],
    "east": [
        (735, 410),
        (998, 407),
        (1010, 432),
        (1016, 709),
        (1010, 822),
        (941, 798),
        (853, 751),
        (824, 771),
        (739, 629),
    ],
}
# The visual anchors mark entry sectors only. No digitized culvert invert.
SEEDS = {
    "borrow": [(625, 223), (690, 351)],
    "west": [(489, 118), (353, 354)],
    "east": [(996, 437)],
}


def project():
    m = Transformer.from_crs(4326, 3857, always_xy=True)
    utm = Transformer.from_crs(3857, 32610, always_xy=True)
    a, b = m.transform(-121.698, 37.995)
    c, d = m.transform(-121.664, 38.0152)
    p = max((c - a) / 1210, (d - b) / 912)

    def at(x, y):
        return utm.transform((a + c) / 2 + (x - 605) * p, (b + d) / 2 + (456 - y) * p)

    masks = {
        name: sh.Polygon([at(*k) for k in coords]) for name, coords in FOOTPRINT.items()
    }
    for k, v in masks.items():
        assert v.is_valid
        for j, u in masks.items():
            if j != k:
                assert u.intersection(v).area < 1.0e-6
    return at, masks


def existing(lines):
    widths = {}
    with h5py.File(package("aug19") / "run/output/hist_fc_mss.h5") as f:
        groups = f["hydro/geometry/virtual_xsect"][:]
        labels = list(f["hydro/input/channel"][:]["chan_no"])
        for ch in lines:
            s = groups[groups["chan_no"] == labels.index(ch) + 1]
            sets = [s[s["vsecno"] == j] for j in sorted(set(s["vsecno"]))]
            widths[ch] = max(
                float(np.interp(1.5, v["elevation"] * 0.3048, v["width"] * 0.3048))
                for v in sets
            )
    return widths


def overlap(poly):
    ll = Transformer.from_crs(32610, 4326, always_xy=True)
    a, b, c, d = poly.bounds
    x, y = ll.transform([a, c, a, c], [b, b, d, d])
    box = sh.box(min(x), min(y), max(x), max(y))
    areas = []
    for name, block in ground.load(package("aug19") / "region", on=date(2026, 8, 19)):
        rect = sh.box(
            block.lon0,
            block.lat0,
            block.lon0 + block.nx * block.dx / KX,
            block.lat0 + block.ny * block.dx / KY,
        )
        assert not rect.intersects(box)
        areas.append(name)
    with zipfile.ZipFile(IN / "extract.zip") as f:
        pools = json.loads(f.read("geometry.json"))["pools"]
    locations = [(q["lon"], q["lat"]) for q in pools if "lon" in q]
    for q in pools:
        assert not set(q.get("nodes", [])).intersection([222, 223])
        points = np.asarray(q.get("points", []))
        if points.size:
            assert points.shape[1] == 2
            assert not sh.contains_xy(box, *points.T).any()
    assert not sh.contains_xy(box, *np.array(locations).T).any()
    return dict(
        earlier_grids=areas,
        pools_checked=len(pools),
        unlocated=[q["id"] for q in pools if "lon" not in q and not q.get("points")],
    )


def geometry():
    lines, views, tr, both, dem = source()
    widths = existing(lines)
    xy = project()
    return lines, tr, both, dem, widths, *xy


def run():
    lines, tr, both, dem, widths, at, poly = geometry()
    rr, cc = np.indices(dem.shape)
    east, north = tr * (cc + 0.5, rr + 0.5)
    represented = sh.union_all(
        [v[1].buffer(widths[k] / 2 + 10) for k, v in lines.items()]
    )
    sh.prepare(represented)
    points = sh.points(east, north)
    guard = ~sh.contains(represented, points)
    out = dict(
        overlap=overlap(sh.union_all(list(poly.values()))), widths=widths, places={}
    )
    # Datum uncertainties motivate several levels. Classify low pixels in the
    # same component as Dutch Slough before masking the channel itself.
    bounds = (
        sh.union_all(list(poly.values())).buffer(50).union(lines[274][1].buffer(130))
    )
    bounds = bounds.union(
        sh.LineString([at(*p) for p in [(824, 144), (1037, 266), (1034, 482)]]).buffer(
            70
        )
    )
    sh.prepare(bounds)
    allowed = sh.contains(bounds, points)
    sourcecol, sourcerow = (~tr) * lines[274][1].interpolate(
        0.65, normalized=True
    ).coords[0]
    levels = {}
    for k, z in [("optical", both["positive"]), ("class", both["water"])] + [
        (str(x), np.isfinite(dem) & (dem > -50) & (dem <= x))
        for x in [-0.5, 0.0, 0.5, 1.0, 1.5, 2.0]
    ]:
        marks, _ = label(z & allowed)
        n = marks[int(sourcerow), int(sourcecol)]
        levels[k] = (marks == n) & (n > 0)
    for name, p in poly.items():
        target = sh.contains(p, points)
        active = target & guard
        assess = {}
        for k, connected in levels.items():
            m = connected & active
            water = int(m.sum()) * 100
            volume = (
                None
                if k in ("optical", "class")
                else float(np.sum(float(k) - dem[m]) * 100)
            )
            assess[k] = dict(wet_m2=water, volume_m3=volume)
        out["places"][name] = dict(
            raw=p.area,
            separate=active.sum() * 100,
            estimates=assess,
            optical_area_m2=[int(np.sum(active & v)) * 100 for v in both.values()],
            terrain=np.nanquantile(dem[active], [0.05, 0.25, 0.5, 0.75, 0.95]).tolist(),
            distance_m={k: p.distance(v[1]) for k, v in lines.items()},
        )
        print(
            name,
            int(p.area),
            int(active.sum()) * 100,
            [r["wet_m2"] for r in assess.values()],
            out["places"][name]["terrain"],
        )
    save("dutch-storage.json", out)


if __name__ == "__main__":
    run()
