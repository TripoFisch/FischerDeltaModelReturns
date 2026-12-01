"""The US Army Corps of Engineers' water-management data, through its CWMS
Data API (the Corps Water Management System, every district's dams and
gauges): a national adapter. No login.

A series is named as the Corps names it, its office and its time-series id,
`<office>:<location>.<parameter>.<type>.<interval>.<duration>.<version>`,
such as a dam's hourly mean outflow; that whole name is the store's site, so
nothing about a place is written here. Each reading is stored at its time
(the API gives UTC milliseconds) in SI, converted from the unit the reply
names (UNITS); a reading the Corps marks missing or rejected (its quality
code's validity bits) is left out. The values are provisional, as the
Corps' pages say.

References: ref:usace_cwms (references.toml).
"""

from __future__ import annotations

import urllib.parse
from datetime import datetime, timezone

from fdmr_store import Store, Value

from . import http
from .units import CFS, FT, KCFS

SOURCE = "usace-cwms"
URL = "https://cwms-data.usace.army.mil/cwms-data/timeseries"
ACCEPT = "application/json;version=2"
PAGE = 5000  # readings a page (FDMR's choice: a month of hourly values in one reply)
# The units the replies give, and each to SI: m3/s for flows, m for levels.
UNITS = {"cfs": CFS, "kcfs": KCFS, "cms": 1.0, "ft": FT, "m": 1.0}
SI = {"cfs": "m3/s", "kcfs": "m3/s", "cms": "m3/s", "ft": "m", "m": "m"}
MISSING, REJECTED = 2, 8  # the validity bits of a CWMS quality code (bits 1-4, after the screened bit)


def _get(url: str) -> dict:
    return http.get_json(url, accept=ACCEPT, timeout=120)


def iso(t: int) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def kept(quality: int | None) -> bool:
    """Whether a reading's quality code lets it stand (not missing, not rejected)."""
    validity = ((quality or 0) >> 1) & 0b1111
    return not validity & (MISSING | REJECTED)


class CwmsAdapter:
    def __init__(self, store: Store, get=_get) -> None:
        self.store, self.get = store, get

    def fetch(self, site: str, quantity: str, start: int, end: int) -> int:
        """Store the series `site` ("<office>:<time-series id>") for [start,
        end] (s since 1970 UTC) as `quantity`; returns how many readings."""
        office, sep, name = site.partition(":")
        if not sep or not office or not name:
            raise ValueError(f"CWMS series {site!r}: give it as <office>:<time-series id>")
        q = {"office": office, "name": name, "begin": iso(start), "end": iso(end), "page-size": PAGE}
        vals, unit, page = {}, None, None
        while True:
            reply = self.get(f"{URL}?{urllib.parse.urlencode({**q, **({'page': page} if page else {})})}")
            unit = reply.get("units", unit)
            if unit not in UNITS:
                raise ValueError(f"CWMS {site}: unit {unit!r} is not one of {sorted(UNITS)}")
            for ms, v, quality in reply.get("values") or []:
                if v is None or not kept(quality):
                    continue
                t = int(ms) // 1000
                vals[t] = Value(t, float(v) * UNITS[unit], None)
            page = reply.get("next-page")
            if not page:
                break
        if not vals:
            return 0
        return self.store.put_values(SOURCE, site, quantity, SI[unit], [vals[t] for t in sorted(vals)])
