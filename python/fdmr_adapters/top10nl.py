"""Kadaster's national topographic map of the Netherlands at 1:10,000 (BRT
TOP10NL) through PDOK: its water polygons (`waterdeel_vlak`), for measuring
a river's water width where no cross-sections are published (issue #23).
CC BY 4.0.

Each polygon is a piece of open water as mapped from aerial photographs
(`bronactualiteit` gives the photograph's date); a river is many touching
pieces. By default only running water is read (`typewater` "waterloop"):
lakes and gravel pits (`meer, plas`) are left out, so a width measured across
a river stops at its banks, not across a pit beside it. Each polygon also
carries its use (`functie`: "haven" for a harbour basin, which TOP10NL types
as running water) and whether the tide reaches it (`getijdeinvloed`, "ja" or
"nee"): what `basins` reads, the tidal harbours beside a network's channels
(#153). Read 29 Nov and 1 Dec 2026 from the OGC API.

References: ref:pdok_top10nl (references.toml).
"""

from __future__ import annotations

import math
import urllib.parse

from fdmr_geo import M_PER_DEG

from . import http

BASE = "https://api.pdok.nl/kadaster/brt-top10nl/ogc/v1/collections"
ATTRIBUTION = "Kadaster, BRT TOP10NL (PDOK), CC BY 4.0"
RUNNING = ("waterloop",)  # TOP10NL's typewater for rivers, streams and canals


def get_json(url: str) -> dict:
    return http.get_json(url, accept="application/geo+json", timeout=120)


def _rings(geom: dict) -> list[list[list[list[float]]]]:
    """A polygon's rings (outer first, then holes), per polygon."""
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def water(bbox: tuple[float, float, float, float], kinds: tuple[str, ...] | None = RUNNING, get=get_json) -> list[dict]:
    """The water polygons of the given `typewater` kinds (all, for None)
    touching bbox (west, south, east, north), lon/lat: each {rings: [[(lon,
    lat), ...], ...], name, date, function, tidal}, rings outer first; `tidal`
    True where TOP10NL marks the tide's reach (getijdeinvloed "ja")."""
    url = f"{BASE}/waterdeel_vlak/items?" + urllib.parse.urlencode(
        {"f": "json", "limit": 1000, "bbox": ",".join(str(v) for v in bbox)})
    out = []
    while url:
        d = get(url)
        for f in d.get("features", []):
            p = f.get("properties", {})
            if kinds is not None and p.get("typewater") not in kinds:
                continue
            for poly in _rings(f.get("geometry") or {}):
                out.append({"rings": [[(float(x), float(y)) for x, y, *_ in ring] for ring in poly],
                            "name": p.get("naamnl"), "date": p.get("bronactualiteit"), "function": p.get("functie"),
                            "tidal": p.get("getijdeinvloed") == "ja"})
        url = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None)
    return out


def ring_area_m2(ring: list[tuple[float, float]]) -> float:
    """A ring's area (m2), lon/lat on a plane about its mean latitude (the shoelace formula)."""
    if len(ring) < 3:
        return 0.0
    lat0 = sum(p[1] for p in ring) / len(ring)
    k = M_PER_DEG * math.cos(math.radians(lat0))
    x = [p[0] * k for p in ring]
    y = [p[1] * M_PER_DEG for p in ring]
    n = len(ring)
    return abs(sum(x[i] * y[(i + 1) % n] - x[(i + 1) % n] * y[i] for i in range(n))) / 2.0


def basins(bbox: tuple[float, float, float, float], functions: tuple[str, ...] | None = ("haven",), tidal: bool | None = True,
           names: tuple[str, ...] | None = None, get=get_json) -> list[dict]:
    """The water polygons with their centre (the mean of the outer ring)
    inside bbox, of the uses `functions` (TOP10NL's `functie`; "haven" a
    harbour basin; None, any), the tide reaching them or not (`tidal`; None,
    either) and, given `names`, named one of them: each {name, function,
    tidal, lon, lat, area_m2}, its area less its holes. By its centre a
    polygon falls in one bbox only."""
    w, s, e, n = bbox
    out = []
    for p in water(bbox, kinds=None, get=get):
        if functions is not None and p["function"] not in functions:
            continue
        if tidal is not None and p["tidal"] != tidal:
            continue
        if names is not None and p["name"] not in names:
            continue
        outer = p["rings"][0]
        lon = sum(q[0] for q in outer) / len(outer)
        lat = sum(q[1] for q in outer) / len(outer)
        if not (w <= lon <= e and s <= lat <= n):
            continue
        area = ring_area_m2(outer) - sum(ring_area_m2(r) for r in p["rings"][1:])
        out.append({"name": p["name"], "function": p["function"], "tidal": p["tidal"], "lon": round(lon, 5),
                    "lat": round(lat, 5), "area_m2": round(area, 1)})
    return out
