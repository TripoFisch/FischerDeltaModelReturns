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
import hashlib
import json
import re
import time
from dataclasses import dataclass
from urllib.error import HTTPError
from urllib.parse import urlsplit, urlunsplit
from zipfile import BadZipFile

import numpy as np

from . import http


@dataclass(frozen=True)
class Currents:
    t: np.ndarray  # [time], s since 1970 UTC
    lat: np.ndarray  # [lat]
    lon: np.ndarray  # [lon]
    u: np.ndarray  # [time, lat, lon], m/s, NaN where none
    v: np.ndarray
    provenance: dict | None = None


class RadarFetchError(RuntimeError):
    """Bounded evidence from HTTPError exposed by the shared HTTP client.

    Terminal retried errors (such as HTTP 503) are wrapped by that client as
    RuntimeError; their message is recorded, without claiming a status/body.
    """

    def __init__(self, details: dict):
        self.details = details
        super().__init__(f"HF radar {details['dataset']} HTTP {details.get('http_status', 'unknown')}: "
                         f"{details['error_excerpt']} ({details['url']})")


def _safe_url(url: str) -> str:
    parts = urlsplit(url)
    host = parts.hostname or ""
    if parts.port:
        host += f":{parts.port}"
    return urlunsplit((parts.scheme, host, parts.path, parts.query, ""))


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
        t, lat, lon = var("time"), var("latitude"), var("longitude")
        result = Currents(t, lat, lon, u, v)
        _validate_geometry(result)
        return result


def _validate_geometry(value: Currents) -> None:
    if (any(a.ndim != 1 or not len(a) or not np.isfinite(a).all() or np.any(np.diff(a) <= 0)
            for a in (value.t, value.lat, value.lon))
            or value.u.shape != (len(value.t), len(value.lat), len(value.lon)) or value.v.shape != value.u.shape):
        raise ValueError("HF radar coordinate/array geometry is invalid")


def fetch(server: str, dataset: str, box: tuple[float, float, float, float], hours: int) -> Currents:
    url = query(server, dataset, box, hours)
    details = {"dataset": dataset, "url": _safe_url(url), "requested_hours": hours, "attempted_at": int(time.time())}
    try:
        payload = http.request(url, timeout=180)
    except HTTPError as error:
        excerpt = re.sub(r"[\x00-\x1f\x7f]+", " ", error.read(2048).decode("utf8", "replace"))[:2048]
        raise RadarFetchError({**details, "http_status": error.code, "error_excerpt": excerpt or str(error.reason)}) from error
    result = parse_nc(payload)
    return Currents(result.t, result.lat, result.lon, result.u, result.v,
                    {**details, "fetched_at": int(time.time()), "payload_sha256": hashlib.sha256(payload).hexdigest(),
                     "payload_bytes": len(payload), "returned_window": [float(result.t.min()), float(result.t.max())]})


RECHECK_HOURS = 6  # the latest hours are asked for again: late radar data fill them in


def fetch_cached(server: str, dataset: str, box: tuple[float, float, float, float], hours: int, cache) -> Currents:
    """As fetch, keeping the hours already fetched in `cache` (an .npz file):
    only the hours since the newest one held, and the last RECHECK_HOURS
    again, are asked for (#40: the whole window was fetched every cycle)."""
    from pathlib import Path

    cache = Path(cache)
    old = None
    cache_read_error = None
    if cache.exists():
        try:
            with np.load(cache) as z:
                if (tuple(z["box"]) == tuple(box) and str(z["dataset"]) == dataset
                        and ("server" not in z or str(z["server"]) == server.rstrip("/"))):
                    candidate = Currents(z["t"], z["lat"], z["lon"], z["u"], z["v"])
                    _validate_geometry(candidate)
                    old = candidate
        except (OSError, ValueError, KeyError, TypeError, EOFError, BadZipFile) as error:
            # Recover with the full requested window. Bad bytes remain available
            # for diagnosis unless a fresh, validated response replaces them.
            cache_read_error = {"type": type(error).__name__, "message": str(error)[:2048]}
    cache_evidence = {"cache_read_error": cache_read_error} if cache_read_error else {}
    ask = hours
    if old is not None and len(old.t):
        ask = min(hours, int((time.time() - float(old.t.max())) // 3600) + RECHECK_HOURS)
    status_path = cache.with_suffix(".status.json")
    try:
        previous = json.loads(status_path.read_bytes()) if status_path.exists() else {}
        if not isinstance(previous, dict):
            previous = {}
    except (ValueError, OSError):
        previous = {}  # a damaged status receipt must not prevent a fresh observation fetch
    def status(value):
        temporary = status_path.with_suffix(".tmp.json")
        temporary.write_text(json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n")
        temporary.replace(status_path)
    try:
        new = fetch(server, dataset, box, max(ask, 2))
    except Exception as error:
        status({"status": "failed_refresh", "attempted_at": int(time.time()),
                "error": error.details if isinstance(error, RadarFetchError) else {"message": str(error)[:2048]},
                **cache_evidence,
                "last_success": previous.get("last_success"),
                "retained_cache_window": [float(old.t.min()), float(old.t.max())] if old is not None and len(old.t) else None})
        raise  # a retained cache is never labelled as a successful current comparison
    same_grid = old is not None and np.array_equal(old.lat, new.lat) and np.array_equal(old.lon, new.lon)
    if same_grid:
        keep = ~np.isin(old.t, new.t)
        t = np.concatenate([old.t[keep], new.t])
        order = np.argsort(t)
        u = np.concatenate([old.u[keep], new.u])[order]
        v = np.concatenate([old.v[keep], new.v])[order]
        t = t[order]
    else:
        t, u, v = new.t, new.u, new.v
    t, u, v = t[-hours:], u[-hours:], v[-hours:]
    provenance = {"latest_fetch": new.provenance, "window": [float(t.min()), float(t.max())],
                  **cache_evidence,
                  "cached_hours_retained": int(np.isin(t, old.t[keep]).sum()) if same_grid else 0,
                  "grid_changed": old is not None and not same_grid,
                  "depth": "radar surface currents; depth-averaged model comparisons are not an identical-layer test"}
    out = Currents(t, new.lat, new.lon, u, v, provenance)
    tmp = cache.with_suffix(".tmp.npz")
    np.savez(tmp, t=t, lat=new.lat, lon=new.lon, u=u, v=v, box=np.array(box), dataset=np.array(dataset), server=np.array(server.rstrip("/")))
    tmp.replace(cache)
    status({"status": "success", "last_success": {"completed_at": int(time.time()), **provenance}})
    return out
