"""The US National Weather Service's daily precipitation analysis: radar
estimates adjusted to rain gauges by the River Forecast Centers (multisensor
"Stage IV"), on a polar-stereographic grid of about 4.8 km (the HRAP grid),
each file the 24 hours to 12:00 UTC on its date, beside the PRISM 1991-2020
normal for that day. A national adapter (US). No login.

Stored under source `nws-precip`, site the area's name, at 12:00 UTC on the
file's date (the end of its 24 hours), as the mean over the area's cells:
`precipitation_24h` and `precipitation_normal_24h` (mm).
Only valid cells contribute to each mean. Where coverage is partial, the
qualifier gives the number of valid cells out of those selected for the area.

References: ref:nws_precip (references.toml).
"""

from __future__ import annotations

import io
import math
import time

import numpy as np

from . import http
from .areas import members

SOURCE = "nws-precip"
URL = "https://water.noaa.gov/resources/downloads/precip/stageIV/{y}/{m:02d}/{d:02d}/nws_precip_1day_{y}{m:02d}{d:02d}_conus.nc"
INCH_MM = 25.4
DAY = 86_400
NOON = DAY // 2
EARTH_R = 6_371_200.0  # the grid's own sphere (its crs attribute)
LON0, LAT_TS = -105.0, 60.0
PARAMETERS = {"observation": "precipitation_24h", "normal": "precipitation_normal_24h"}


def lonlat(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The grid's projected x, y (m) to longitude and latitude (degrees): the
    north polar stereographic projection on a sphere, true at 60 N, inverse
    (Snyder 1987, ref:snyder1987, Map Projections: A Working Manual, USGS Professional Paper
    1395, the stereographic projection, polar aspect on the sphere). The
    grid's south-west cell comes out at 23.120 N, 119.024 W, within 0.003
    degrees (about 300 m, a fifteenth of a cell) of the HRAP grid's published
    first point, 23.117 N, 119.023 W."""
    k0 = (1 + math.sin(math.radians(LAT_TS))) / 2
    rho = np.hypot(x, y)
    c = 2 * np.arctan(rho / (2 * EARTH_R * k0))
    lat = np.degrees(np.pi / 2 - c)
    lon = LON0 + np.degrees(np.arctan2(x, -y))
    return lon, lat


def _get(url: str) -> bytes:
    return http.request(url, timeout=180)


def valid_amount(amount: float | None) -> bool:
    """Whether a precipitation depth is usable, including a measured zero."""
    return amount is not None and math.isfinite(amount) and amount >= 0.0


def read(data: bytes) -> dict[str, np.ndarray]:
    import h5py

    out = {}
    with h5py.File(io.BytesIO(data), "r") as f:
        for k in PARAMETERS:
            dataset = f[k]
            a = np.array(dataset, dtype=float)
            invalid = ~np.isfinite(a) | (a < 0.0)
            for attribute in ("_FillValue", "missing_value"):
                for fill in np.ravel(dataset.attrs.get(attribute, [])):
                    invalid |= a == fill
            a[invalid] = np.nan
            out[k] = a
        for k in ("x", "y"):
            out[k] = np.array(f[k], dtype=float)
        out["time"] = float(np.array(f["time"]))
    return out


class NwsPrecipAdapter:
    def __init__(self, store, get=_get) -> None:
        self.store = store
        self.get = get

    def fetch(self, areas: list[dict], start: int, end: int) -> int:
        """Fill missing or invalid area-days for the UTC dates of [start, end].
        Returns how many values were stored."""
        from fdmr_store import Value

        n = 0
        errors: list[str] = []
        first, last = start // DAY * DAY, end // DAY * DAY
        held = {
            (a["site"], p): {v.t for v in self.store.values(SOURCE, a["site"], p, first + NOON, last + NOON + 1)
                            if valid_amount(v.value)}
            for a in areas for p in PARAMETERS.values()
        }
        cache: dict | None = None
        for day in range(first, last + DAY, DAY):
            t = day + NOON
            missing = {(site, p) for (site, p), dates in held.items() if t not in dates}
            if not missing:
                continue
            y, m, d = time.gmtime(day)[:3]
            try:
                g = read(self.get(URL.format(y=y, m=m, d=d)))
            except Exception as e:  # noqa: BLE001
                if http.not_posted(e) and day >= last - 2 * DAY:
                    print(f"nws-precip {y}-{m:02d}-{d:02d} not posted yet", flush=True)
                else:
                    errors.append(f"{y}-{m:02d}-{d:02d}: {e}")
                continue
            if cache is None:
                xx, yy = np.meshgrid(g["x"], g["y"])
                lon, lat = lonlat(xx, yy)
                cache = {a["site"]: members(lat, lon, a) for a in areas}
            for site, mask in cache.items():
                for key, p in PARAMETERS.items():
                    if (site, p) not in missing:
                        continue
                    cells = g[key][mask]
                    valid = cells[np.isfinite(cells)]
                    if valid.size:
                        amount = float(valid.mean()) * INCH_MM
                        qualifier = f"valid_cells={valid.size}/{cells.size}" if valid.size < cells.size else None
                        if valid_amount(amount):
                            n += self.store.put_values(SOURCE, site, p, "mm", [Value(t, amount, qualifier)])
        if errors:
            raise http.PartialFetch(n, errors)
        return n
