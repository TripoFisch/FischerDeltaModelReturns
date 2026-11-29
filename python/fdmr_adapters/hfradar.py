"""High-frequency radar surface currents (the US IOOS national network), from
an ERDDAP griddap dataset such as NOAA CoastWatch's `ucsdHfrW500` (US West
Coast, 500 m, hourly). A national adapter.

Returns gridded eastward and northward surface current, m/s, for a box and
the last N hours: the radar measures the top metre or so of the water.
Read from ERDDAP's NetCDF-3 file with scipy.

References: ref:hfradar (references.toml).
"""

from __future__ import annotations

import io
from dataclasses import dataclass

import numpy as np

from . import http


@dataclass(frozen=True)
class Currents:
    t: np.ndarray  # [time], s since 1970 UTC
    lat: np.ndarray  # [lat]
    lon: np.ndarray  # [lon]
    u: np.ndarray  # [time, lat, lon], m/s, NaN where none
    v: np.ndarray


def query(server: str, dataset: str, box: tuple[float, float, float, float], hours: int) -> str:
    """The griddap URL for the last `hours` hours over box (south, north, west, east)."""
    s, n, w, e = box
    sel = f"[last-{hours - 1}:1:last][({s}):1:({n})][({w}):1:({e})]"
    return f"{server.rstrip('/')}/griddap/{dataset}.nc?water_u{sel},water_v{sel}"


def parse_nc(data: bytes) -> Currents:
    from scipy.io import netcdf_file

    with netcdf_file(io.BytesIO(data), mmap=False) as f:
        def var(name):
            x = f.variables[name]
            a = np.array(x.data, dtype=float)
            fill = getattr(x, "_FillValue", None)
            if fill is not None:
                a[a == float(fill)] = np.nan
            return a

        u, v = var("water_u"), var("water_v")
        u[np.abs(u) > 10] = np.nan  # fill values that carry no attribute
        v[np.abs(v) > 10] = np.nan
        return Currents(var("time"), var("latitude"), var("longitude"), u, v)


def fetch(server: str, dataset: str, box: tuple[float, float, float, float], hours: int) -> Currents:
    return parse_nc(http.request(query(server, dataset, box, hours), timeout=180))


RECHECK_HOURS = 6  # the latest hours are asked for again: late radar data fill them in


def fetch_cached(server: str, dataset: str, box: tuple[float, float, float, float], hours: int, cache) -> Currents:
    """As fetch, keeping the hours already fetched in `cache` (an .npz file):
    only the hours since the newest one held, and the last RECHECK_HOURS
    again, are asked for (#40: the whole window was fetched every cycle)."""
    from pathlib import Path

    cache = Path(cache)
    old = None
    if cache.exists():
        with np.load(cache) as z:
            if tuple(z["box"]) == tuple(box) and str(z["dataset"]) == dataset:
                old = Currents(z["t"], z["lat"], z["lon"], z["u"], z["v"])
    ask = hours
    if old is not None and len(old.t):
        import time

        ask = min(hours, int((time.time() - float(old.t.max())) // 3600) + RECHECK_HOURS)
    new = fetch(server, dataset, box, max(ask, 2))
    if old is not None and old.u.shape[1:] == new.u.shape[1:]:
        keep = ~np.isin(old.t, new.t)
        t = np.concatenate([old.t[keep], new.t])
        order = np.argsort(t)
        u = np.concatenate([old.u[keep], new.u])[order]
        v = np.concatenate([old.v[keep], new.v])[order]
        t = t[order]
    else:
        t, u, v = new.t, new.u, new.v
    t, u, v = t[-hours:], u[-hours:], v[-hours:]
    out = Currents(t, new.lat, new.lon, u, v)
    tmp = cache.with_suffix(".tmp.npz")
    np.savez(tmp, t=t, lat=new.lat, lon=new.lon, u=u, v=v, box=np.array(box), dataset=np.array(dataset))
    tmp.replace(cache)
    return out
