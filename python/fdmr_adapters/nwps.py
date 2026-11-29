"""The National Weather Service's National Water Prediction Service (NWPS)
API: each river forecast point's flood categories, its stage's datum, its
rating, and its recent observed stage; and the National Water Model's flow
at any NHDPlus flowline, its analysis and short-range forecast (ref:nwm).

A gauge's flood categories are the stages (feet, on the gauge's own datum)
at which the Weather Service calls the river at action stage (time to act),
and in minor, moderate and major flood. "Flood stage" is minor flood. A
category the service does not define comes back as -9999 and is left out
here. The datum is the service's own statement of what the gauge's zero
stands on (for example NAVD88 0: the stage is the elevation on NAVD88;
NGVD29 285.77: the zero is 285.77 ft on NGVD29); some gauges state none.

References: ref:nwps (references.toml). Public domain (NOAA).
"""

from __future__ import annotations

import urllib.parse

from . import http

SOURCE = "nwps"
URL = "https://api.water.noaa.gov/nwps/v1/gauges"
CATEGORIES = ("action", "minor", "moderate", "major")  # lowest first
MISSING = -9999


def gauge_url(lid: str) -> str:
    return f"{URL}/{lid}"


def get_json(url: str) -> dict:
    return http.get_json(url, timeout=60)


def gauges_in(bbox: tuple[float, float, float, float], get=get_json) -> list[dict]:
    """Every gauge in a box (west, south, east, north): lid, name, lon, lat."""
    w, s, e, n = bbox
    q = urllib.parse.urlencode({"bbox.xmin": w, "bbox.ymin": s, "bbox.xmax": e, "bbox.ymax": n, "srid": "EPSG_4326"})
    return [{"lid": g["lid"], "name": (g.get("name") or "").strip(), "lon": float(g["longitude"]), "lat": float(g["latitude"])}
            for g in get(f"{URL}?{q}").get("gauges", [])]


def stages(meta: dict) -> dict[str, float]:
    """The flood categories a gauge defines: {category: stage, ft}."""
    cats = (meta.get("flood") or {}).get("categories") or {}
    out = {}
    for c in CATEGORIES:
        v = (cats.get(c) or {}).get("stage")
        if v is not None and v != MISSING:
            out[c] = round(float(v), 2)
    return out


def datum(meta: dict) -> tuple[str, float] | None:
    """The gauge's stated vertical datum and its zero on it, ft; None if it states none."""
    vals = ((meta.get("datums") or {}).get("vertical") or {}).get("value") or []
    for v in vals:
        if v.get("abbrev") and v.get("value") is not None:
            return str(v["abbrev"]), float(v["value"])
    return None


def highest_crest(meta: dict) -> float | None:
    """The highest historic crest the service lists on the gauge's present datum, ft."""
    crests = ((meta.get("flood") or {}).get("crests") or {}).get("historic") or []
    vals = [float(c["stage"]) for c in crests if c.get("stage") not in (None, MISSING) and not c.get("olddatum")]
    return max(vals) if vals else None


def gauge(lid: str, get=get_json) -> dict:
    """A gauge's metadata, as the service gives it."""
    return get(gauge_url(lid))


def rating(lid: str, get=get_json) -> list[tuple[float, float]]:
    """The gauge's rating: (stage ft, flow cfs), stage rising; empty where it has none."""
    try:
        got = get(f"{gauge_url(lid)}/ratings?limit=10000")
    except Exception as e:  # noqa: BLE001 - a gauge without a rating answers 404
        if http.not_posted(e):
            return []
        raise
    pairs = sorted({(float(r["stage"]), float(r["flow"])) for r in got.get("data") or []
                    if r.get("stage") is not None and r.get("flow") is not None and r["flow"] >= 0})
    return pairs


def observed(lid: str, get=get_json) -> list[tuple[str, float]]:
    """The gauge's observed stage over the last weeks the service keeps: (ISO time, ft)."""
    got = get(f"{gauge_url(lid)}/stageflow/observed")
    return [(d["validTime"], float(d["primary"])) for d in got.get("data") or []
            if d.get("primary") is not None and d["primary"] > MISSING + 1]


# The National Water Model's flow for any NHDPlus V2 flowline (reach id = COMID),
# as the service publishes it: its analysis (the last 48 hours) and its short-range
# forecast (18 hours ahead), hourly, in ft3/s (#151). Stored under source "nwm",
# site the COMID: `discharge` (the analysis) and `discharge_forecast` (the latest
# forecast, each value tagged with its issue time), m3/s.
NWM = "nwm"
REACH_URL = "https://api.water.noaa.gov/nwps/v1/reaches"
CFS = 0.028316846592
SERIES = {"analysis_assimilation": ("analysisAssimilation", "discharge"), "short_range": ("shortRange", "discharge_forecast")}


def reach_flow(comid: int, series: str, get=get_json) -> tuple[str, list[tuple[int, float]]]:
    """(issue time, [(t, m3/s)]) of one National Water Model series at a flowline."""
    from .units import iso_utc

    key, _ = SERIES[series]
    got = get(f"{REACH_URL}/{int(comid)}/streamflow?series={series}")
    s = (got.get(key) or {}).get("series") or {}
    unit = s.get("units", "")
    if s.get("data") and unit not in ("ft³/s", "ft3/s", "cfs"):
        raise ValueError(f"unexpected NWM unit {unit!r}")
    return s.get("referenceTime", ""), [(iso_utc(d["validTime"]), float(d["flow"]) * CFS) for d in s.get("data") or []
                                        if d.get("flow") is not None and d["flow"] >= 0]


def fetch_reach(store, comid: int, get=get_json) -> int:
    """Store a flowline's analysis and its latest short-range forecast. Returns the values stored."""
    from fdmr_store import Value

    n = 0
    for series, (_, parameter) in SERIES.items():
        issue, vals = reach_flow(comid, series, get)
        if vals:
            n += store.put_values(NWM, str(int(comid)), parameter, "m3/s", [Value(t, v, issue or None) for t, v in vals])
    return n
