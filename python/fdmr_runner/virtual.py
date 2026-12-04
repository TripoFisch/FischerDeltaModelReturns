"""Virtual gauges: estimated storm inflow where an ungauged catchment joins a
reach whose water no gauge below ever measures (issue #116;
REGION/virtual_gauges.toml, REGION/catchments.json from tools/catchments.py).

Each gauge's flow is an estimate, and labelled as one wherever it is shown
(the reach's and the Delta's assumptions, the map). In order:

1. A real gauge on the catchment (`measured`), up to its last reading.
2. NOAA's National Water Model at the catchment's outlet flowline (#151;
   fdmr_adapters.nwps, ref:nwm): its analysis, then its short-range forecast
   (18 hours), each hour's flow above its own least of the NWM_BASE_H hours
   before (runoff.storm_part). Its storm part only, because its base flow can
   be far off a small creek's (Dry Creek, 29 Nov 2026: 18 cfs against the
   gauge's 0.2). On 65 held-out storms it was nearer the measured storm water
   than leaving the water out in 98% of them, the curve number in 68%
   (tools/validation/virtual_gauges/results.md).
3. Where the model has nothing (before its first fetch, and past its
   forecast), the NRCS curve-number storm runoff of the catchment
   (fdmr_plugins.river_routing.runoff), joined over a day, from:

- the rain measured on it: the Weather Service's daily precipitation analysis
  (radar adjusted to gauges, fdmr_adapters.nws_precip), each day's total
  spread evenly over its 24 hours;
- in hours without measured rain, the rain the Weather Service forecasts for
  the cell at its centre (fdmr_adapters.noaa_weather); a hindcast uses only
  measured rain. Where configured, a complete captured GEFS ensemble fills
  absent future hours; each member is routed before taking the mean runoff.
  These are conditional weather scenarios, not calibrated joint river
  forecasts. Hours without any input contribute zero to the estimate and
  are reported as missing forcing;
- the average antecedent condition (ARC II) for every storm. Setting each
  storm's curve number from SMAP's root-zone wetness percentile
  (runoff.cn_for_wetness) was judged on 130 held-out storms and made the
  estimate worse (tools/validation/virtual_gauges/results.md), so it is not
  used.

Each estimate is storm water only: between storms it is zero, where a creek's
own base flow is not. A measured gauge's record goes on into the estimate
joined over a day, as the rivers' forecasts are.
"""

from __future__ import annotations

import json
import math
import time
import tomllib
from pathlib import Path

import numpy as np

from fdmr_adapters import nws_precip, nwps
from fdmr_adapters.noaa_weather import NWS_FORECAST
from fdmr_plugins.river_routing import runoff
from fdmr_plugins.river_routing.wave import regular
from fdmr_store import Store

from . import forecast, rain_ensemble

HOUR = 3600
DAY = 86_400
SPIN_UP_S = 10 * DAY  # rain this long before the window: a storm already under way, and the hydrograph's tail
RADIUS_M = 1500.0  # a catchment's grid cells: those within this of one of its 2 km sample points
BLEND_S = DAY  # measured to estimate, joined over a day (the rivers' forecasts' rule)
NWM_BASE_H = 72  # the National Water Model's storm part: above its least of these hours before (FDMR's rule, the held-out test's base of three days)


def load(region_dir: Path) -> list[dict]:
    """Each virtual gauge, its settings and its built catchment; [] where the region has none."""
    cfg_file, built = Path(region_dir) / "virtual_gauges.toml", Path(region_dir) / "catchments.json"
    if not cfg_file.exists():
        return []
    config = tomllib.loads(cfg_file.read_text(encoding="utf-8"))
    gauges = config.get("gauge", [])
    if not built.exists():
        raise ValueError(f"{built} is missing: build it with tools/catchments.py")
    catchments = json.loads(built.read_text(encoding="utf-8"))["catchments"]
    loaded = [{**g, "catchment": catchments[g["id"]]} for g in gauges]
    weather = rain_ensemble.configuration(config.get("weather_ensemble", {}))
    if weather:
        weather["areas"] = [_area(g) for g in loaded]
        for gauge in loaded:
            gauge["weather_ensemble"] = weather
    return loaded


def site(g: dict) -> str:
    return f"catchment:{g['id']}"


def areas(region_dir: Path) -> list[dict]:
    """The catchments, as areas for the gridded rain."""
    return [_area(g) for g in load(region_dir)]


def _area(g: dict) -> dict:
    return {"site": site(g), "points": g["catchment"]["points"], "radius_m": RADIUS_M, "nearest": True}


