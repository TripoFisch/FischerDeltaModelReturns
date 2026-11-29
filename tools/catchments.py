"""Build a region's virtual-gauge catchments (issue #116) from public data.

    python3 tools/catchments.py regions/sf-bay-delta
    python3 tools/catchments.py SOME/catchments.toml

Reads REGION/virtual_gauges.toml and writes REGION/catchments.json (or reads
a list of `[[gauge]]` with an `outlet` from any TOML file and writes the JSON
beside it, as the held-out test does): for each gauge, the land draining through its outlet and the figures the
runoff method needs (fdmr_plugins.river_routing.runoff):

- the land: every NHDPlus V2 flowline upstream of the outlet (NLDI, ref:nldi;
  attributes from the USGS GeoServer, ref:nhdplus), walking up from the
  outlet and stopping at a minor divergence, so a creek that leaves a river by
  a side channel counts only its own land, as NHDPlus's divergence-routed
  area does; its area, the sum of their catchments';
- the longest flow path: the longest chain of flowlines up from the outlet;
- sample points inside the flowlines' catchment polygons (NHDPlus
  catchmentsp): every 500 m for the means below, every 2 km for the gridded
  rain and soil moisture (fdmr_adapters.areas, cells within 1.5 km of one);
- the curve numbers for dry, average and wet conditions: GCN250's means over
  the points (ref:gcn250), read from figshare;
- the mean land slope (%): from USGS 3DEP's 1 arc-second elevations
  (ref:usgs3dep) at the points;
- the watershed lag (NEH 630.15 eq. 15-4a, ref:nrcs2010neh630ch15);
- the Weather Service's forecast cell at the land's centre (ref:nws_api).

Needs GDAL's Python bindings (run in a place that has them, such as the
fdmr-dev WSL distro's system python3) and the internet.
"""

from __future__ import annotations

import collections
import json
import math
import sys
import tomllib
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import numpy as np
from osgeo import gdal

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))
from fdmr_plugins.river_routing import runoff  # noqa: E402

NLDI = "https://api.water.usgs.gov/nldi/linked-data"
WMA = "https://api.water.usgs.gov/geoserver/wmadata/ows"
GCN250 = {"dry": "15377357", "average": "15377363", "wet": "15377342"}  # figshare files: ARC I, II, III
DEM = "https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1/TIFF/current/n{n}w{w:03d}/USGS_1_n{n}w{w:03d}.tif"
NWS = "https://api.weather.gov/points/{lat:.4f},{lon:.4f}"
PROPS = "comid,gnis_name,lengthkm,areasqkm,divergence,fromnode,tonode"
M_PER_DEG = 111_195.0
FINE_M, COARSE_M = 500.0, 2000.0

gdal.UseExceptions()


def get_json(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers={"User-Agent": "fdmr catchment build", **(headers or {})})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode("utf-8"))


def wfs(layer: str, cql: str, props: str | None = None) -> list[dict]:
    q = {"service": "WFS", "version": "1.0.0", "request": "GetFeature", "typeName": f"wmadata:{layer}",
         "outputFormat": "application/json", "CQL_FILTER": cql}
    if props:
        q["propertyName"] = props
    return get_json(f"{WMA}?{urllib.parse.urlencode(q)}")["features"]


def outlet_comid(outlet: dict) -> int:
    """The outlet's flowline. For a USGS gauge, NLDI's, unless its divergence-
    routed area is more than a fifth off the gauge's drainage area (NLDI files
    some gauges on a side flowline): then the flowline near the gauge whose
    area is nearest."""
    if "comid" in outlet:
        return int(outlet["comid"])
    site = outlet["usgs_site"]
    comid = int(get_json(f"{NLDI}/nwissite/USGS-{site}?f=json")["features"][0]["properties"]["comid"])
    loc = get_json(f"https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-{site}?f=json")
    da = loc["properties"].get("drainage_area")
    if not da:
        return comid
    want = float(da) * 2.589988

    def area(c: int) -> float:
        return float(wfs("nhdflowline_network", f"comid = {c}", "comid,divdasqkm")[0]["properties"]["divdasqkm"])

    if abs(area(comid) - want) <= 0.2 * want:
        return comid
    x0, y0 = loc["geometry"]["coordinates"][:2]
    near = set()
    for dx in (-0.01, -0.005, 0, 0.005, 0.01):
        for dy in (-0.01, -0.005, 0, 0.005, 0.01):
            p = get_json(f"{NLDI}/comid/position?coords=POINT({x0 + dx:.6f}%20{y0 + dy:.6f})&f=json")
            near.add(int(p["features"][0]["properties"]["comid"]))
    best = min(near, key=lambda c: abs(area(c) - want))
    print(f"  USGS {site}: NLDI's flowline {comid} drains {area(comid):.0f} km2, the gauge {want:.0f}; {best} ({area(best):.0f} km2) instead", flush=True)
    return best


