"""Virtual gauges: estimated storm inflow where an ungauged catchment joins a
reach whose water no gauge below ever measures (issue #116;
REGION/virtual_gauges.toml, REGION/catchments.json from tools/catchments.py).

Each gauge's flow is an estimate, and labelled as one wherever it is shown
(the reach's and the Delta's assumptions, the map). It is the NRCS curve-number
storm runoff of its catchment (fdmr_plugins.river_routing.runoff) from:

- the rain measured on it: the Weather Service's daily precipitation analysis
  (radar adjusted to gauges, fdmr_adapters.nws_precip), each day's total
  spread evenly over its 24 hours;
- past the last day posted, the rain the Weather Service forecasts for the
  cell at its centre (fdmr_adapters.noaa_weather), hour by hour; beyond the
  forecast, no rain (a hindcast has no archived forecast, so none either);
- how wet its root zone is against its own climate at each storm's start:
  SMAP Level 4's percentile (fdmr_adapters.smap), its latest within
  WETNESS_AGE_S before; none, the average condition.

Where the catchment has a real gauge (`measured`), its record is used up to
its last reading and the estimate after, joined over a day as the rivers'
forecasts are. The estimate is storm runoff only: between storms it is zero,
where a creek's own base flow is not.
"""

from __future__ import annotations

import json
import time
import tomllib
from pathlib import Path

from fdmr_adapters import nws_precip, smap
from fdmr_adapters.noaa_weather import NWS_FORECAST
from fdmr_plugins.river_routing import runoff
from fdmr_plugins.river_routing.wave import regular
from fdmr_store import Store

from . import forecast

HOUR = 3600
DAY = 86_400
SPIN_UP_S = 10 * DAY  # rain this long before the window: a storm already under way, and the hydrograph's tail
WETNESS_AGE_S = 10 * DAY  # SMAP runs about two days behind: its latest reading this old still stands for the ground
RADIUS_M = 1500.0  # a catchment's grid cells: those within this of one of its 2 km sample points
BLEND_S = DAY  # measured to estimate, joined over a day (the rivers' forecasts' rule)


def load(region_dir: Path) -> list[dict]:
    """Each virtual gauge, its settings and its built catchment; [] where the region has none."""
    cfg_file, built = Path(region_dir) / "virtual_gauges.toml", Path(region_dir) / "catchments.json"
    if not cfg_file.exists():
        return []
    gauges = tomllib.loads(cfg_file.read_text(encoding="utf-8")).get("gauge", [])
    if not built.exists():
        raise ValueError(f"{built} is missing: build it with tools/catchments.py")
    catchments = json.loads(built.read_text(encoding="utf-8"))["catchments"]
    return [{**g, "catchment": catchments[g["id"]]} for g in gauges]


def site(g: dict) -> str:
    return f"catchment:{g['id']}"


def areas(region_dir: Path) -> list[dict]:
    """The catchments, as areas for the gridded rain and soil moisture."""
    return [{"site": site(g), "points": g["catchment"]["points"], "radius_m": RADIUS_M, "nearest": True} for g in load(region_dir)]


def forecast_cells(region_dir: Path) -> list[dict]:
    """The Weather Service forecast cells the catchments' rain comes from, each once."""
    seen = {}
    for g in load(region_dir):
        f = g["catchment"]["forecast"]
        seen[(f["office"], f["x"], f["y"])] = f
    return list(seen.values())


def hourly_rain(store: Store, g: dict, start: int, hours: int, now: int, use_forecast: bool = True) -> tuple[list[float], int | None, int | None]:
    """Rain (mm) in each hour from `start`: measured, then forecast, then none.
    Returns it with the end of the measured rain and of the forecast (s)."""
    rain = [0.0] * hours
    measured_end = None
    for v in store.values(nws_precip.SOURCE, site(g), "precipitation_24h", start, min(start + hours * HOUR, now) + DAY):
        if v.value is None or v.t > now:
            continue
        for k in range(24):  # the 24 hours ending at the value's time
            h = (v.t - DAY + k * HOUR - start) // HOUR
            if 0 <= h < hours:
                rain[h] = v.value / 24.0
        measured_end = v.t if measured_end is None else max(measured_end, v.t)
    forecast_end = None
    if use_forecast:
        f = g["catchment"]["forecast"]
        after = measured_end if measured_end is not None else start
        for v in store.values(NWS_FORECAST, f"{f['office']}/{f['x']},{f['y']}", "precipitation", after, start + hours * HOUR):
            h = (v.t - start) // HOUR
            if v.value is not None and v.t >= after and 0 <= h < hours:
                rain[h] = v.value
                forecast_end = v.t + HOUR
    return rain, measured_end, forecast_end