def forecast_cells(region_dir: Path) -> list[dict]:
    """The Weather Service forecast cells the catchments' rain comes from, each once."""
    seen = {}
    for g in load(region_dir):
        f = g["catchment"]["forecast"]
        seen[(f["office"], f["x"], f["y"])] = f
    return list(seen.values())


def hourly_rain(store: Store, g: dict, start: int, hours: int, now: int, use_forecast: bool = True) -> tuple[list[float], int | None, int | None]:
    """Rain (mm) in each hour, with zero fallback and the last used source times."""
    rain, measured_end, forecast_end = _rain_forcing(store, g, start, hours, now, use_forecast)
    members, _ = rain_ensemble.fill(store, g, rain, start, now, use_forecast)
    return np.nan_to_num(members, nan=0).mean(axis=0).tolist(), measured_end, forecast_end


def _rain_forcing(store: Store, g: dict, start: int, hours: int, now: int,
                  use_forecast: bool) -> tuple[list[float | None], int | None, int | None]:
    """Measured rain takes precedence per hour. None denotes absent forcing."""
    end = start + hours * HOUR
    rain: list[float | None] = [None] * hours
    measured_end = None
    for v in store.values(nws_precip.SOURCE, site(g), "precipitation_24h", start + 1, min(end + DAY, now + 1)):
        if not nws_precip.valid_amount(v.value):
            continue
        first = max(0, (v.t - DAY - start) // HOUR)
        last = min(hours, (v.t - start) // HOUR)
        if first < last:
            rain[first:last] = [v.value / 24.0] * (last - first)
            measured_end = v.t
    forecast_end = None
    if use_forecast:
        f = g["catchment"]["forecast"]
        for v in store.values(NWS_FORECAST, f"{f['office']}/{f['x']},{f['y']}", "precipitation", start, end):
            h = (v.t - start) // HOUR
            if rain[h] is None and nws_precip.valid_amount(v.value):
                rain[h] = v.value
                forecast_end = v.t + HOUR
    return rain, measured_end, forecast_end


def estimate(store: Store, g: dict, start: int, hours: int, now: int, use_forecast: bool = True) -> tuple[list[float], dict]:
    """The catchment's estimated storm flow (m3/s) in each hour from `start`, and what it rests on."""
    members, basis = estimate_members(store, g, start, hours, now, use_forecast)
    return members.mean(axis=0).tolist(), basis


def estimate_members(store: Store, g: dict, start: int, hours: int, now: int,
                     use_forecast: bool = True) -> tuple[np.ndarray, dict]:
    """Conditional weather-member runoff; one trajectory when GEFS is unused.

    Curve-number loss is nonlinear: route each member before taking a mean.
    The observed/NWM precedence and joins are applied separately in `series`.
    """
    c = g["catchment"]
    lead = SPIN_UP_S // HOUR
    rain, m_end, f_end = _rain_forcing(store, g, start - SPIN_UP_S, hours + lead, now, use_forecast)
    members, weather = rain_ensemble.fill(store, g, rain, start - SPIN_UP_S, now, use_forecast)
    s = runoff.retention_mm(c["cn"]["average"])  # the average condition: see the module's note
    q = [runoff.flow_m3s(runoff.storm_runoff(np.nan_to_num(row, nan=0).tolist(), lambda i: s),
                        c["area_km2"], c["lag_h"])[lead:] for row in members]
    missing = ~np.isfinite(members).all(axis=0)
    return np.asarray(q), {"rain_measured_to": m_end, "rain_forecast_to": f_end,
                           "rain_missing_hours": int(missing[lead:].sum()),
                           "rain_spin_up_missing_hours": int(missing[:lead].sum()),
                           "weather_ensemble": weather}


def nwm_storm(store: Store, g: dict, start: int, hours: int, now: int, use_forecast: bool = True) -> list[float | None]:
    """The National Water Model's storm part (m3/s) at the catchment's outlet in
    each hour from `start`: its analysis up to now, then its latest forecast;
    None where the store has neither."""
    site_id = str(int(g["catchment"]["outlet_comid"]))
    t_a = start - NWM_BASE_H * HOUR
    raw: list[float | None] = [None] * (hours + NWM_BASE_H)
    for v in store.values(nwps.NWM, site_id, "discharge", t_a, min(now, start + hours * HOUR) + 1):
        h = (v.t - t_a) // HOUR
        if v.value is not None and 0 <= h < len(raw) and v.t <= now:
            raw[h] = v.value
    if use_forecast:
        last = max((t_a + h * HOUR for h, v in enumerate(raw) if v is not None), default=now)
        for v in store.values(nwps.NWM, site_id, "discharge_forecast", last + 1, start + hours * HOUR):
            h = (v.t - t_a) // HOUR
            if v.value is not None and 0 <= h < len(raw):
                raw[h] = v.value
    return runoff.storm_part(raw, NWM_BASE_H)[NWM_BASE_H:]


def series(store: Store, g: dict, t0: int, step: int, n: int, now: int, hindcast: bool = False) -> tuple[list[float], dict]:
    """The virtual gauge's flow on the model's grid, and its entry for the assumptions."""
    hours = (n * step + HOUR - 1) // HOUR + 1
    cn_members, basis = estimate_members(store, g, t0, hours, now, use_forecast=not hindcast)
    nwm_h = nwm_storm(store, g, t0, hours, now, use_forecast=not hindcast)
    covered = [h for h, v in enumerate(nwm_h) if v is not None]
    if covered:
        # The model's storm part where it has one, the curve number before it; past
        # its last hour, the curve number joined over a day.
        last = covered[-1]
        joined = []
        for cn_h in cn_members:
            head = [nwm_h[h] if nwm_h[h] is not None else cn_h[h] for h in range(last + 1)]
            est_h, _ = forecast.extend(head + [None] * (hours - last - 1), cn_h, last, hours, BLEND_S // HOUR)
            joined.append([0.0 if v is None else v for v in est_h])
        est_hourly = np.asarray(joined)
    else:
        est_hourly = cn_members
    indices = [min(hours - 1, (i * step) // HOUR) for i in range(n)]
    est_members = est_hourly[:, indices]
    est = est_members.mean(axis=0).tolist()
    i_now = (now - t0) // step
    m = g.get("measured")
    cn_how = ("NRCS curve-number storm runoff of its "
              f"{g['catchment']['area_km2']:.0f} km² from the Weather Service's measured rain"
              + (f" (latest bucket ends {time.strftime('%d %b %H:%M', time.gmtime(basis['rain_measured_to']))} UTC)" if basis["rain_measured_to"] else " (none in the store)")
              + (f", its forecast rain to {time.strftime('%d %b %H:%M', time.gmtime(basis['rain_forecast_to']))} UTC" if basis["rain_forecast_to"] else ", no rain forecast")
              + (f", GEFS issue {time.strftime('%d %b %H:%M', time.gmtime(basis['weather_ensemble']['issue']))} UTC fills "
                 f"{basis['weather_ensemble']['hours']} hours using the mean of 31 separately routed runoff members "
                 "(conditional weather only, uncalibrated; liquid-equivalent precipitation treated as rain)"
                 if basis["weather_ensemble"]["status"] == "used" else "")
              + (f", GEFS unavailable: {basis['weather_ensemble']['reason']}"
                 if basis["weather_ensemble"]["status"] == "unavailable" else "")
              + (f", zero rain for {basis['rain_missing_hours']} model hours without either input" if basis["rain_missing_hours"] else "")
              + (f", zero rain for {basis['rain_spin_up_missing_hours']} missing hours in the preceding "
                 f"{SPIN_UP_S // DAY}-day runoff initialization" if basis["rain_spin_up_missing_hours"] else "")
              + f"; the average ground condition (curve number {g['catchment']['cn']['average']:.0f})")
    if covered:
        how = (f"an estimate: the National Water Model's storm part (its flow above its own least of the {NWM_BASE_H} hours before) at "
               f"NHDPlus flowline {g['catchment']['outlet_comid']}, its analysis and then its forecast, to "
               f"{time.strftime('%d %b %H:%M', time.gmtime(t0 + covered[-1] * HOUR))} UTC"
               + (", the curve number before it" if covered[0] > 0 else "") + "; after it, " + cn_how)
    else:
        how = "an estimate (the National Water Model had none in the store): " + cn_how
    entry = {"input": f"virtual gauge {g['name']}", "how": how, "estimate": True,
             "weather_ensemble": basis["weather_ensemble"]}
    if m:
        vals = [(v.t, v.value) for v in store.values(m["source"], m["site"], m.get("parameter", "discharge"), t0, now + 1, present=True)
                if math.isfinite(v.value)]
        measured = regular(vals, t0, step, min(n, i_now + 1))
        last = next((i for i in range(len(measured) - 1, -1, -1) if measured[i] is not None), None)
        if last is not None:
            joined = []
            for member in est_members:
                flow, _ = forecast.extend(measured, member, last, n, BLEND_S // step)
                joined.append([member[i] if v is None else v for i, v in enumerate(flow)])
            entry["how"] = f"{m['source']} {m['site']} measurements where available, with gaps and later steps from " + how
            entry["last_reading"] = next(t for t, _ in reversed(vals) if round((t - t0) / step) == last)
            return np.mean(joined, axis=0).tolist(), entry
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
