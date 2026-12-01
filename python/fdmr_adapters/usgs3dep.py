"""The USGS 3D Elevation Program's bare-earth elevation (3DEP), as a grid
over a box, from its ImageServer (exportImage): metres on NAVD88 over the
conterminous United States, in longitude and latitude cells.

The service mixes 3DEP's sources at the resolution asked; water surfaces are
hydro-flattened, so a river's own cells read its surface at the survey, not
its bed.

The service keeps its pixels square in the image's own units (degrees here):
asked for cells longer east-west than north-south, as cells square on the
ground are, it widens the box north-south about its middle to fit and hands
back other ground than the box's (found 30 Nov 2026: 40 rows off at the edge
of a 1571 x 1700 grid over the Delta, 11 m cells). So the grid is asked for on
cells square in degrees, the finer of the two sides, and each row is then
taken onto the cells asked for, linearly.

References: ref:usgs3dep_image (references.toml). Public domain (USGS).
"""

from __future__ import annotations

import io
import urllib.parse

import numpy as np

from . import http

URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
MAX_PIXELS = 8000  # the service's largest image side (its own maxImageWidth, read 29 Nov 2026)
NO_DATA = -9999.0


def grid(bbox: tuple[float, float, float, float], cell_deg: tuple[float, float], get=http.request) -> np.ndarray:
    """Elevations (m, NAVD88) over the box (west, south, east, north), rows
    from north to south, each cell `cell_deg` (lon, lat) degrees; NaN where
    the service has none. Its cell centres are at west + (j + 0.5) * dlon,
    north - (i + 0.5) * dlat."""
    w, s, e, n = bbox
    dlon, dlat = cell_deg
    nx, ny = round((e - w) / dlon), round((n - s) / dlat)
    p = min(dlon, dlat)  # the service's square cell
    mx, my = int(np.ceil(nx * dlon / p - 1e-9)), int(np.ceil(ny * dlat / p - 1e-9))
    if mx > MAX_PIXELS or my > MAX_PIXELS:
        raise ValueError(f"{mx} x {my} cells is more than the service gives at once")
    a = _image((w, n - my * p, w + mx * p, n), mx, my, get)
    # Onto the cells asked for: rows, then columns, linearly between the square cells' centres.
    if dlat != p:
        at = (np.arange(ny) + 0.5) * dlat / p - 0.5
        a = np.array([np.interp(at, np.arange(my), col) for col in a.T]).T
    if dlon != p:
        at = (np.arange(nx) + 0.5) * dlon / p - 0.5
        a = np.array([np.interp(at, np.arange(mx), row) for row in a])
    return a[:ny, :nx]


def _image(box: tuple[float, float, float, float], nx: int, ny: int, get) -> np.ndarray:
    """One image of nx by ny cells, square in degrees, over the box; NaN where the service has no ground."""
    import tifffile

    w, s, e, n = box
    q = urllib.parse.urlencode({
        "bbox": f"{w},{s},{e},{n}", "bboxSR": 4326, "imageSR": 4326, "size": f"{nx},{ny}", "format": "tiff",
        "pixelType": "F32", "noData": NO_DATA, "interpolation": "RSP_BilinearInterpolation", "f": "image",
    })
    a = tifffile.imread(io.BytesIO(get(f"{URL}?{q}", timeout=300))).astype(float)
    if a.shape != (ny, nx):
        raise ValueError(f"3DEP gave {a.shape[1]} x {a.shape[0]} cells for {nx} x {ny}")
    return np.where(a <= NO_DATA + 1, np.nan, a)
