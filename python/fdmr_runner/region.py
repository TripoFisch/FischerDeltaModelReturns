"""Reading region packages (regions/<id>/region.toml). Region packages are data only.

`load_region` is the one reader of region.toml (#63): every section the code
uses is a field of `Region`, and a key it does not know is refused, so a
misspelt or a stale setting cannot be silently ignored. A region's other
files (overlays.toml, dsm2.toml, bay.toml, canals.toml, fishing.toml) have
their own modules' readers.

Every region lists its measuring stations the same way, `[[stations]]`:
`source` (the agency: an adapter's name), `site`, `name` and `quantities`
(what it measures); optionally `reach`, `lon` and `lat` (where it is, on a
river reach), `duration` (CDEC's: "H" hourly, "E" event, "D" daily),
`forecasts` (the agency's own forecasts of those quantities), `depth_cm`
with `depth_for` (the sensor's depth, for the quantities it applies to) and
`datum` (the station's datum its levels are asked on, where the agency offers
several: NOAA's tide stations, #194). A NOAA forecast model's own station
(`fdmr_adapters.noaa_ofs_stations`, site `<ofs>:<name>`, #194) names its model's
`cycles`, the UTC hours its runs start.
"""

from __future__ import annotations

import json
import math
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from fdmr_adapters.noaa_tides import SOURCE as TIDE_SOURCE


@dataclass(frozen=True)
class Gauge:
    """A flow gauge on a river reach. Most are USGS's; another agency's station
    (its `source`, with its `parameter` and `duration`) serves where
    USGS has none live, such as a dam's release reported by its operator.
    `usgs_site` names the USGS site at the same place, if any: its position
    on the river and its field measurements (for the channel's shape) are
    used. A station with none gives `lon`, `lat`."""

    reach: str
    site: str
    name: str
    role: str  # "release", "main" or "tributary"
    forecast: dict | None = None  # {source, group, point}
    source: str = ""  # the region's gauge_source unless it names its own (#66)
    parameter: str = "discharge"
    duration: str | None = None  # CDEC: "E" event, "H" hourly, "D" daily
    usgs_site: str | None = None
    lon: float | None = None
    lat: float | None = None
    release_rule: dict | None = None  # a release's forecast where no schedule is published (fdmr_runner.releases)
    # Where no channel measurements are published: {width_m, slope, chezy or
    # manning_n, source}, a wide channel (fdmr_plugins.river_routing.channel.wide_channel).
    channel: dict | None = None
    catchment: dict | None = None
    also_sites: list[str] | None = None
    # Use the mapped observation point for scoring when the channel survey
    # and the live instrument occupy different sections of the same river.
    flow_check_at_station: bool = False

    @property
    def place_site(self) -> str | None:
        """The USGS site that places this gauge and gives its channel shape."""
        from fdmr_adapters import usgs

        return self.site if self.source == usgs.SOURCE else self.usgs_site


@dataclass(frozen=True)
class Region:
    id: str
    name: str
    timezone: str
    reaches: list[dict]
    gauges: list[Gauge]
    stations: list[dict] = field(default_factory=list)  # measuring stations (module docstring)
    handoffs: list[dict] = field(default_factory=list)  # {from, to, at, node?}: where one reach's water enters the next
    river_temperature: dict = field(default_factory=dict)  # the rivers' heat model: weather zones, the land from orbit
    river_swot: list[dict] = field(default_factory=list)  # SWOT's river reaches, checked against the rivers' widths
    soil_moisture: dict | None = None  # where rain runs off into the water: areas, OpenET samples
    basemap: dict | None = None  # the map's own basemap extract: bbox, maxzoom
    initial_view: dict | None = None  # optional opening camera {lon, lat, zoom} when no #view= hash is set
    guard: dict = field(default_factory=dict)  # words engine code may not contain (tools/check_seams.py)
    versions: dict | None = None  # the model versions a cycle publishes side by side (#172): _versions

    def gauges_for(self, reach: str) -> list[Gauge]:
        return [g for g in self.gauges if g.reach == reach]

    def local_date(self, t: int) -> str:
        """The region's own date at UTC time t (its `timezone`), YYYY-MM-DD (#67)."""
        from datetime import datetime
        from zoneinfo import ZoneInfo

        return datetime.fromtimestamp(t, ZoneInfo(self.timezone)).strftime("%Y-%m-%d")

    def midnight(self, t: int, days_ago: int = 0) -> int:
        """Midnight, in the region's own time zone, starting the region's day
        `days_ago` days before the one holding UTC time t (#67)."""
        from datetime import datetime, timedelta
        from zoneinfo import ZoneInfo

        tz = ZoneInfo(self.timezone)
        d = datetime.fromtimestamp(t, tz).date() - timedelta(days=days_ago)
        return int(datetime(d.year, d.month, d.day, tzinfo=tz).timestamp())


