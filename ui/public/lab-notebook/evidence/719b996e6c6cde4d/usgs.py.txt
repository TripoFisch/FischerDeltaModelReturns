"""USGS Water Data APIs (api.waterdata.usgs.gov, OGC API). A national adapter:
it serves every US region. Built on the new API only; the old WaterServices
shuts down in February 2027 (specification section 6).

Fetches continuous gauge values and channel measurements (the hand measurements
of flow, area, width and velocity that river calibration uses, specification
section 9.1), converts them to SI units and writes them to the local store.

References: ref:usgs_waterdata (references.toml).
"""

from __future__ import annotations

import os
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

from fdmr_store import ChannelComponent, Store, Value

from .http import HttpJsonClient, JsonClient
from .units import CFS, FT, PST, iso_utc

BASE = "https://api.waterdata.usgs.gov/ogcapi/v0"
SOURCE = "usgs"
DATUM = "datum"  # the store series holding a gauge's datum, m (fetch_datum)

# An api.data.gov key raises the USGS rate limit. Optional: read from the
# environment, or from a file only the model runner's user can read.
API_KEY_ENV = "FDMR_USGS_API_KEY"
API_KEY_FILE = Path.home() / ".config" / "fdmr" / "usgs-api-key"


def api_key() -> str | None:
    key = os.environ.get(API_KEY_ENV, "").strip()
    if not key and API_KEY_FILE.is_file():
        key = API_KEY_FILE.read_text(encoding="utf-8").strip()
    return key or None


# Standard parameter name -> (USGS parameter code, SI unit, factor from the USGS unit)
PARAMETERS: dict[str, tuple[str, str, dict[str, float]]] = {
    "discharge": ("00060", "m3/s", {"ft^3/s": CFS}),
    "gage_height": ("00065", "m", {"ft": FT}),
    "water_temperature": ("00010", "degC", {"degC": 1.0}),
    "specific_conductance": ("00095", "uS/cm", {"uS/cm": 1.0, "uS/cm @25C": 1.0}),
    # USGS's own tidally filtered flow at a tidal gauge (its net flow).
    "discharge_tidally_filtered": ("72137", "m3/s", {"ft^3/s": CFS}),
    # Turbidity by the formazin nephelometric unit (ISO 7027 sensors), and the
    # suspended-sediment concentration USGS estimates continuously at a few
    # stations from its own turbidity-sediment relation there (code 80300).
    "turbidity_fnu": ("63680", "FNU", {"_FNU": 1.0, "FNU": 1.0}),
    "suspended_sediment": ("80300", "mg/L", {"mg/l": 1.0, "mg/L": 1.0}),
}

LENGTH = {"ft": FT, "m": 1.0}
AREA = {"ft^2": FT**2, "m^2": 1.0}
SPEED = {"ft/s": FT, "m/s": 1.0}
FLOW = {"ft^3/s": CFS, "m^3/s": 1.0}


def _num(props: dict, key: str, units: dict[str, float]) -> float | None:
    raw = props.get(key)
    if raw in (None, ""):
        return None
    unit = props.get(f"{key}_unit")
    if unit not in units:
        raise ValueError(f"unexpected unit {unit!r} for {key}")
    return float(raw) * units[unit]


def _section_time(value: str) -> str:
    """Normalize provider clocks for subsecond comparison across UTC offsets."""
    dt = datetime.fromisoformat(value.strip())
    if dt.tzinfo is None:
        raise ValueError("channel timestamp requires a UTC offset")
    return dt.astimezone(UTC).isoformat(timespec="microseconds")


