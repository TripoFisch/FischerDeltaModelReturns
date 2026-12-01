"""NOAA NCEI's Continuously Updated Digital Elevation Model (CUDEM) at 1/9
arc-second (about 3 m): topobathymetric, land and the water's bed alike, in
metres above NAVD88, for the coasts and estuaries of the United States. A
national adapter. Not subject to copyright within the United States (NCEI's
metadata), not for navigation.

Read point by point, many points a request, through NCEI's mosaic image
service (getSamples, posted), held to the 1/9 arc-second CUDEM tiles alone
(their names start `ncei19`): where the service would fall back to a coarser
model (a 1/3 arc-second DEM on mean high water, the Coastal Relief Model,
ETOPO), the point is None instead, so every level here is CUDEM's, on one
datum, and a channel off its tiles is said to be unsurveyed, not given a
coarse model's land. The service answers a batch with no point on those
tiles with an error (HTTP 400, "Invalid or missing input parameters", seen
30 Nov 2026 where CUDEM has no tile): such a batch is None throughout.
Read 30 Nov 2026.

References: ref:ncei_cudem (references.toml).
"""

from __future__ import annotations

import json
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

from . import http

URL = "https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer/getSamples"
ATTRIBUTION = "NOAA NCEI, Continuously Updated Digital Elevation Model (CUDEM), 1/9 arc-second"
DATUM = "NAVD88"
TILES = "Name LIKE 'ncei19%'"  # CUDEM's 1/9 arc-second tiles (ncei19_n<lat>_w<lon>_<year>v<n>)
BATCH = 500  # points a request (FDMR's choice: the service answers 500 in a few seconds)
WORKERS = 4  # requests at once (FDMR's choice: gentle on a shared public service)
NONE_ON_TILES = 400  # the error code the service answers when no point of a batch is on the tiles (module docstring)


def _post(url: str, form: dict) -> dict:
    return json.loads(http.request(url, method="POST", data=urllib.parse.urlencode(form).encode(),
                                   headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=120))


def samples(points: list[tuple[float, float]], post=_post) -> list[float | None]:
    """CUDEM's elevation at each point (lon, lat), in order: m above NAVD88, or
    None off its tiles."""
    form = {
        "geometry": json.dumps({"points": [[round(x, 7), round(y, 7)] for x, y in points], "spatialReference": {"wkid": 4326}}),
        "geometryType": "esriGeometryMultipoint",
        "mosaicRule": json.dumps({"mosaicMethod": "esriMosaicAttribute", "where": TILES}),
        "returnFirstValueOnly": "true",
        "f": "json",
    }
    d = post(URL, form)
    if "error" in d:
        if d["error"].get("code") == NONE_ON_TILES:
            return [None] * len(points)
        raise ValueError(f"NCEI CUDEM: {d['error'].get('message', d['error'])}")
    out: list[float | None] = [None] * len(points)
    for s in d.get("samples", []):
        try:
            v = float(s["value"])
        except (TypeError, ValueError, KeyError):
            continue
        if v > -9000:  # -9999: no data
            out[int(s["locationId"])] = v
    return out


def bed_levels(points: list[tuple[float, float]], post=_post, workers: int = WORKERS) -> list[float | None]:
    """Elevations at many points (lon, lat), in order, BATCH a request."""
    chunks = [points[i:i + BATCH] for i in range(0, len(points), BATCH)]
    with ThreadPoolExecutor(workers) as ex:
        parts = list(ex.map(lambda c: samples(c, post), chunks))
    return [v for p in parts for v in p]
