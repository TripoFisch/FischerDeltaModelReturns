"""DSM2's channel network as published geometry (docs/format.md, network reaches).

Channels and their junctions come from HYDRO's own output (so they match the
run exactly); centrelines and junction positions from DWR's grid shapefiles,
which are in UTM metres. Each channel's line is turned to run from its
upstream junction to its downstream one, the direction DSM2 counts flow as
positive.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

FT = 0.3048

# GRS 1980 (NAD83), Krüger's series for the transverse Mercator (ref:karney2011).
_A, _F, _K0 = 6378137.0, 1 / 298.257222101, 0.9996
_N = _F / (2 - _F)
_AA = _A / (1 + _N) * (1 + _N**2 / 4 + _N**4 / 64)
_BETA = (_N / 2 - 2 * _N**2 / 3 + 37 * _N**3 / 96, _N**2 / 48 + _N**3 / 15, 17 * _N**3 / 480)
_DELTA = (2 * _N - 2 * _N**2 / 3 - 2 * _N**3, 7 * _N**2 / 3 - 8 * _N**3 / 5, 56 * _N**3 / 15)


def utm_to_lonlat(x: float, y: float, zone: int) -> tuple[float, float]:
    """Northern-hemisphere UTM metres to (longitude, latitude), degrees."""
    xi, eta = y / (_K0 * _AA), (x - 500_000.0) / (_K0 * _AA)
    xp = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, b in enumerate(_BETA, 1))
    ep = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, b in enumerate(_BETA, 1))
    chi = math.asin(math.sin(xp) / math.cosh(ep))
    lat = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(_DELTA, 1))
    lon0 = math.radians(zone * 6 - 183)
    return math.degrees(lon0 + math.atan2(math.sinh(ep), math.cos(xp))), math.degrees(lat)


@dataclass(frozen=True)
class Channel:
    number: int
    up: int  # upstream junction (DSM2 node number)
    down: int
    length_m: float
    line: list[tuple[float, float]]  # lon, lat, upstream end first


def orient(line: Sequence[tuple[float, float]], up: tuple[float, float] | None, down: tuple[float, float] | None) -> list[tuple[float, float]]:
    """The line running from the upstream junction to the downstream one, and
    joined to both. DWR's drawn centrelines often stop short of their
    junctions (checked 25 Nov 2026: half within 36 m, one in ten more than
    400 m short, the worst 1.6 km), so a channel would not meet its
    neighbours on the map. The junctions are added as the line's ends."""
    pts = list(line)
    if up is None or down is None:
        return pts
    if len(pts) >= 2:
        d = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2  # noqa: E731
        keep = d(pts[0], up) + d(pts[-1], down)
        flip = d(pts[0], down) + d(pts[-1], up)
        if flip < keep:
            pts = pts[::-1]
    if not pts or pts[0] != up:
        pts.insert(0, up)
    if pts[-1] != down:
        pts.append(down)
    return pts


def load(shapefile_prefix: str, channels: Sequence[tuple[int, int, int, float]], zone: int = 10, decimals: int = 5) -> tuple[list[Channel], dict[int, tuple[float, float]]]:
    """Channels (number, up node, down node, length in feet, from HYDRO) with
    their centrelines, and junction positions, from DWR's grid shapefiles."""
    import shapefile  # pyshp

    def ll(p):
        lon, lat = utm_to_lonlat(p[0], p[1], zone)
        return round(lon, decimals), round(lat, decimals)

    nodes = {}
    with shapefile.Reader(f"{shapefile_prefix}nodes") as r:
        for sr in r.iterShapeRecords():
            nodes[int(sr.record[0])] = ll(sr.shape.points[0])
    lines = {}
    with shapefile.Reader(f"{shapefile_prefix}channels_centerlines") as r:
        for sr in r.iterShapeRecords():
            lines[int(sr.record[0])] = [ll(p) for p in sr.shape.points]
    out = []
    for number, up, down, length_ft in channels:
        line = lines.get(number) or [p for p in (nodes.get(up), nodes.get(down)) if p]
        out.append(Channel(number, up, down, length_ft * FT, orient(line, nodes.get(up), nodes.get(down))))
    return out, nodes


