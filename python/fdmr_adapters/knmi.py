"""KNMI's hourly weather observations (the Netherlands): the wind at a
station, for a salt wedge's top layer (#179). A national adapter, for any
Dutch region.

The service (ref:knmi_uurgegevens) takes a form POST, no key:
`stns=<station>&vars=DD:FH&start=YYYYMMDDHH&end=YYYYMMDDHH`, and answers
comma-separated text after `#` comment lines: `STN,YYYYMMDD,HH,DD,FH`.
Read 1 Dec 2026 from the service's own header lines and a live request:

- **HH** is the hour that ends at HH:00 UT (hour 5 runs from 04:00 to 05:00
  UT); a value is given its hour's end.
- **FH** is the hour's mean wind speed, in 0.1 m/s.
- **DD** is where the wind blows from, degrees (360 north, 90 east), over the
  last 10 minutes of the hour; 0 is calm and 990 variable.

A wind is returned as the vector it blows toward, (east, north) in m/s. A
calm or variable hour has no direction, so it gives (0, 0); a missing
value is dropped. The station's anemometer stands at its own height (the
service's station list gives it); the vector is not moved to 10 m.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

from . import http

BASE = "https://www.daggegevens.knmi.nl/klimatologie/uurgegevens"
SOURCE = "knmi"


def parse(text: str) -> list[tuple[int, float, float]]:
    """(time UTC s, east, north m/s) for each usable hour of a reply, in time order."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 5 or not parts[0].isdigit():
            continue
        try:
            day = datetime.strptime(parts[1], "%Y%m%d").replace(tzinfo=timezone.utc)
            hour = int(parts[2])
            dd = int(parts[3])
            fh = int(parts[4])
        except ValueError:
            continue  # an empty field: no reading
        t = int((day + timedelta(hours=hour)).timestamp())
        speed = 0.1 * fh
        if dd in (0, 990):
            out.append((t, 0.0, 0.0))
            continue
        to = math.radians(dd + 180.0)
        out.append((t, speed * math.sin(to), speed * math.cos(to)))
    return sorted(out)


def hourly_wind(station: int, t0: int, t1: int, request=http.request) -> list[tuple[int, float, float]]:
    """The station's hourly wind over [t0, t1] (UTC s): (time, east, north)."""
    fmt = "%Y%m%d%H"
    a = datetime.fromtimestamp(t0, timezone.utc)
    b = datetime.fromtimestamp(t1, timezone.utc)
    body = f"stns={station}&vars=DD:FH&start={a.strftime(fmt)}&end={b.strftime(fmt)}".encode()
    raw = request(BASE, method="POST", data=body, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=120.0)
    return [r for r in parse(raw.decode("utf-8", "replace")) if t0 <= r[0] <= t1]


def parse_rain(text: str) -> list[tuple[int, float]]:
    """(time UTC s, precipitation mm) for each usable hour of a KNMI `vars=RH` reply.

    In KNMI's hourly format (ref:knmi_uurgegevens), `RH` is the hour's precipitation
    sum in 0.1 mm, with `-1` denoting trace rainfall (< 0.05 mm), recorded as 0.0 mm.
    """
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 4 or not parts[0].isdigit():
            continue
        try:
            day = datetime.strptime(parts[1], "%Y%m%d").replace(tzinfo=timezone.utc)
            hour = int(parts[2])
            rh = int(parts[3])
        except ValueError:
            continue
        t = int((day + timedelta(hours=hour)).timestamp())
        mm = 0.0 if rh < 0 else 0.1 * rh
        out.append((t, mm))
    return sorted(out)


def hourly_rain(station: int, t0: int, t1: int, request=http.request) -> list[tuple[int, float]]:
    """The station's hourly precipitation (mm) over [t0, t1] (UTC s)."""
    fmt = "%Y%m%d%H"
    a = datetime.fromtimestamp(t0, timezone.utc)
    b = datetime.fromtimestamp(t1, timezone.utc)
    body = f"stns={station}&vars=RH&start={a.strftime(fmt)}&end={b.strftime(fmt)}".encode()
    raw = request(BASE, method="POST", data=body, headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=120.0)
    return [r for r in parse_rain(raw.decode("utf-8", "replace")) if t0 <= r[0] <= t1]