def wetness(store: Store, g: dict, t: int) -> tuple[float | None, int | None]:
    """The root zone's wetness percentile at or before t (and when), if recent."""
    vs = [v for v in store.values(smap.SOURCE, site(g), "soil_moisture_rootzone_percentile", t - WETNESS_AGE_S, t + 1) if v.value is not None]
    return (vs[-1].value, vs[-1].t) if vs else (None, None)


def estimate(store: Store, g: dict, start: int, hours: int, now: int, use_forecast: bool = True) -> tuple[list[float], dict]:
    """The catchment's estimated storm flow (m3/s) in each hour from `start`, and what it rests on."""
    c = g["catchment"]
    lead = SPIN_UP_S // HOUR
    rain, m_end, f_end = hourly_rain(store, g, start - SPIN_UP_S, hours + lead, now, use_forecast)
    used: list[tuple[float | None, int | None]] = []

    def retention_at(i: int) -> float:
        p, t = wetness(store, g, start - SPIN_UP_S + i * HOUR)
        used.append((p, t))
        return runoff.retention_mm(runoff.cn_for_wetness(c["cn"]["dry"], c["cn"]["average"], c["cn"]["wet"], p))

    q = runoff.flow_m3s(runoff.storm_runoff(rain, retention_at), c["area_km2"], c["lag_h"])
    return q[lead:], {"rain_measured_to": m_end, "rain_forecast_to": f_end, "storms": len(used),
                      "wetness": [p for p, _ in used]}


def series(store: Store, g: dict, t0: int, step: int, n: int, now: int, hindcast: bool = False) -> tuple[list[float], dict]:
    """The virtual gauge's flow on the model's grid, and its entry for the assumptions."""
    hours = (n * step + HOUR - 1) // HOUR + 1
    est_h, basis = estimate(store, g, t0, hours, now, use_forecast=not hindcast)
    est = [est_h[min(len(est_h) - 1, (i * step) // HOUR)] for i in range(n)]
    i_now = (now - t0) // step
    m = g.get("measured")
    how = ("an estimate: NRCS curve-number storm runoff (no base flow) of its "
           f"{g['catchment']['area_km2']:.0f} km² from the Weather Service's measured rain"
           + (f" to {time.strftime('%d %b %H:%M', time.gmtime(basis['rain_measured_to']))} UTC" if basis["rain_measured_to"] else " (none in the store)")
           + (f", its forecast rain to {time.strftime('%d %b %H:%M', time.gmtime(basis['rain_forecast_to']))} UTC" if basis["rain_forecast_to"] else ", no rain forecast")
           + ", then no rain; ground wetness from SMAP's root-zone percentile at each storm's start"
           + ("" if any(p is not None for p in basis["wetness"]) or not basis["storms"] else " (none recent: the average condition)"))
    entry = {"input": f"virtual gauge {g['name']}", "how": how, "estimate": True}
    if m:
        vals = store.values(m["source"], m["site"], m.get("parameter", "discharge"), t0, now + step)
        if vals:
            measured = regular([(v.t, v.value) for v in vals], t0, step, i_now + 1)
            last = max(i for i, v in enumerate(measured) if v is not None)
            flow, _ = forecast.extend(measured, est, last, n, BLEND_S // step)
            entry["how"] = f"{m['source']} {m['site']} measured to its last reading, then " + how
            entry["last_reading"] = vals[-1].t
            return [0.0 if v is None else v for v in flow], entry
    return est, entry


def for_reach(region_dir: Path, reach: str) -> list[dict]:
    return [g for g in load(region_dir) if g["reach"] == reach]


def for_delta_input(region_dir: Path, path: str) -> list[dict]:
    return [g for g in load(region_dir) if g.get("delta_input") == path]


def place(region_dir: Path, g: dict) -> tuple[float, float]:
    """Where the gauge joins its reach: the reach's line at `join_km`."""
    geo = json.loads((Path(region_dir) / f"{g['reach']}.json").read_text(encoding="utf-8"))
    x = g["join_km"] * 1000.0
    ch = geo["chainage_m"]
    i = min(range(len(ch)), key=lambda k: abs(ch[k] - x))
    return float(geo["coords"][i][0]), float(geo["coords"][i][1])


def markers(region_dir: Path, store: Store, now: int) -> list[dict]:
    """Each virtual gauge for the map (overlays.json `structures`, kind
    "virtual"): where it joins and its flow now, marked as an estimate."""
    out = []
    for g in load(region_dir):
        lon, lat = place(region_dir, g)
        q, _ = series(store, g, now - HOUR, HOUR, 2, now)
        out.append({"id": g["id"], "kind": "virtual", "name": g["name"], "site": f"{g['catchment']['area_km2']:.0f} km²",
                    "lon": round(lon, 6), "lat": round(lat, 6), "readings": {"discharge": {"v": round(q[-1], 2), "t": now}},
                    "daily": False, "estimate": True})
    return out