def geometry(reach: str, channels: Sequence[Channel], nodes: dict[int, tuple[float, float]], max_points: int = 24,
             widths: Sequence[float] | None = None, params: Sequence[dict] | None = None) -> dict:
    """The published geometry of a network reach (docs/format.md). `widths`:
    each channel's water-surface width, m, in `channels` order (`read_widths`).
    `params`: each channel's own values (`read_params`), in the same order."""
    def thin(line):
        if len(line) <= max_points:
            return line
        k = (len(line) - 1) / (max_points - 1)
        return [line[round(i * k)] for i in range(max_points)]

    used = sorted({n for c in channels for n in (c.up, c.down)})
    return {
        "reach": reach,
        "dims": 1,
        "network": True,
        "elements": [
            {"id": c.number, "up": c.up, "down": c.down, "start_m": 0.0, "end_m": round(c.length_m, 1),
             **({"width_m": round(widths[i], 1)} if widths is not None else {}),
             **(params[i] if params is not None else {})}
            for i, c in enumerate(channels)
        ],
        "nodes": [{"id": n, "lon": nodes[n][0], "lat": nodes[n][1]} for n in used if n in nodes],
        "lines": [[list(p) for p in thin(c.line)] for c in channels],
    }


@dataclass(frozen=True)
class Extras:
    """Everything beyond channels that a tracer needs, from HYDRO's output."""

    pools: list[dict]  # {id, area_m2, bottom_m}, in HYDRO's order
    links: list[dict]  # {pool, node}: a pool's connections to junctions, in HYDRO's order
    stage_nodes: list[int]  # junctions where the sea sets the water level
    flow_nodes: list[int]  # junctions where a river or boundary flow enters or leaves
    external: list[dict]  # {name, node | pool}: every external flow, in HYDRO's order
    gates: list[dict] = field(default_factory=list)  # {name, node, channel | pool}: every gate, in HYDRO's order


def read_gates(tidefile: Path) -> list[dict]:
    """Every gate in HYDRO's input echo: its name, the junction it stands at,
    and the channel end or reservoir it closes (fdmr_plugins.dsm2.network
    reads the same table to run them)."""
    import h5py

    with h5py.File(tidefile, "r") as f:
        if "hydro/input/gate" not in f:
            return []
        rows = f["hydro/input/gate"][:]
    name = lambda b: b.decode().strip() if isinstance(b, bytes) else str(b).strip()  # noqa: E731
    out = []
    for g in rows:
        on = name(g["from_obj"]).lower()
        at = name(g["from_identifier"])
        out.append({"name": name(g["name"]), "node": int(g["to_node"]),
                    **({"channel": int(at)} if on == "channel" else {"pool": at.lower()})})
    return out


def read_params(tidefile: Path) -> list[dict]:
    """Each channel's own values, in HYDRO's order, for the published geometry
    (#177): `manning`, Manning's n; `dispersion_m`, DWR's dispersion length
    (QUAL's lambda, K = lambda |u|; ft in HYDRO's table); and `bottom_m`, the
    bed's elevation at its upstream and downstream ends (ft in the tidefile)."""
    import h5py

    with h5py.File(tidefile, "r") as f:
        t = f["hydro/input/channel"][:]
        order = [int(n) for n in f["hydro/geometry/channel_number"][:]]
        bottom = f["hydro/geometry/channel_bottom"][:]  # (2, channels), ft, in HYDRO's order
    by_number = {int(r["chan_no"]): r for r in t}
    return [{"manning": round(float(by_number[n]["manning"]), 4),
             "dispersion_m": round(float(by_number[n]["dispersion"]) * FT, 1),
             "bottom_m": [round(float(bottom[0][i]) * FT, 2), round(float(bottom[1][i]) * FT, 2)]}
            for i, n in enumerate(order)]


def read_extras(tidefile: Path) -> Extras:
    import h5py

    with h5py.File(tidefile, "r") as f:
        name = lambda b: b.decode().strip()  # noqa: E731
        pools = [{"id": name(r["name"]), "area_m2": float(r["area"]) * 1e6 * FT**2, "bottom_m": float(r["bot_elev"]) * FT}
                 for r in f["hydro/input/reservoir"][:]]
        order = [name(r) for r in f["hydro/geometry/reservoir_names"][:]]
        pools.sort(key=lambda p: order.index(p["id"]))
        links = [{"pool": name(r["res_name"]), "node": int(r["ext_node_no"])} for r in f["hydro/geometry/reservoir_node_connect"][:]]
        stage = [int(r["ext_node_no"]) for r in f["hydro/geometry/stage_boundaries"][:]]
        flow_nodes = sorted({int(r["node"]) for r in f["hydro/input/boundary_flow"][:]})
        ext = []
        for r in f["hydro/geometry/qext"][:]:
            at = name(r["attach_obj_name"])
            ext.append({"name": name(r["name"]), "node": int(at)} if int(r["attached_obj_type"]) == 2 else {"name": name(r["name"]), "pool": at})
    return Extras(pools, links, stage, flow_nodes, ext, read_gates(tidefile))