def land(comid: int) -> tuple[dict[int, dict], float]:
    """The flowlines draining through `comid`, by divergence-routed walk, and the longest flow path (km)."""
    up = get_json(f"{NLDI}/comid/{comid}/navigation/UT/flowlines?distance=1000&f=json")
    ids = sorted({int(f["properties"]["nhdplus_comid"]) for f in up["features"]} | {comid})
    fl: dict[int, dict] = {}
    for i in range(0, len(ids), 80):
        for f in wfs("nhdflowline_network", f"comid IN ({','.join(map(str, ids[i:i + 80]))})", PROPS):
            fl[int(f["properties"]["comid"])] = f["properties"]
    into = collections.defaultdict(list)
    for a in fl.values():
        into[a["tonode"]].append(int(a["comid"]))
    keep: set[int] = set()
    stack = [comid]
    while stack:
        c = stack.pop()
        if c in keep:
            continue
        keep.add(c)
        if c != comid and int(fl[c].get("divergence") or 0) == 2:
            continue  # a minor path: above it is the river it left
        stack += into.get(fl[c]["fromnode"], [])
    longest: dict[int, float] = {}

    def path(c: int) -> float:  # the longest chain from c's top down to its foot
        if c not in longest:
            ups = [u for u in into.get(fl[c]["fromnode"], []) if u in keep] if (c == comid or int(fl[c].get("divergence") or 0) != 2) else []
            longest[c] = float(fl[c]["lengthkm"]) + max((path(u) for u in ups), default=0.0)
        return longest[c]

    sys.setrecursionlimit(100_000)
    return {c: fl[c] for c in keep}, path(comid)