SECTIONS = {"id", "name", "timezone", "gauge_source", "reaches", "gauges", "stations", "handoffs", "river_temperature",
            "river_swot", "soil_moisture", "basemap", "initial_view", "guard", "versions", "schedule"}
STATION_KEYS = {"source", "site", "name", "quantities", "reach", "lon", "lat", "duration", "forecasts",
                "depth_cm", "depth_for", "datum", "api_datum", "datum_offset_m", "cycles",
                "ioc_code", "lag_s", "catchment", "also_sites", "marine_level", "max_hold_s"}


def _gauge_source(d: dict, g: dict) -> str:
    """A gauge's source: its own, or the region's `gauge_source` (#66: no
    source is assumed in the engine)."""
    s = g.get("source") or d.get("gauge_source")
    if not s:
        raise ValueError(f"gauge {g.get('site')}: no source, and the region gives no gauge_source")
    return s


VERSION_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,31}$")  # a model version's id: a folder's name and a setting's value


def _versions(p: Path, v: dict | None) -> dict | None:
    """region.toml's [versions] (#172), checked: `default`, the id of the
    version published at the cycle's own paths, and a table per version,
    keyed by its id, each with `name` and `about`, in the order the viewer
    lists them. None where the region publishes one version only."""
    if v is None:
        return None
    each = {k: t for k, t in v.items() if isinstance(t, dict)}
    odd = set(v) - set(each) - {"default"}
    if odd:
        raise ValueError(f"{p}: [versions]: unknown settings {sorted(odd)}")
    if v.get("default") not in each:
        raise ValueError(f"{p}: [versions] default {v.get('default')!r} is not one of its versions {sorted(each)}")
    for k, t in each.items():
        if not VERSION_ID.match(k):
            raise ValueError(f"{p}: [versions.{k}]: an id is lower-case letters, digits and hyphens")
        if set(t) != {"name", "about"}:
            raise ValueError(f"{p}: [versions.{k}] needs name and about, and nothing else")
    return {"default": v["default"], "versions": {k: dict(t) for k, t in each.items()}}


def load_region(path: str | Path) -> Region:
    p = Path(path)
    if p.is_dir():
        p = p / "region.toml"
    d = tomllib.loads(p.read_text(encoding="utf-8"))
    unknown = set(d) - SECTIONS
    if unknown:
        raise ValueError(f"{p}: unknown settings {sorted(unknown)}")
    if "schedule" in d:  # the region's own cycle times (fdmr_runner.schedule), checked here too
        from fdmr_runner.schedule import region_schedule
        region_schedule(p)
    for s in d.get("stations", []):
        odd = set(s) - STATION_KEYS
        if "max_hold_s" in s and (s.get("source") != TIDE_SOURCE or type(s["max_hold_s"]) is not int or s["max_hold_s"] <= 0):
            raise ValueError(f"{p}: max_hold_s requires a positive number of seconds at a NOAA tide station")
        if odd or not {"source", "site", "name", "quantities"} <= set(s):
            raise ValueError(f"{p}: station {s.get('site', s)}: unknown keys {sorted(odd)}" if odd
                             else f"{p}: station {s.get('site', s)} needs source, site, name and quantities")
    return Region(
        id=d["id"],
        name=d["name"],
        timezone=d["timezone"],
        reaches=d.get("reaches", []),
        gauges=[Gauge(**{"source": _gauge_source(d, g), **{k: v for k, v in g.items() if k != "source"}}) for g in d.get("gauges", [])],
        stations=d.get("stations", []),
        handoffs=d.get("handoffs", []),
        river_temperature=d.get("river_temperature", {}),
        river_swot=d.get("river_swot", []),
        soil_moisture=d.get("soil_moisture"),
        basemap=d.get("basemap"),
        initial_view=d.get("initial_view"),
        guard=d.get("guard", {}),
        versions=_versions(p, d.get("versions")),
    )


def river_points(region_dir: str | Path, spacing_m: float) -> dict[str, list[tuple[float, float]]]:
    """Each river-routing reach's centreline (<reach>.json beside region.toml)
    as points along it at least `spacing_m` apart, by reach; a reach whose
    centreline is not there is left out."""
    out = {}
    for r in load_region(region_dir).reaches:
        path = Path(region_dir) / f"{r['id']}.json"
        if r.get("kind") != "river-routing" or not path.exists():
            continue
        c = json.loads(path.read_text(encoding="utf-8"))
        keep, last = [], -math.inf
        for (lo, la), x in zip(c["coords"], c["chainage_m"]):
            if x - last >= spacing_m:
                keep.append((lo, la))
                last = x
        out[r["id"]] = keep
    return out
