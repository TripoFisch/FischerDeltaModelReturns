"""NOAA National Geodetic Survey's Coordinate Conversion and Transformation
Tool (NCAT) API: how far NAVD88 lies from NGVD29 at a place (VERTCON), for a
gauge whose stage is stated on NGVD29.

References: ref:ngs_ncat (references.toml). Public domain (NOAA).
"""

from __future__ import annotations

import urllib.parse

from . import http

URL = "https://geodesy.noaa.gov/api/ncat/llh"


def ngvd29_to_navd88_m(lon: float, lat: float, get=http.get_json) -> float:
    """Metres to add to a height on NGVD29 to give it on NAVD88, at (lon, lat)."""
    q = urllib.parse.urlencode({"lat": f"{lat:.6f}", "lon": f"{lon:.6f}", "orthoHt": "0.0", "inDatum": "NAD83(1986)",
                                "outDatum": "NAD83(1986)", "inVertDatum": "NGVD29", "outVertDatum": "NAVD88"})
    got = get(f"{URL}?{q}", timeout=60)
    if got.get("heightUnits") != "m":
        raise ValueError(f"NCAT answered in {got.get('heightUnits')}, not metres")
    return float(got["destOrthoht"]) - float(got["srcOrthoht"])
