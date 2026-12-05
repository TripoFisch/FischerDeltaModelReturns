"""High-frequency radar surface currents from official NOAA IOOS products.

Supports NDBC's NetCDF subset service and an explicitly configured ERDDAP
fallback. The provider caches stay separate; provider outages and stale
finite observations are failures, never fresh measurements.

Returns gridded eastward and northward surface current, m/s, for a box and
the last N hours: the radar measures the top metre or so of the water.
Reads NetCDF-3 with scipy, verifies dimensions/units and decodes CF masks and
packing once. Available DOP and site/radial counts are retained for auditing.

References: ref:hfradar (references.toml).
"""

from __future__ import annotations

import io
import hashlib
import json
import re
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit, urlunsplit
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
    quality: dict[str, np.ndarray] | None = None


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


def _text(value) -> str:
    return value.decode("utf8") if isinstance(value, bytes) else str(value)


def parse_nc(data: bytes, *, provider: str = "erddap") -> Currents:
    """Decode CF packing once, before normalizing the provider's variable names.

    NDBC NCSS normally returns already decoded floats; raw packed fixtures are
    also supported. Fill values are masked in the original representation.
    Quality arrays are retained, not silently used to change the score mask.
    """
    from scipy.io import netcdf_file

    if provider not in ("erddap", "ndbc_ncss"):
        raise ValueError(f"Unknown HF radar provider {provider}")
    names = ("water_u", "water_v", "latitude", "longitude") if provider == "erddap" else ("u", "v", "lat", "lon")
    with netcdf_file(io.BytesIO(data), mmap=False) as f:
        dimensions = ("time", names[2], names[3])
        for name in ("time", *names[2:]):
            if f.variables[name].dimensions != (name,):
                raise ValueError(f"HF radar coordinate dimensions are invalid for {name}")
        for name in names[:2]:
            if f.variables[name].dimensions != dimensions:
                raise ValueError(f"HF radar velocity dimensions are invalid for {name}")
        def var(name):
            x = f.variables[name]
            a = np.array(x.data, dtype=float)
            for attr in ("_FillValue", "missing_value"):
                for fill in np.asarray(getattr(x, attr, []), dtype=float).ravel():
                    a[a == fill] = np.nan
            if hasattr(x, "valid_range"):
                lo, hi = np.asarray(x.valid_range, dtype=float)
                a[(a < lo) | (a > hi)] = np.nan
            else:
                if hasattr(x, "valid_min"):
                    a[a < float(x.valid_min)] = np.nan
                if hasattr(x, "valid_max"):
                    a[a > float(x.valid_max)] = np.nan
            return a * float(getattr(x, "scale_factor", 1)) + float(getattr(x, "add_offset", 0))

        u, v = var(names[0]), var(names[1])
        for name, velocity in zip(names[:2], (u, v)):
            units = _text(getattr(f.variables[name], "units", ""))
            if units not in ("m s-1", "m/s", "meters second-1"):
                raise ValueError(f"HF radar {name} has unsupported velocity units {units!r}")
        u[np.abs(u) > 10] = np.nan  # fill values that carry no attribute
        v[np.abs(v) > 10] = np.nan
        t, lat, lon = var("time"), var(names[2]), var(names[3])
        for name, expected in zip(names[2:], ("degrees_north", "degrees_east")):
            if _text(getattr(f.variables[name], "units", "")) != expected:
                raise ValueError(f"HF radar {name} coordinate units must be {expected}")
        tv = f.variables["time"]
        if _text(getattr(tv, "calendar", "standard")) not in ("standard", "gregorian", "proleptic_gregorian"):
            raise ValueError("HF radar time calendar is unsupported")
        match = re.fullmatch(r"(seconds|hours|days) since (.+)", _text(getattr(tv, "units", "")))
        if not match:
            raise ValueError("HF radar time units are unsupported")
        origin = datetime.fromisoformat(match[2].replace("Z", "+00:00"))
        if origin.tzinfo is None:
            origin = origin.replace(tzinfo=timezone.utc)
        t = t * {"seconds": 1, "hours": 3600, "days": 86400}[match[1]] + origin.timestamp()
        quality = {}
        for name in ("hdop", "number_of_sites", "number_of_radials", "DOPx", "DOPy", "dopx", "dopy"):
            if name in f.variables:
                if f.variables[name].dimensions != dimensions:
                    raise ValueError(f"HF radar quality dimensions differ for {name}")
                q = var(name)
                if q.shape != u.shape:
                    raise ValueError(f"HF radar quality shape differs for {name}")
                q[q < 0] = np.nan
                quality[name.lower()] = q
        result = Currents(t, lat, lon, u, v, quality=quality)
        _validate_geometry(result)
        return result


