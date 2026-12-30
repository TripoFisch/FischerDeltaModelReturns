"""Acquire only bounded, unpaginated public vector data."""

import sys
from pathlib import Path
from urllib.parse import urlencode

from catalogue import BBOX, NHD, NWI, fetch


def url(endpoint, layer):
    q = {
        "geometry": BBOX,
        "geometryType": "esriGeometryEnvelope",
        "inSR": 4326,
        "outSR": 4326,
        "spatialRel": "esriSpatialRelIntersects",
        "where": "1=1",
        "outFields": "*",
        "returnGeometry": "true",
        "f": "geojson",
    }
    return endpoint + "/" + str(layer) + "/query?" + urlencode(q)


LAYERS = {
    "flow": url(NHD, 6),
    "area": url(NHD, 9),
    "water": url(NHD, 12),
    "wetlands": url(NWI, 0),
}
if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    fetch(Path(sys.argv[1]), LAYERS)
