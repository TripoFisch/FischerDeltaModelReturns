"""Conservative cross sections and side-storage curves from survey columns."""

import numpy as np
from fdmr_plugins import open_network as native

from audit import characteristics
from corridors import CELLSIZE, A, along, distance, endpoints, layout, read
from harness import TARGETS, save
from terrain import PROJ, REV, STEP, positions

LEVELS = (-1.5, 0.0, 1.5)
CUTS = (0, 4, 6)


def profile(bed, area):
    # Each occupied bin collapses to its first moment, not its midpoint.
    # A tiny ramp at the weighted mean replaces a discontinuous width jump.
    assert np.all(area > 0) and np.all(bed < 3.0)
    ids = np.where(bed < -3.0, np.floor(bed), np.floor(4 * bed) + 9.0).astype(int)
    ids -= ids.min()
    a = np.bincount(ids, weights=area)
    mask = a > 0
    m = np.bincount(ids, weights=bed * area)[mask] / a[mask]
    assert np.all(np.diff(m) > 0.0)
    left = np.r_[1.0, np.diff(m)]
    right = np.r_[np.diff(m), 1.0]
    half = np.minimum(0.02, 0.4 * np.minimum(left, right))
    # A nominally dry sample at exactly 0 starts at 0. Keep this from
    # shifting the reference width by moving it by 1/1000 of a metre.
    ramp = np.where(abs(m) < 1.0e-9, 0.001, np.minimum(half, 0.5 * abs(m)))
    lower = m - ramp
    upper = m + ramp
    zero = abs(m) < 1.0e-9
    lower[zero] = 0.0
    upper[zero] = 0.002
    z = np.r_[np.column_stack([lower, upper]).ravel(), 4.0]
    width = np.repeat(np.r_[0.0, a[mask].cumsum()], 2)[1:]
    assert np.all(np.diff(z) > 0.0) and len(z) == len(width)
    return {
        "z": z.tolist(),
        "w": width.tolist(),
        "p": (width + 2.0 * (z - z[0])).tolist(),
    }


def identity(node):
    return {
        "room": "os-roompot",
        "schaar": "os-roompot",
        "hammen": "os-roompot",
        "fork": "os-zierikzee",
        "stavenisse": "os-stavenisse",
        "marollegat": "os-marollegat",
    }.get(node, "os-zs-" + node)


def lonlat(x, y):
    return list(REV.transform(x, y))


def build_channel(key, xy, bed, s, dx):
    start, end = endpoints(key)
    length = distance(xy)[-1]
    m = max(2, round(length / dx))
    step = length / m
    positions = np.linspace(0, length, m + 1)
    raw = np.maximum(0.0, 2.0 - np.abs(positions[:, None] - s[None, :]) / step)
    norm = raw.sum(axis=0)
    assert np.all(norm > 0)
    sections = []
    for j, d in enumerate(positions):
        mask = raw[j] > 0.0
        weights = raw[j, mask] / norm[mask]
        width = CELLSIZE * weights / (step * (0.5 if j in (0, m) else 1.0))
        section = profile(bed[mask], width)
        a, w = characteristics(section, 0.0)
        assert a > 0 and w > 0 and section["z"][0] < -3.0, (key, j, a, w)
        section.update(at_m=d, bank_to_bank_m=w)
        sections.append(section)
    return {
        "id": "os-zs-" + key,
        "from": identity(start),
        "to": identity(end),
        "coords": [lonlat(x, y) for x, y in xy],
        "length_m": float(length),
        "sections": sections,
        "unsurveyed_m": 0.0,
    }


def storage(d, shore, ids):
    if not np.any(shore):
        return []
    level = d["level"]
    i, j = d["i"], d["j"]
    side = shore[i] ^ shore[j]
    wet = side & (level[i] < 0.0) & (level[j] < 0.0)
    selected = np.where(shore[i[wet]], i[wet], j[wet])
    area = STEP * (-np.maximum(level[i[wet]], level[j[wet]]))
    totals = []
    for idx, key in enumerate(ids):
        use = shore & (d["owner"] == idx)
        if not use.any():
            continue
        points = level[use]
        aperture = (np.pi / 4.0) * area[d["owner"][selected] == idx].sum()
        assert key != "os-roompot"
        if aperture <= 0:
            raise ValueError(f"no wetted link {key}")
        section = profile(points, np.full(len(points), CELLSIZE))
        assert section["z"][0] < -3.0, (key, section["z"][0])
        area_m2 = characteristics(section, 0.0)[1]
        totals.append(
            {
                "id": key + "-shore",
                "junction": key,
                "opening_m2": float(aperture),
                "bed": float(section["z"][0]),
                "area_m2": area_m2,
                "shape": section,
                "assigned_m2": int(use.sum()) * CELLSIZE,
            }
        )
    return totals


def build(key, cut, dx):
    assert key in A["layouts"] and cut in CUTS
    d = read(key)
    # Zero is a sentinel for the full-active comparison.
    shore = (d["level"] > -cut) if cut else np.zeros(len(d["level"]), dtype=bool)
    channels = []
    names = []
    d["owner"] = np.full(len(shore), -1, dtype=np.int16)
    for j, (name, xy) in enumerate(layout(key).items()):
        assigned = d["route"] == j
        active = assigned & (~shore)
        channel = build_channel(name, xy, d["level"][active], d["along"][active], dx)
        channels.append(channel)
        start, end = channel["from"], channel["to"]
        for node in (start, end):
            if node not in names:
                names.append(node)
        pool = assigned & shore
        d["owner"][pool] = np.where(
            (start == "os-roompot") | (d["along"][pool] > 0.5 * channel["length_m"]),
            names.index(end),
            names.index(start),
        )
    assert np.all(d["owner"][shore] >= 0)
    pools = storage(d, shore, names)
    return channels, pools


