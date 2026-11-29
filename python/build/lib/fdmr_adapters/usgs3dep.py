"""The USGS 3D Elevation Program's bare-earth elevation (3DEP), as a grid
over a box, from its ImageServer (exportImage): metres on NAVD88 over the
conterminous United States, in longitude and latitude cells.

The service mixes 3DEP's sources at the resolution asked; water surfaces are
hydro-flattened, so a river's own cells read its surface at the survey, not
its bed.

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
    import tifffile

    w, s, e, n = bbox
    nx, ny = round((e - w) / cell_deg[0]), round((n - s) / cell_deg[1])
    if nx > MAX_PIXELS or ny > MAX_PIXELS:
        raise ValueError(f"{nx} x {ny} cells is more than the service gives at once")
    q = urllib.parse.urlencode({
        "bbox": f"{w},{s},{e},{n}", "bboxSR": 4326, "imageSR": 4326, "size": f"{nx},{ny}", "format": "tiff",
        "pixelType": "F32", "noData": NO_DATA, "interpolation": "RSP_BilinearInterpolation", "f": "image",
    })
    a = tifffile.imread(io.BytesIO(get(f"{URL}?{q}", timeout=300))).astype(float)
    return np.where(a <= NO_DATA + 1, np.nan, a)
