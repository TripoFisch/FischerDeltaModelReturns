"""NOAA tide predictions and what its tide stations measure (CO-OPS data
API). A national adapter.

Astronomical tide predictions for a station, every 15 minutes, in metres
above the station's MLLW datum (or another of its datums, `datum`), in UTC. They are the tide alone: no river
flow, wind or storm surge. Whoever uses them fits their offset to a gauge
(specification 6.1: a tidal model's seaward boundary).

Measured, every 6 minutes (`fetch_observed`, products in OBSERVED): water
temperature (degC), water level (m above the station's MLLW datum, the same
datum as the predictions, so measured less predicted is the weather's and the
river's part of the water level: the tide residual, or storm surge), air
pressure (hPa) and wind (speed and gust m/s, direction degrees true, from).

A level's datum is the station's MLLW unless asked otherwise: a tide that
changes along a river makes MLLW differ from place to place, so a channel
network's boundaries and checks take the levels on a geodetic datum the
station is tied to (`datum = "NAVD"`, NAVD88, #194). Each level is stored
with its datum as its qualifier, and a series is never mixed: asking a
station for levels on a datum other than the one it holds is refused.

References: ref:noaa_coops (references.toml).
"""

from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlencode

from fdmr_store import Store, Value

from .http import HttpJsonClient, JsonClient
from .units import PLAUSIBLE, iso_utc

BASE = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
SOURCE = "noaa-tides"
PARAMETER = "tide_prediction"
WATER_TEMPERATURE = "water_temperature"
CHUNK_DAYS = 30  # the API serves 15-minute predictions, and 6-minute readings, a month at a time
# A product: each reading's field, our parameter, its unit and the plausible range.
OBSERVED = {
    "water_temperature": [("v", "water_temperature", "degC", PLAUSIBLE["water_temperature"])],
    "water_level": [("v", "water_level", "m", PLAUSIBLE["water_level"])],
    "air_pressure": [("v", "air_pressure", "hPa", PLAUSIBLE["air_pressure"])],
    "wind": [("s", "wind_speed", "m/s", PLAUSIBLE["wind_speed"]), ("d", "wind_direction", "deg", PLAUSIBLE["wind_direction"]), ("g", "wind_gust", "m/s", PLAUSIBLE["wind_gust"])],
}


class NoaaTidesAdapter:
    def __init__(self, store: Store, client: JsonClient | None = None) -> None:
        self.store = store
        self.client = client or HttpJsonClient()

    def _same_datum(self, station: str, parameter: str, datum: str) -> None:
        """Refuse levels on a datum other than the one the store holds for the series."""
        last = self.store.latest(SOURCE, station, parameter)
        if last is None:
            return
        held = {v.qualifier for v in self.store.values(SOURCE, station, parameter, last[0], last[0] + 1) if v.qualifier}
        if held and held != {datum}:
            raise ValueError(f"NOAA {station} {parameter}: the store holds levels on {sorted(held)}, not {datum}")

    def fetch_predictions(self, station: str, start: int, end: int, datum: str = "MLLW",
                          api_datum: str | None = None, offset_m: float = 0.0) -> int:
        """Store predictions for [start, end] (s since 1970 UTC), on the
        station's `datum` (querying CO-OPS on `api_datum` + `offset_m` when a
        geodetic tie is published separately); returns how many."""
        self._same_datum(station, PARAMETER, datum)
        q_datum = api_datum or datum
        day = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%Y%m%d")  # noqa: E731
        vals: dict[int, Value] = {}
        t = start
        while t <= end:
            t1 = min(end, t + (CHUNK_DAYS - 1) * 86_400)
            q = urlencode({
                "product": "predictions", "station": station, "begin_date": day(t), "end_date": day(t1),
                "datum": q_datum, "time_zone": "gmt", "units": "metric", "interval": "15", "format": "json",
                "application": "fdmr",
            })
            page = self.client.get_json(f"{BASE}?{q}")
            if "error" in page:
                raise ValueError(f"NOAA tides {station}: {page['error'].get('message', page['error'])}")
            for p in page.get("predictions", []):
                ts = iso_utc(p["t"])
                vals[ts] = Value(ts, float(p["v"]) + offset_m, datum)
            t = t1 + 86_400
        return self.store.put_values(SOURCE, station, PARAMETER, "m", [vals[k] for k in sorted(vals)])

    def fetch_observed(self, station: str, product: str, start: int, end: int, datum: str = "MLLW",
                       api_datum: str | None = None, offset_m: float = 0.0) -> int:
        """Store a station's measured `product` (OBSERVED) for [start, end],
        a level on the station's `datum`; returns how many readings."""
        if product == "water_level":
            self._same_datum(station, "water_level", datum)
        q_datum = api_datum or datum
        day = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%Y%m%d")  # noqa: E731
        fields = OBSERVED[product]
        vals: dict[str, dict[int, Value]] = {p: {} for _, p, _, _ in fields}
        t = start
        while t <= end:
            t1 = min(end, t + (CHUNK_DAYS - 1) * 86_400)
            q = {"product": product, "station": station, "begin_date": day(t), "end_date": day(t1),
                 "time_zone": "gmt", "units": "metric", "format": "json", "application": "fdmr"}
            if product == "water_level":
                q["datum"] = q_datum
            page = self.client.get_json(f"{BASE}?{urlencode(q)}")
            if "error" in page:
                raise ValueError(f"NOAA {station} {product}: {page['error'].get('message', page['error'])}")
            for row in page.get("data", []):
                ts = iso_utc(row["t"])
                for f, p, _, (lo, hi) in fields:
                    if row.get(f) in (None, ""):
                        continue
                    v = float(row[f]) + (offset_m if product == "water_level" else 0.0)
                    if lo <= v <= hi:
                        vals[p][ts] = Value(ts, v, datum if product == "water_level" else None)
            t = t1 + 86_400
        return sum(self.store.put_values(SOURCE, station, p, unit, [vals[p][k] for k in sorted(vals[p])])
                   for _, p, unit, _ in fields if vals[p])

    def fetch_water_temperature(self, station: str, start: int, end: int) -> int:
        """Store a station's measured water temperature (degC, every 6 minutes)
        for [start, end]; returns how many readings."""
        return self.fetch_observed(station, "water_temperature", start, end)