def _validate_geometry(value: Currents) -> None:
    if (any(a.ndim != 1 or not len(a) or not np.isfinite(a).all() or np.any(np.diff(a) <= 0)
            for a in (value.t, value.lat, value.lon))
            or np.any(np.abs(value.lat) > 90) or np.any(np.abs(value.lon) > 180)
            or value.u.shape != (len(value.t), len(value.lat), len(value.lon)) or value.v.shape != value.u.shape
            or any(q.shape != value.u.shape for q in (value.quality or {}).values())):
        raise ValueError("HF radar coordinate/array geometry is invalid")


def _download(url: str, dataset: str, provider: str, timeout: float = 45) -> Currents:
    details = {"dataset": dataset, "provider": provider, "url": _safe_url(url), "attempted_at": int(time.time())}
    try:
        payload = http.request(url, timeout=timeout, retries=0, max_wait_s=0, max_bytes=32_000_000)
    except HTTPError as error:
        excerpt = re.sub(r"[\x00-\x1f\x7f]+", " ", error.read(2048).decode("utf8", "replace"))[:2048]
        raise RadarFetchError({**details, "http_status": error.code, "error_excerpt": excerpt or str(error.reason)}) from error
    if len(payload) > 32_000_000:
        raise ValueError("HF radar response exceeds the bounded subset size")
    result = parse_nc(payload, provider=provider)
    return replace(result, provenance={**details, "fetched_at": int(time.time()), "payload_sha256": hashlib.sha256(payload).hexdigest(),
                                      "payload_bytes": len(payload), "returned_window": [float(result.t.min()), float(result.t.max())]})