def install(cfg, b, channels, pools):
    # The old gate and linked V. Meer configuration remain exactly as read.
    members = {p for c in channels for p in (c["from"], c["to"])}
    assert {
        j["id"] for j in cfg["junctions"] if j["id"].startswith("os-")
    } == members.intersection(
        ["os-roompot", "os-zierikzee", "os-marollegat", "os-stavenisse"]
    ) | {"os-roompot-buiten"}
    for key, xy in A["nodes"].items():
        node = identity(key)
        if node in members and all(j["id"] != node for j in cfg["junctions"]):
            lon, lat = lonlat(*xy)
            cfg["junctions"].append({"id": node, "lon": lon, "lat": lat})
    for obj in (cfg, b):
        obj["channels"] = [
            c for c in obj["channels"] if not c["id"].startswith("os-")
        ] + channels
        obj["pools"] = [
            p for p in obj["pools"] if p["id"] == "veerse-meer-pool"
        ] + pools
    cfg["stations"] = []
    for site in TARGETS:
        x, y = positions()[site]
        lon, lat = lonlat(x, y)
        cfg["stations"].append(
            {"site": site, "lon": lon, "lat": lat, "off_m": 2000.0, "held_out": True}
        )


def curves(d, pools, multiplier):
    assert len(d.net.pools) == 1 + len(pools)
    for j, p in enumerate(pools, start=1):
        _, links, index = d.net.pools[j]
        [(node, a, b, u, v)] = links
        assert a == b == p["opening_m2"] and d.net.pool_names[j] == p["id"]
        z = p["shape"]["z"]
        w = p["shape"]["w"]
        d.net.pools[j] = ((z, w), [(node, multiplier * a, multiplier * b, u, v)], index)


def volume(channels, pools, h):
    area = water = pa = pv = 0.0
    for c in channels:
        dx = c["length_m"] / (len(c["sections"]) - 1)
        stream, width = np.array([characteristics(s, h) for s in c["sections"]]).T
        area += np.trapezoid(width, dx=dx)
        water += np.trapezoid(stream, dx=dx)
    for p in pools:
        a, w = characteristics(p["shape"], h)
        pa += w
        pv += a
    return {
        "active_area_m2": area,
        "active_m3": water,
        "store_area_m2": pa,
        "store_m3": pv,
        "total_area_m2": area + pa,
        "total_m3": water + pv,
    }


def inspect(key, cut, dx, channels, pools):
    level = read(key)["level"]
    totals = {}
    for h in LEVELS:
        row = volume(channels, pools, h)
        water = CELLSIZE * np.maximum(h - level, 0.0).sum()
        area = CELLSIZE * (level < h).sum()
        row.update(
            exact_m2=int(area),
            exact_m3=water,
            area_relative=row["total_area_m2"] / area - 1.0,
            volume_relative=row["total_m3"] / water - 1.0,
        )
        if h == 0:
            assert (
                abs(row["area_relative"]) < 0.001
                and abs(row["volume_relative"]) < 0.001
            )
        totals[str(h)] = row
    reaches = {}
    for c in channels:
        metrics = np.array([characteristics(s, 0.0) for s in c["sections"]])
        reaches[c["id"]] = {
            "from": c["from"],
            "to": c["to"],
            "length_m": c["length_m"],
            "sections": len(metrics),
            "min_area_m2": metrics[:, 0].min(),
            "min_width_m": metrics[:, 1].min(),
            "equivalent_hydraulic_depth_m": (metrics[:, 0] / metrics[:, 1]).tolist(),
        }
    sites = {}
    for site in TARGETS:
        xy = positions()[site]
        lon, lat = lonlat(*xy)
        spec = {"site": site, "lon": lon, "lat": lat, "off_m": 2000.0}
        j, k = native.place(channels, spec)
        _, s = native.place_along(channels, spec)
        c = channels[j]
        pts = np.array([PROJ.transform(*p) for p in c["coords"]])
        calc = c["sections"][k]["at_m"]
        model = along(pts, calc)[0]
        off = along(pts, s)[0]
        sites[site] = {
            "sample_rd_m": list(xy),
            "model_rd_m": model.tolist(),
            "channel": c["id"],
            "section": k,
            "along_error_m": calc - s,
            "cross_error_m": np.linalg.norm(xy - off),
            "distance_m": np.linalg.norm(model - xy),
        }
    return {
        "layout": key,
        "cut": cut,
        "dx": dx,
        "levels": totals,
        "channels": reaches,
        "sites": sites,
        "pools": {
            p["id"]: {k: v for k, v in p.items() if k not in ("shape", "id")}
            for p in pools
        },
    }


if __name__ == "__main__":
    out = {}
    for name in A["layouts"]:
        for cut in CUTS:
            channels, pools = build(name, cut, 1500)
            row = inspect(name, cut, 1500, channels, pools)
            out[f"{name}_{cut}"] = row
            print(
                name,
                cut,
                len(channels),
                len(pools),
                round(row["levels"]["0.0"]["active_area_m2"]),
                row["levels"]["0.0"]["volume_relative"],
                flush=True,
            )
    save("profiles", out)
