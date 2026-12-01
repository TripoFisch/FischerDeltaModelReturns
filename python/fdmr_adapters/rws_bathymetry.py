"""Rijkswaterstaat's measured bed levels of the Dutch inland and coastal
waters ("Bathymetrie Nederland - binnenwateren 1 mtr", bodemhoogte_1mtr): a
1 m grid, each cell the mean of the soundings in it, in m above NAP, from
Rijkswaterstaat's regional surveys. CC0. Read point by point through the
service's identify call (an ArcGIS MapServer; it offers no coverage
download), for cross-sections of a channel network (issue #23).

The service holds one raster per survey region. Only those referred to NAP
(names ending `_NAP`) are read: the sea-access channels' rasters referred to
LAT (the lowest astronomical tide) are left out, so every level here is on
one datum. A point off every raster (land, or water not surveyed) is None.
Read 29 Nov 2026; the value's key changed by 1 Dec 2026 (`bed_level`).

References: ref:rws_bodemhoogte (references.toml).
"""

from __future__ import annotations

import json
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

from . import http

URL = "https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/bodemhoogte_1mtr/MapServer/identify"
ATTRIBUTION = "Rijkswaterstaat, Bathymetrie Nederland binnenwateren 1 m (bodemhoogte_1mtr), CC0"
DATUM = "NAP"
WORKERS = 16  # requests at once (FDMR's choice: the service answers in about 1 s, some 10-15 points a second)


def _get(url: str) -> dict:
    return json.loads(http.request(url, timeout=60))


def bed_level(lon: float, lat: float, get=_get) -> float | None:
    """The bed level at a point, m above NAP, or None off the survey."""
    q = {"geometry": f"{lon:.7f},{lat:.7f}", "geometryType": "esriGeometryPoint", "sr": 4326, "layers": "all",
         "tolerance": 0, "mapExtent": f"{lon - 0.01},{lat - 0.01},{lon + 0.01},{lat + 0.01}",
         "imageDisplay": "400,400,96", "returnGeometry": "false", "f": "json"}
    d = get(URL + "?" + urllib.parse.urlencode(q))
    for r in d.get("results", []):
        if not str(r.get("layerName", "")).endswith("_NAP"):
            continue
        a = r.get("attributes") or {}
        # The value's key: "Pixel Value"; "Classify.Pixel Value" since the
        # service took a classified renderer (seen 1 Dec 2026), the value the same.
        v = next((a[k] for k in ("Pixel Value", "Classify.Pixel Value") if k in a), None)
        try:
            return float(v)
        except (TypeError, ValueError):
            continue
    return None


def bed_levels(points: list[tuple[float, float]], get=_get, workers: int = WORKERS) -> list[float | None]:
    """Bed levels at many points (lon, lat), in order."""
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(lambda p: bed_level(p[0], p[1], get), points))