def polygons(comids: set[int]) -> list[list[list[tuple[float, float]]]]:
    """Each flowline's catchment, as polygon rings (outer first)."""
    out = []
    ids = sorted(comids)
    for i in range(0, len(ids), 50):
        for f in wfs("catchmentsp", f"featureid IN ({','.join(map(str, ids[i:i + 50]))})"):
            g = f["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                out.append([[(float(x), float(y)) for x, y, *_ in ring] for ring in poly])
    return out


def inside(x: float, y: float, ring: list[tuple[float, float]]) -> bool:
    c = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def points(polys, spacing_m: float) -> list[tuple[float, float]]:
    xs = [x for p in polys for x, _ in p[0]]
    ys = [y for p in polys for _, y in p[0]]
    lat0 = (min(ys) + max(ys)) / 2
    dx = spacing_m / (M_PER_DEG * math.cos(math.radians(lat0)))
    dy = spacing_m / M_PER_DEG
    boxes = [(min(x for x, _ in p[0]), min(y for _, y in p[0]), max(x for x, _ in p[0]), max(y for _, y in p[0])) for p in polys]
    out = []
    y = min(ys) + dy / 2
    while y < max(ys):
        x = min(xs) + dx / 2
        while x < max(xs):
            for p, (w, s, e, n) in zip(polys, boxes):
                if w <= x <= e and s <= y <= n and inside(x, y, p[0]) and not any(inside(x, y, h) for h in p[1:]):
                    out.append((x, y))
                    break
            x += dx
        y += dy
    return out


def sample(path: str, pts: list[tuple[float, float]], valid=lambda v: True) -> np.ndarray:
    """Values of a raster (in longitude-latitude) at points, read through one window."""
    ds = gdal.Open(path)
    x0, px, _, y0, _, py = ds.GetGeoTransform()
    cols = [int((x - x0) / px) for x, _ in pts]
    rows = [int((y - y0) / py) for _, y in pts]
    c0, r0 = max(0, min(cols)), max(0, min(rows))
    c1, r1 = min(ds.RasterXSize - 1, max(cols)), min(ds.RasterYSize - 1, max(rows))
    a = ds.GetRasterBand(1).ReadAsArray(c0, r0, c1 - c0 + 1, r1 - r0 + 1).astype(float)
    v = np.array([a[r - r0, c - c0] if r0 <= r <= r1 and c0 <= c <= c1 else np.nan for c, r in zip(cols, rows)])
    return v[np.array([np.isfinite(x) and valid(x) for x in v])]


def slope_pct(pts: list[tuple[float, float]]) -> float:
    """Mean land slope (%) at the points, from 3DEP 1 arc-second tiles."""
    tiles = collections.defaultdict(list)
    for x, y in pts:
        tiles[(math.floor(y) + 1, -math.floor(x))].append((x, y))
    vals = []
    for (n, w), ps in tiles.items():
        ds = gdal.Open("/vsicurl/" + DEM.format(n=n, w=w))
        x0, px, _, y0, _, py = ds.GetGeoTransform()
        cols = [int((x - x0) / px) for x, _ in ps]
        rows = [int((y - y0) / py) for _, y in ps]
        c0, r0 = max(1, min(cols) - 1), max(1, min(rows) - 1)
        c1, r1 = min(ds.RasterXSize - 2, max(cols) + 1), min(ds.RasterYSize - 2, max(rows) + 1)
        z = ds.GetRasterBand(1).ReadAsArray(c0 - 1, r0 - 1, c1 - c0 + 3, r1 - r0 + 3).astype(float)
        lat = (ps[0][1])
        mx, my = px * M_PER_DEG * math.cos(math.radians(lat)), -py * M_PER_DEG
        gy, gx = np.gradient(z, my, mx)
        s = np.hypot(gx, gy) * 100.0
        for c, r in zip(cols, rows):
            if r0 <= r <= r1 and c0 <= c <= c1:
                vals.append(s[r - r0 + 1, c - c0 + 1])
    return float(np.mean(vals))


def build(config: Path) -> dict:
    cfg = tomllib.loads(config.read_text(encoding="utf-8"))
    out = {"built": date.today().isoformat(), "sources": "NHDPlus V2 (ref:nhdplus) through NLDI (ref:nldi); GCN250 (ref:gcn250); "
           "USGS 3DEP 1 arc-second (ref:usgs3dep); Weather Service points (ref:nws_api)", "catchments": {}}
    for g in cfg["gauge"]:
        comid = outlet_comid(g["outlet"])
        fl, length_km = land(comid)
        area = sum(float(a.get("areasqkm") or 0) for a in fl.values())
        polys = polygons(set(fl))
        fine, coarse = points(polys, FINE_M), points(polys, COARSE_M)
        cn = {}
        for k, f in GCN250.items():
            v = sample(f"/vsicurl/https://ndownloader.figshare.com/files/{f}", fine, lambda x: 0 < x <= 100)
            cn[k] = round(float(v.mean()), 1)
        slope = slope_pct(fine)
        lag = runoff.lag_hours(length_km * 1000, slope, cn["average"])
        cx, cy = float(np.mean([p[0] for p in fine])), float(np.mean([p[1] for p in fine]))
        pt = get_json(NWS.format(lat=cy, lon=cx), {"Accept": "application/geo+json"})["properties"]
        out["catchments"][g["id"]] = {
            "outlet_comid": comid, "flowlines": len(fl), "area_km2": round(area, 1), "flow_length_km": round(length_km, 1),
            "cn": cn, "slope_pct": round(slope, 1), "lag_h": round(lag, 1), "centre": [round(cx, 4), round(cy, 4)],
            "forecast": {"office": pt["gridId"], "x": pt["gridX"], "y": pt["gridY"]},
            "points": [[round(x, 4), round(y, 4)] for x, y in (coarse or [(cx, cy)])],
        }
        print(f"{g['id']}: {area:.0f} km2, {len(fl)} flowlines, longest path {length_km:.1f} km, CN {cn}, slope {slope:.1f}%, "
              f"lag {lag:.1f} h, {len(fine)} / {len(coarse)} points, forecast {pt['gridId']} {pt['gridX']},{pt['gridY']}", flush=True)
    return out


if __name__ == "__main__":
    arg = Path(sys.argv[1])
    config, out = (arg / "virtual_gauges.toml", arg / "catchments.json") if arg.is_dir() else (arg, arg.with_suffix(".json"))
    data = build(config)
    out.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