def add_extras(geo: dict, extras: Extras, nodes: dict[int, tuple[float, float]], exports: dict[str, str],
               centres: dict[str, dict] | None = None, water: dict[str, list] | None = None,
               outlines: dict[str, list] | None = None, polygons: dict[str, list] | None = None) -> dict:
    """The network geometry with pools, their links, boundary kinds and the
    named exports (docs/format.md, network reaches). `centres`: where a pool
    lies ({"lon", "lat"}), for drawing, where its links alone do not say.
    `water`: points spread over a pool's mapped water (fdmr_runner.pool_water),
    for drawing what is in it on its water. `polygons`: GeoJSON MultiPolygon
    coordinates. `outlines`: legacy paths with no grouping information."""
    kinds = {**{n: "flow_boundary" for n in extras.flow_nodes}, **{n: "stage_boundary" for n in extras.stage_nodes}}
    listed = {n["id"] for n in geo["nodes"]}
    for n in geo["nodes"]:
        if n["id"] in kinds:
            n["kind"] = kinds[n["id"]]
    for link in extras.links:  # a pool's junction that no channel uses still needs a place
        if link["node"] not in listed and link["node"] in nodes:
            geo["nodes"].append({"id": link["node"], "lon": nodes[link["node"]][0], "lat": nodes[link["node"]][1]})
            listed.add(link["node"])
    at = centres or {}
    geo["pools"] = [
        {**p, "nodes": [lk["node"] for lk in extras.links if lk["pool"] == p["id"]],
         **({"lon": at[p["id"]]["lon"], "lat": at[p["id"]]["lat"]} if p["id"] in at else {}),
         **({"points": (water or {})[p["id"]]} if p["id"] in (water or {}) else {}),
         **({"outline": (outlines or {})[p["id"]]} if p["id"] in (outlines or {}) else {}),
         **({"polygons": (polygons or {})[p["id"]]} if p["id"] in (polygons or {}) else {})}
        for p in extras.pools
    ]
    geo["links"] = extras.links
    geo["exports"] = [
        {"name": e["name"], "label": exports[e["name"]], **({"node": e["node"]} if "node" in e else {"pool": e["pool"]})}
        for e in extras.external if e["name"] in exports
    ]
    geo["gates"] = extras.gates
    return geo


def width_at(area: float, areas: Sequence[float], widths: Sequence[float]) -> float:
    """A cross-section's water-surface width where its wetted area is `area`,
    linear between the section's tabulated levels (DSM2's virtual
    cross-sections give area and width at each level)."""
    pairs = sorted(zip(areas, widths))
    if area <= pairs[0][0]:
        return pairs[0][1]
    for (a0, w0), (a1, w1) in zip(pairs, pairs[1:]):
        if area <= a1:
            return w0 + (w1 - w0) * (area - a0) / (a1 - a0) if a1 > a0 else w1
    return pairs[-1][1]


def read_widths(tidefile: Path, steps: int = 2016) -> list[float]:
    """Each channel's mean water-surface width, m, in HYDRO's order: the width
    of each of its virtual cross-sections at the channel's mean wetted area
    over the run's last `steps` (a week of 5-minute steps), averaged along it.
    The map spreads a channel's flow particles across this width."""
    import h5py
    import numpy as np

    with h5py.File(tidefile, "r") as f:
        area = np.asarray(f["hydro/data/channel avg area"][-steps:]).mean(axis=0)  # ft2
        xs = f["hydro/geometry/virtual_xsect"][:]
    out = []
    # The table numbers channels 1, 2, ... in HYDRO's order, not by DSM2's own numbers.
    for i, a in enumerate(area):
        rows = xs[xs["chan_no"] == i + 1]
        ws = [width_at(float(a), rows["area"][rows["vsecno"] == s].tolist(), rows["width"][rows["vsecno"] == s].tolist())
              for s in np.unique(rows["vsecno"])]
        out.append(float(np.mean(ws)) * FT if ws else 0.0)
    return out


def read_channels(tidefile: Path) -> list[tuple[int, int, int, float]]:
    """(number, up node, down node, length ft) of every channel, in HYDRO's order."""
    import h5py

    with h5py.File(tidefile, "r") as f:
        t = f["hydro/input/channel"][:]
        order = list(f["hydro/geometry/channel_number"][:])
    by_number = {int(r["chan_no"]): (int(r["chan_no"]), int(r["upnode"]), int(r["downnode"]), float(r["length"])) for r in t}
    return [by_number[int(n)] for n in order]