def _section(feature: dict, site: str) -> ChannelComponent:
    p = feature["properties"]
    uid = feature.get("id") or p.get("id")
    if not uid or (p.get("id") is not None and p["id"] != uid):
        raise ValueError("missing or conflicting channel feature ID")
    if p.get("monitoring_location_id", f"USGS-{site}") != f"USGS-{site}":
        raise ValueError("unexpected channel measurement site")
    modified = p.get("last_modified")
    number = p.get("measurement_number")
    visit = p.get("field_visit_id")
    return ChannelComponent(
        feature_id=str(uid),
        modified_utc=_section_time(modified) if modified else "",
        t=iso_utc(p["time"]),
        observed_utc=_section_time(p["time"]),
        field_visit_id=str(visit) if visit is not None else None,
        measurement_number=str(number) if number is not None else None,
        channel_name=p.get("channel_name"),
        offset_m=_num(p, "channel_location_distance", LENGTH),
        direction=p.get("channel_location_direction"),
        method=p.get("measurement_type"),
        instrument=p.get("channel_measurement_type"),
        flow=_num(p, "channel_flow", FLOW),
        area=_num(p, "channel_area", AREA),
        width=_num(p, "channel_width", LENGTH),
        velocity=_num(p, "channel_velocity", SPEED),
    )


