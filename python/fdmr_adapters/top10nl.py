"""Kadaster's national topographic map of the Netherlands at 1:10,000 (BRT
TOP10NL) through PDOK: its water polygons (`waterdeel_vlak`), for measuring
a river's water width where no cross-sections are published (issue #23).
CC BY 4.0.

Each polygon is a piece of open water as mapped from aerial photographs
(`bronactualiteit` gives the photograph's date); a river is many touching
pieces. Only running water is read (`typewater` "waterloop"): lakes, gravel
pits and harbours (`meer, plas`, `havenbekken`) are left out, so a width
measured across a river stops at its banks, not across a pit beside it. Read
29 Nov 2026 from the OGC API.

References: ref:pdok_top10nl (references.toml).
"""

from __future__ import annotations

import urllib.parse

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


def water(bbox: tuple[float, float, float, float], kinds: tuple[str, ...] = RUNNING, get=get_json) -> list[dict]:
    """The running-water polygons touching bbox (west, south, east, north),
    lon/lat: each {rings: [[(lon, lat), ...], ...], name, date}, rings outer first."""
    url = f"{BASE}/waterdeel_vlak/items?" + urllib.parse.urlencode(
        {"f": "json", "limit": 1000, "bbox": ",".join(str(v) for v in bbox)})
    out = []
    while url:
        d = get(url)
        for f in d.get("features", []):
            p = f.get("properties", {})
            if p.get("typewater") not in kinds:
                continue
            for poly in _rings(f.get("geometry") or {}):
                out.append({"rings": [[(float(x), float(y)) for x, y, *_ in ring] for ring in poly],
                            "name": p.get("naamnl"), "date": p.get("bronactualiteit")})
        url = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None)
    return out