def _iso(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_window(server: str, dataset: str, box, start: float, end: float, *, provider="ndbc_ncss", timeout=45) -> Currents:
    """One bounded, fixed window, useful for both acquisition and parity audits."""
    s, n, w, e = box
    if not (0 <= end-start <= 23*3600 and -90 <= s < n <= 90 and -180 <= w < e <= 180):
        raise ValueError("HF radar fixed request must span at most 24 hourly samples and a valid box")
    if provider == "ndbc_ncss":
        params = {"var": ["u", "v", "hdop", "number_of_sites", "number_of_radials"],
                  "south": s, "north": n, "west": w, "east": e, "horizStride": 1,
                  "time_start": _iso(start), "time_end": _iso(end), "timeStride": 1, "accept": "netcdf"}
        url = f"{server.rstrip('/')}/{dataset}?{urlencode(params, doseq=True)}"
    elif provider == "erddap":
        sel = f"[({_iso(start)}):1:({_iso(end)})][({s}):1:({n})][({w}):1:({e})]"
        url = f"{server.rstrip('/')}/griddap/{dataset}.nc?water_u{sel},water_v{sel}"
    else:
        raise ValueError(f"Unknown HF radar provider {provider}")
    result = _download(url, dataset, provider, timeout)
    if result.t.min() < start-1 or result.t.max() > end+1:
        raise ValueError("HF radar response lies outside the requested window")
    dy = float(np.max(np.diff(result.lat))) if len(result.lat) > 1 else 0
    dx = float(np.max(np.diff(result.lon))) if len(result.lon) > 1 else 0
    if result.lat.min() < s-dy or result.lat.max() > n+dy or result.lon.min() < w-dx or result.lon.max() > e+dx:
        raise ValueError("HF radar response lies outside the requested box")
    return result


def _join(chunks: list[Currents]) -> Currents:
    first = chunks[0]
    if any(not np.array_equal(c.lat, first.lat) or not np.array_equal(c.lon, first.lon) for c in chunks):
        raise ValueError("HF radar grid changed between request chunks")
    quality = {key: np.concatenate([_quality(c, key) for c in chunks])
               for key in sorted(set().union(*(set(c.quality or {}) for c in chunks)))}
    result = Currents(np.concatenate([c.t for c in chunks]), first.lat, first.lon,
                      np.concatenate([c.u for c in chunks]), np.concatenate([c.v for c in chunks]),
                      {"chunks": [c.provenance for c in chunks], "provider": first.provenance.get("provider")}, quality)
    _validate_geometry(result)
    return result


def _quality(value: Currents, key: str) -> np.ndarray:
    return value.quality[key] if value.quality is not None and key in value.quality else np.full(value.u.shape, np.nan)


def fetch(server: str, dataset: str, box: tuple[float, float, float, float], hours: int, *, provider="erddap") -> Currents:
    if not 2 <= hours <= 24*16:
        raise ValueError("HF radar window must be 2 through 384 hours")
    if provider == "erddap":
        return _download(query(server, dataset, box, hours), dataset, provider)
    end = int(time.time()//3600)*3600
    chunks = []
    deadline = time.monotonic()+120
    for start in range(end-(hours-1)*3600, end+1, 24*3600):
        remaining = deadline-time.monotonic()
        if remaining <= 0:
            raise TimeoutError("HF radar provider exceeded its 120 second request budget")
        chunks.append(fetch_window(server, dataset, box, start, min(start+23*3600, end),
                                   provider=provider, timeout=min(45, remaining)))
        if time.monotonic() > deadline:
            raise TimeoutError("HF radar provider exceeded its 120 second acceptance budget")
    result = _join(chunks)
    requested_start = end-(hours-1)*3600
    if result.t[0] != requested_start or np.any(np.diff(result.t) != 3600):
        raise ValueError("HF radar response omits requested historical hours")
    return replace(result, provenance={**result.provenance, "requested_hours": hours,
                                       "requested_window": [requested_start, end], "returned_hours": len(result.t),
                                       "terminal_missing_hours": int((end-result.t[-1])/3600)})


def freshness(value: Currents, max_age_hours: float, *, now: float | None = None) -> dict:
    now = time.time() if now is None else now
    if not 0 < max_age_hours <= 24:
        raise ValueError("HF radar maximum age must be within 0 through 24 hours")
    if value.t.max() > now+300:
        raise ValueError("HF radar response contains future observations")
    have = np.any(np.isfinite(value.u) & np.isfinite(value.v), axis=(1, 2))
    if not have.any():
        raise ValueError("HF radar response has no finite paired currents")
    latest = float(value.t[have].max())
    age = (now-latest)/3600
    if age > max_age_hours:
        raise ValueError(f"HF radar latest finite current is {age:.2f} hours old; maximum {max_age_hours:g}")
    return {"checked_at": now, "latest_finite_time": latest, "age_hours": age, "maximum_age_hours": max_age_hours,
            "finite_vectors": int((np.isfinite(value.u) & np.isfinite(value.v)).sum())}


RECHECK_HOURS = 6  # the latest hours are asked for again: late radar data fill them in


def fetch_cached(server: str, dataset: str, box: tuple[float, float, float, float], hours: int, cache,
                 *, provider="erddap", max_age_hours=None) -> Currents:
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
                        and (str(z["provider"]) if "provider" in z else "erddap") == provider
                        and ("server" not in z or str(z["server"]) == server.rstrip("/"))):
                    candidate = Currents(z["t"], z["lat"], z["lon"], z["u"], z["v"],
                                         quality={name[3:]: z[name] for name in z.files if name.startswith("qc_")})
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
        new = (fetch(server, dataset, box, max(ask, 2)) if provider == "erddap"
               else fetch(server, dataset, box, max(ask, 2), provider=provider))
        fresh = freshness(new, max_age_hours) if max_age_hours is not None else None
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
        quality = {key: np.concatenate([_quality(old, key)[keep], _quality(new, key)])[order]
                   for key in sorted(set(old.quality or {}) | set(new.quality or {}))}
    else:
        t, u, v = new.t, new.u, new.v
        quality = new.quality or {}
    t, u, v = t[-hours:], u[-hours:], v[-hours:]
    quality = {key: value[-hours:] for key, value in quality.items()}
    provenance = {"latest_fetch": new.provenance, "window": [float(t.min()), float(t.max())],
                  "source": {"provider": provider, "server": _safe_url(server), "dataset": dataset}, "freshness": fresh,
                  "quality_fields": sorted(quality), "quality_policy": "Provider masks and finite currents; retained DOP/site counts are not an additional QARTOD certification or threshold.",
                  **cache_evidence,
                  "cached_hours_retained": int(np.isin(t, old.t[keep]).sum()) if same_grid else 0,
                  "grid_changed": old is not None and not same_grid,
                  "depth": "radar surface currents; depth-averaged model comparisons are not an identical-layer test"}
    out = Currents(t, new.lat, new.lon, u, v, provenance, quality)
    tmp = cache.with_suffix(".tmp.npz")
    np.savez(tmp, t=t, lat=new.lat, lon=new.lon, u=u, v=v, box=np.array(box), dataset=np.array(dataset),
             server=np.array(server.rstrip("/")), provider=np.array(provider), **{"qc_"+key: value for key, value in quality.items()})
    tmp.replace(cache)
    status({"status": "success", "last_success": {"completed_at": int(time.time()), **provenance}})
    return out


def fetch_configured(config: dict, hours: int, cache=None) -> Currents:
    """Try only explicitly configured providers; keep each cache independent.

    Switching transport/provider never loans history from another cache, even
    when a historical overlap happens to agree. All attempted sources remain
    in the result or failure receipt. Stale successful HTTP replies fail over.
    """
    from pathlib import Path

    sources = [config, *config.get("fallbacks", [])]
    if not 1 <= len(sources) <= 2:
        raise ValueError("HF radar supports one primary and at most one explicit fallback")
    maximum_age = config.get("max_age_hours", 6)
    attempts = []
    for source in sources:
        provider = source.get("provider", "erddap")
        server, dataset = source["server"], source["dataset"]
        identity = {"provider": provider, "server": server.rstrip("/"), "dataset": dataset}
        public_identity = {**identity, "server": _safe_url(server.rstrip("/"))}
        attempt = {**public_identity, "attempted_at": int(time.time())}
        try:
            if cache is not None:
                path = Path(cache)
                suffix = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:12]
                provider_cache = path.with_name(f"{path.stem}.{provider}-{suffix}.npz")
                value = fetch_cached(server, dataset, tuple(config["box"]), hours, provider_cache,
                                     provider=provider, max_age_hours=maximum_age)
            else:
                value = fetch(server, dataset, tuple(config["box"]), hours, provider=provider)
            fresh = freshness(value, maximum_age)
            attempts.append({**attempt, "status": "success"})
            provenance = {**(value.provenance or {}), "source": public_identity, "freshness": fresh, "attempts": attempts,
                          "provider_history_merged": False}
            result = replace(value, provenance=provenance)
            if cache is not None:
                status_path = Path(cache).with_suffix(".status.json")
                tmp = status_path.with_suffix(".tmp.json")
                tmp.write_text(json.dumps({"status": "success", "last_success": provenance}, allow_nan=False)+"\n")
                tmp.replace(status_path)
            return result
        except Exception as error:
            attempts.append({**attempt, "status": "failed", "error": error.details if isinstance(error, RadarFetchError)
                             else {"message": str(error)[:2048]}})
    details = {"dataset": config["dataset"], "url": _safe_url(config["server"]),
               "error_excerpt": "All explicitly configured radar providers failed freshness or acquisition", "attempts": attempts}
    if cache is not None:
        status_path = Path(cache).with_suffix(".status.json")
        try:
            previous = json.loads(status_path.read_bytes())
        except (OSError, ValueError):
            previous = {}
        previous = previous if isinstance(previous, dict) else {}
        tmp = status_path.with_suffix(".tmp.json")
        tmp.write_text(json.dumps({"status": "failed_refresh", "attempted_at": int(time.time()), "error": details,
                                   "last_success": previous.get("last_success")}, allow_nan=False)+"\n")
        tmp.replace(status_path)
    raise RadarFetchError(details)