class UsgsAdapter:
    def __init__(self, store: Store, client: JsonClient | None = None, page_size: int = 10000) -> None:
        self.store = store
        if client is None:
            key = api_key()
            client = HttpJsonClient(headers={"X-Api-Key": key} if key else None)
        self.client = client
        self.page_size = page_size

    def _features(self, collection: str, query: dict[str, str]):
        url: str | None = f"{BASE}/collections/{collection}/items?" + urlencode(
            {"f": "json", "limit": str(self.page_size), **query}
        )
        while url:
            page = self.client.get_json(url)
            yield from page.get("features", [])
            url = next((link["href"] for link in page.get("links", []) if link.get("rel") == "next"), None)

    def datum_m(self, site: str) -> float | None:
        """The gauge's datum: the elevation of its zero, m. Gauge height plus datum
        is the water-surface elevation. None if USGS does not publish one."""
        d = self.client.get_json(f"{BASE}/collections/monitoring-locations/items/USGS-{site}?f=json")
        alt = d.get("properties", {}).get("altitude")
        return None if alt in (None, "") else float(alt) * FT

    def fetch_datum(self, site: str, now: int | None = None) -> int:
        """Keep the gauge's datum (m) in the store as the series `datum`, one
        value stamped when it was fetched (None where USGS publishes none), so
        a cycle reads it from the store rather than asking USGS each time (#52)."""
        t = int(time.time()) if now is None else now
        return self.store.put_values(SOURCE, site, DATUM, "m", [Value(t, self.datum_m(site))])

    def held_datum(self, site: str) -> tuple[bool, float | None]:
        """(whether a datum has been fetched, its latest value in m, or None)."""
        vals = self.store.values(SOURCE, site, DATUM, 0, 2**62)
        return (True, vals[-1].value) if vals else (False, None)

    def available(self, site: str, active_within_days: int = 30) -> set[str]:
        """Standard parameter names this gauge records as continuous values and
        has reported within the last `active_within_days`. One request."""
        # A gauge's own readings; a tidal gauge's filtered flow is asked for by name where wanted.
        codes = {code: name for name, (code, _, _) in PARAMETERS.items() if name != "discharge_tidally_filtered"}
        cutoff = time.time() - active_within_days * 86_400
        found: set[str] = set()
        for f in self._features("time-series-metadata", {"monitoring_location_id": f"USGS-{site}"}):
            p = f["properties"]
            end = p.get("end_utc") or p.get("end")
            # "00011" is the instantaneous statistic: continuous values, not daily means.
            if (
                p.get("statistic_id") == "00011"
                and p.get("parameter_code") in codes
                and end
                and iso_utc(end) >= cutoff
            ):
                found.add(codes[p["parameter_code"]])
        return found

    def sensors(self, site: str, parameter: str) -> dict[str, str]:
        """A station's continuous series for one parameter: {sublocation: time
        series id}. Most gauges have one, with no sublocation (""); a bay
        station may have an upper and a lower sensor."""
        code = PARAMETERS[parameter][0]
        out = {}
        for f in self._features("time-series-metadata", {"monitoring_location_id": f"USGS-{site}", "parameter_code": code}):
            p = f["properties"]
            if p.get("statistic_id") == "00011":
                out[(p.get("sublocation_identifier") or "").strip()] = p["id"]
        return out

    def fetch_values(self, site: str, parameter: str, time_range: str, sensor: str | None = None) -> int:
        """Fetch continuous values for one gauge and parameter into the store.

        `site` is the USGS site number, such as "11370500". `time_range` is an
        ISO 8601 interval or duration, such as "P14D" or
        "2026-11-01T00:00:00Z/2026-11-15T00:00:00Z". Returns the number stored.

        Where the station has more than one sensor for the parameter (a bay
        station's upper and lower), `sensor` picks one by the start of its
        sublocation ("upper", "lower"), stored as `<parameter>_<sensor>`.
        Without it, the gauge's own sensor (the one with no sublocation) is
        taken where there is one; otherwise several sensors are refused, never
        mixed.
        """
        code, si_unit, factors = PARAMETERS[parameter]
        want = None
        if sensor:
            ids = {sub: i for sub, i in self.sensors(site, parameter).items() if sub.lower().startswith(sensor.lower())}
            if len(ids) != 1:
                raise ValueError(f"{site} {parameter}: no single {sensor!r} sensor ({sorted(self.sensors(site, parameter))})")
            want = next(iter(ids.values()))
        rows: list[tuple[str, dict]] = []
        for f in self._features(
            "continuous",
            {"monitoring_location_id": f"USGS-{site}", "parameter_code": code, "time": time_range},
        ):
            p = f["properties"]
            ts_id = p.get("time_series_id") or ""
            if want is None or ts_id == want:
                rows.append((ts_id, p))
        if want is None and len({i for i, _ in rows}) > 1:
            # Several sensors: the gauge's own (no sublocation) if it has one.
            main = self.sensors(site, parameter).get("")
            if main is None:
                raise ValueError(f"{site} {parameter}: values from more than one sensor; name one")
            rows = [(i, p) for i, p in rows if i == main]
        values = []
        for _, p in rows:
            unit = p.get("unit_of_measure")
            if unit not in factors:
                raise ValueError(f"unexpected unit {unit!r} for {parameter} at {site}")
            raw = p.get("value")
            values.append(
                Value(
                    t=iso_utc(p["time"]),
                    value=None if raw in (None, "") else float(raw) * factors[unit],
                    qualifier=p.get("approval_status"),
                )
            )
        return self.store.put_values(SOURCE, site, f"{parameter}_{sensor.lower()}" if sensor else parameter, si_unit, values)

    def fetch_daily(self, site: str, parameter: str, time_range: str) -> int:
        """Fetch daily mean values (statistic 00003) into the store, each at
        its day's start in Pacific Standard Time (as CDEC's daily values are).
        Returns the number stored."""
        code, si_unit, factors = PARAMETERS[parameter]
        values = []
        for f in self._features(
            "daily",
            {"monitoring_location_id": f"USGS-{site}", "parameter_code": code, "statistic_id": "00003", "time": time_range},
        ):
            p = f["properties"]
            unit = p.get("unit_of_measure")
            if unit not in factors:
                raise ValueError(f"unexpected unit {unit!r} for {parameter} at {site}")
            raw = p.get("value")
            day = iso_utc(p["time"][:10])
            values.append(Value(t=day + PST,
                                value=None if raw in (None, "") else float(raw) * factors[unit],
                                qualifier=p.get("approval_status")))
        return self.store.put_values(SOURCE, site, parameter, si_unit, values)

    def fetch_channel_measurements(self, site: str) -> int:
        """Retain individual sections and return the number of distinct features.

        Exhaust all pages before writing. A later page can contain an overflow
        section observed at exactly the same time as the main channel.
        """
        features = self._features("channel-measurements", {"monitoring_location_id": f"USGS-{site}"})
        # Network paging must complete outside the store lock.
        sections = [_section(feature, site) for feature in features]
        return self.store.put_channel_components(SOURCE, site, sections)
