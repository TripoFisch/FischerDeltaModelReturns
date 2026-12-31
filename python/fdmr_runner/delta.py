"""Run DSM2 for the Delta on live inputs, through the forecast (specification 7.2, 8.2).

    python -m fdmr_runner.delta REGION_DIR STORE_FILE WORK_DIR [--days 28] [--ahead 14] [--as-of 2026-11-22T00:00]

Reads REGION_DIR/dsm2.toml and builds each live input from the store on a
15-minute grid through the published quarter hour, then carries it on:

- a tide (forecast source noaa-tides): NOAA's predictions, fitted to the
  gauge's last week for timing, size and level;
- a river (forecast source cnrfc): the River Forecast Center's forecast,
  joined to the measured flow over the first day, as the river model does;
- anything else, such as pumping: held at its last value.

Tidal averaging, where an input asks for it, comes after, over the joined series. Gates are held
in their last state. The run covers `--days` before today's midnight (Pacific
Standard Time) and `--ahead` after it.

`--what-if FILE` (fdmr_runner.scenario, #130) runs a what-if: a changed
release carried down a river is added to the live input it reaches, a
breached levee's tables are added to the run (fdmr_plugins.dsm2.breach), and
`flows` there chooses whose flows the run is ("ours" or "hydro").

`--as-of` pretends it is an earlier time: nothing measured after it is used
(though a value measured before it is used as revised since: the store keeps
the latest version), and a river forecast is the River Forecast Center's
issue that was in force then, where it was archived, else held: the rivers'
rule (forecast.cnrfc_forecast, #74). DSM2's forecast is then checked against
what the stations measured. When combined with `--publish`, measured inputs
stop at the most recent quarter hour, matching the issue printed on the run.
An offline replay uses the exact time requested.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from fdmr_adapters import cnrfc, ndbc, noaa_tides
from fdmr_adapters.cdec import SOURCE as CDEC
from fdmr_adapters.noaa_tides import PARAMETER as TIDE
from fdmr_adapters.units import CFS, FT
from fdmr_plugins import measures
from fdmr_plugins.dsm2 import dss, gates, ours, output, study
from fdmr_plugins.river_routing.calibration import running_mean
from fdmr_plugins.river_routing.model import filled
from fdmr_store import Store

from .forecast import extend, fit_tide, on_grid, repeat_last_day, shifted
from . import DATA, writer

STEP = 900  # s: the published time step, 15 minutes (docs/format.md)
DAY = 86_400
TO_DSS = {"CFS": 1 / CFS, "FEET": 1 / FT, "UMHOS/CM": 1.0}  # from the store's units
DSM2_ROOT = DATA / "dsm2"  # DWR's DSM2, built by runner/dsm2/build_dsm2.sh
BLEND = 96  # forecasts join the measured series over a day


def load(region_dir: Path) -> dict | None:
    """dsm2.toml, with `flows` ("hydro" or "ours") from its reach's own
    switch in region.toml (fdmr_runner.drivers.flows, #180)."""
    from . import drivers

    p = region_dir / "dsm2.toml"
    if not p.exists():
        return None
    cfg = tomllib.loads(p.read_text(encoding="utf-8"))
    if "flows" in cfg:
        raise ValueError(f"{p}: `flows` is now the reach's own setting in region.toml (flows = \"external\" or \"ours\", #180)")
    reach = drivers.reach_of(region_dir, "dsm2")
    cfg["flows"] = "ours" if reach and drivers.flows(reach) == "ours" else "hydro"
    return cfg


def conductance_checks(cfg: dict, observations: dict) -> list[dict]:
    """Observation-only locations, explicitly enabled independently of analysis.

    Reuse the catalog's channel and upstream distance. A new station, stale
    ID or ambiguous definition never enables another sensor implicitly.
    """
    locations = observations.get("conductance_verification", {})
    if not locations:
        return []
    catalog = cfg.get("assimilation", {})
    rows = [*catalog.get("stations", []), *catalog.get("held_out", [])]
    checks = []
    for site, point in locations.items():
        matches = [row for row in rows if row["site"] == site]
        if len(matches) != 1:
            continue
        row = matches[0]
        if (row.get("source") == CDEC and row.get("parameter") == "specific_conductance"
                and row.get("duration") == "E" and "channel" in row and "distance" in row
                and isinstance(point, list) and len(point) == 2
                and all(type(v) in (int, float) and abs(v) <= limit for v, limit in zip(point, (180, 90)))):
            checks.append({**row, "point": point})
    return checks


def feeds(region_dir: Path, observations: dict | None = None) -> list[dict]:
    """Series for the Delta run and any additional gauges in a supplied observation catalog."""
    cfg = load(region_dir) or {}
    rows = [
        *cfg.get("live", []), *cfg.get("live_gate", []), *cfg.get("checks", []), *cfg.get("ec_checks", []), *cfg.get("net_checks", []),
        *cfg.get("temperature", {}).get("water", []), *cfg.get("temp_checks", []),
        *cfg.get("sediment", {}).get("water", []), *cfg.get("sediment_checks", []),
        *[{**f, "parameter": f["mean_with"]} for f in cfg.get("sediment", {}).get("water", []) if f.get("mean_with")],
        # The gauges a forecast starts from, and those held out to judge it, once it does (#192).
        *(a.get("stations", []) + a.get("held_out", []) if (a := cfg.get("assimilation", {})).get("use") else []),
    ]
    if not observations or not observations.get("conductance_verification"):
        return rows
    covered = {(r["source"], r["site"], r["parameter"]) for r in rows}
    for check in conductance_checks(cfg, observations):
        if (check["source"], check["site"], check["parameter"]) not in covered:
            rows.append({**check, "verification_only": True})
    return rows


def forecasts(region_dir: Path) -> list[dict]:
    """The forecast of every live input that has one, for fetching."""
    return [f["forecast"] for f in (load(region_dir) or {}).get("live", []) if "forecast" in f]


def grid(store: Store, f: dict, t0: int, n: int, cutoff: int | None = None) -> list[float | None]:
    """A series on the 15-minute grid from t0, as measured up to `cutoff`."""
    end = t0 + (n + 1) * STEP if cutoff is None else min(cutoff + 1, t0 + (n + 1) * STEP)
    vals = store.values(f["source"], f["site"], f["parameter"], t0 - 3 * DAY, end, present=True)
    g0 = t0 - 3 * DAY
    m = n + 3 * 96
    if f.get("duration") == "D":
        # A daily figure holds through its day, as in DWR's own inputs, unless
        # the input gives its day's shape (`daily_shape`, see day_weights).
        weights = day_weights(f.get("daily_shape"))
        full: list[float | None] = [None] * m
        for v in vals:
            first = max(0, (v.t - g0 + STEP - 1) // STEP)
            last = (min(v.t + DAY, end) - g0 + STEP - 1) // STEP
            for i in range(first, min(m, last)):
                hour = ((g0 + i * STEP - dss.PST) % DAY) // 3600  # Pacific Standard Time
                full[i] = v.value * weights[hour]
    else:
        # Others are bridged across gaps of up to 6 hours.
        full = on_grid([(v.t, v.value) for v in vals], g0, STEP, m, max_gap_s=6 * 3600)
    return full[3 * 96 :]


def day_weights(shape: list[float] | None) -> list[float]:
    """How a daily figure is spread over its day: 24 hourly weights (Pacific
    Standard Time, from midnight), scaled to average 1 so the day's total is
    kept. None is flat. A shape must come with its source in the region's
    config: an operator's schedule, or a record showing it (such as a dam
    that releases only by day). None of this region's inputs has one."""
    if shape is None:
        return [1.0] * 24
    if len(shape) != 24 or min(shape) < 0 or sum(shape) <= 0:
        raise ValueError("daily_shape needs 24 hourly weights, none negative")
    mean = sum(shape) / 24
    return [w / mean for w in shape]


def carried_on(store: Store, f: dict, t0: int, n: int, now: int, use_river_forecasts: bool,
               hindcast: bool = False) -> tuple[list[float], str]:
    """A live input from t0 for n steps: measured up to now, then its forecast or
    held. Returns the series (SI units) and how it was carried on."""
    g = grid(store, f, t0, n, cutoff=now)
    known = [i for i, v in enumerate(g) if v is not None and i <= (now - t0) // STEP]
    if not known:
        raise ValueError(f"no data for {f['source']} {f['site']} {f['parameter']}")
    i_now = known[-1]
    fc = f.get("forecast")
    how = "held"
    if fc and fc["source"] == noaa_tides.SOURCE:
        pv = store.values(noaa_tides.SOURCE, fc["station"], TIDE, t0 - DAY, t0 + (n + 1) * STEP)
        pred = on_grid([(v.t, v.value) for v in pv], t0, STEP, n)
        week = max(0, i_now - 7 * 96)
        fit = fit_tide(g[week : i_now + 1], pred[week : i_now + 1], STEP)
        if fit is None:
            raise ValueError(f"cannot fit tide predictions {fc['station']} to {f['site']}")
        shift, scale, offset = fit
        tide = [None if v is None else scale * v + offset for v in shifted(pred, shift)]
        g, _ = extend(g, tide, i_now, n, BLEND)
        how = f"tide {fc['station']}: {shift * STEP / 60:+.0f} min, x{scale:.3f}, {offset:+.3f} m"
    elif fc and fc["source"] == cnrfc.SOURCE and use_river_forecasts:
        # Live, the latest; a hindcast, the issue in force then if kept: the rivers' rule (#74).
        from .forecast import cnrfc_forecast

        fcg = cnrfc_forecast(store, fc, t0, STEP, n, now, t0 + n * STEP, hindcast)
        if fcg is not None:
            extended, last = extend(g, fcg, i_now, n, BLEND)
            if last is not None:
                g = extended
                how = f"{'archived ' if hindcast else ''}forecast {fc['point']} to {dss.label(t0 + last * STEP)[0]}"
    if how == "held" and f.get("average_h"):
        # Missing forecast hours are not gaps in a tide record. Including
        # them in centred windows progressively drops one side of the tide
        # and can freeze a partial-cycle mean for the whole forecast.
        width = int(f["average_h"] * 3600 / STEP)
        observed = running_mean(g[: i_now + 1], width)
        return filled(observed + [None] * (n - len(observed))), f"held at its last {f['average_h']} h mean"
    if how == "held" and f.get("hold") == "mean_25h":
        # A tidal signal held at one moment would freeze half a tide: hold its
        # mean over the last 25 hours instead.
        last = [v for v in g[max(0, i_now - 99) : i_now + 1] if v is not None]
        g = g[: i_now + 1] + [sum(last) / len(last)] * (n - i_now - 1)
        how = "held at its 25 h mean"
    elif how == "held":
        g = g[: i_now + 1] + [None] * (n - i_now - 1)
    if f.get("average_h"):
        g = running_mean(g, int(f["average_h"] * 3600 / STEP))
    return filled(g), how


def ssc_series(store: Store, f: dict, t0: int, n: int, now: int) -> tuple[list[float], str]:
    """A sediment inflow's SSC (mg/L) from t0 for n steps (dsm2.toml
    [[sediment.water]]): the gauge's SSC, or the mean of two of its sensors
    (`mean_with`), or its turbidity through the region's relation, carried on
    as any live input is."""
    from fdmr_plugins.dsm2.sediment import ssc_from_turbidity

    s, how = carried_on(store, f, t0, n, now, use_river_forecasts=False)
    if f.get("mean_with"):
        s2, _ = carried_on(store, {**f, "parameter": f["mean_with"]}, t0, n, now, use_river_forecasts=False)
        s = [(a + b) / 2 for a, b in zip(s, s2)]
        how += f"; the mean of {f['parameter']} and {f['mean_with']}"
    r = f.get("relation")
    if r:
        s = [ssc_from_turbidity(v, r["a"], r["b"]) for v in s]
        how += f"; SSC = 10^{r['b']} x turbidity^{r['a']} ({r['area']} relation, Achete et al. 2015, ref:achete2015)"
    return s, how


WEATHER = ("air_temperature", "dew_point", "wind_speed", "cloud_cover", "air_pressure")


def weather(store: Store, tcfg: dict, t0: int, n: int, now: int, use_forecast: bool,
            *, support: dict | None = None) -> tuple[dict[str, list[float]], dict[str, str]]:
    """The Delta's weather on the 15-minute grid from t0: the mean of the
    region's weather stations up to now (NOAA's archive and the Weather
    Service's recent observations of each), then the Weather Service's forecast,
    joined over a day, then its last day over again. Air pressure has no
    forecast: held at its 25 h mean. Returns each parameter's series and how
    it was carried on."""
    from fdmr_adapters import noaa_weather as nw

    fc = tcfg.get("forecast") if use_forecast else None
    i_cut = (now - t0) // STEP
    out, how = {}, {}
    for p in WEATHER:
        per = []
        for s in tcfg["stations"]:
            pts = {}
            for src, key in ((nw.GHCNH, "ghcnh"), (nw.NWS, "nws"), (ndbc.SOURCE, ndbc.SOURCE)):  # an NDBC weather station too
                if key in s:
                    pts.update({v.t: v.value for v in store.values(src, s[key], p, t0 - DAY, now + 1, present=True)})
            per.append(on_grid(sorted(pts.items()), t0, STEP, i_cut + 1, max_gap_s=6 * 3600))
        g: list[float | None] = []
        for i in range(i_cut + 1):
            vs = [s[i] for s in per if s[i] is not None]
            g.append(sum(vs) / len(vs) if vs else None)
        known = [i for i, v in enumerate(g) if v is not None]
        if not known:
            raise ValueError(f"no weather data for {p}")
        i_now = known[-1]
        week_samples = sum(v is not None for v in g[-7 * DAY // STEP:])
        g += [None] * (n - len(g))
        last = None
        if fc:
            fv = store.values(nw.NWS_FORECAST, f"{fc['office']}/{fc['x']},{fc['y']}", p, t0, t0 + (n + 1) * STEP)
            if fv:
                g, last = extend(g, on_grid([(v.t, v.value) for v in fv], t0, STEP, n), i_now, n, BLEND, floor=None)
        # extend() measures support from the last observation, which can be
        # hours behind issue. Do not repeat stale gap-fill as a future day.
        if last is not None and last > i_cut:
            g = repeat_last_day(g, last, 96)
            how[p] = f"forecast to {dss.label(t0 + last * STEP)[0]}, then its last day again"
        else:
            last = None
            day = [v for v in g[max(0, i_now - 99) : i_now + 1] if v is not None]
            g = g[: i_now + 1] + [sum(day) / len(day)] * (n - i_now - 1)
            how[p] = "held at its 25 h mean"
        if support is not None:
            support[p] = dict(forecast=last is not None, week_samples=week_samples, age_steps=i_cut - i_now)
        out[p] = filled(g)
    return out, how


def resample(series: list[float], step: int) -> list[float]:
    """A 15-minute series from t0 at a DSS path's interval: every 4th value for
    hourly, and for daily the mean of each day, stamped at its end (DSS's way),
    the first stamp taking the first day's mean."""
    if step == STEP:
        return series
    if step == 3600:
        return series[::4]
    per = step // STEP
    days = [sum(series[k * per : (k + 1) * per]) / len(series[k * per : (k + 1) * per]) for k in range(len(series) // per)]
    return [days[0], *days] if days else []


def gate_setting(store: Store, g: dict, t0: int, now: int) -> study.LiveSetting:
    """A gate's position from its measured flow up to now, held after."""
    vals = [(v.t, v.value) for v in store.values(g["source"], g["site"], g["parameter"], t0 - 2 * DAY, now + 1, present=True)]
    states = gates.states_by_rule(vals, g)
    if not states:
        raise ValueError(f"no data for gate feed {g['source']} {g['site']}")
    before = [s for t, s in states if t <= t0]
    first = before[-1] if before else states[0][1]
    pts = [(t0, g["open"] if first else g["closed"])]
    for t, s in states:
        if t > t0 and (g["open"] if s else g["closed"]) != pts[-1][1]:
            pts.append((t, g["open"] if s else g["closed"]))
    return study.LiveSetting(g["path"], g.get("units", "UNSPECIF"), pts)


def live_depletion(store: Store, dcfg: dict, start: int, end: int, now: int) -> dict[int, float]:
    """Each day's island water use (m3/s, by day's start) from the live
    source: as reported for the days it covers; on later days, the last day
    reported without rain (a value at or above zero, the depletion alone), as
    rain is not forecast here. Days before the record keep the reference."""
    vals = [(v.t, v.value) for v in store.values(dcfg["source"], dcfg["site"], dcfg["parameter"], start, now + 1, present=True)]
    days = {t: v for t, v in vals}
    if not vals:
        return days
    dry = next((v for t, v in reversed(vals) if v >= 0), None)
    if dry is not None:
        t = vals[-1][0] + DAY
        while t <= end:
            days[t] = dry
            t += DAY
    return days


def pst_midnight(t: int) -> int:
    return (t - dss.PST) // DAY * DAY + dss.PST


def check(store: Store, run_dir: Path, cfg: dict, c: dict, start: int, end: int, kind: str = "flow") -> dict:
    """DSM2 at a check station against the measured value over [start, end):
    means, the moment-to-moment and the tidally averaged (25 h) differences.
    Flow (m3/s) from HYDRO; "ec" (uS/cm) or "temp" (degC) from QUAL. A flow
    check that names a `channel` reads that channel's flow (the mean of its two
    ends) from HYDRO's tidefile, so any channel can be checked, not only those
    DWR's study writes out."""
    n = (end - start) // STEP
    first = start + STEP
    if kind == "flow" and "channel" in c:
        q = output.channel_flow(run_dir, c["channel"])
        if q is None:
            raise ValueError(f"channel {c['channel']} is not in the tidefile")
        return _compare(c, q.sampled(first, n, STEP), grid(store, c, first, n))
    if kind == "ssc":
        # GTM's SSC, the mean of the channel's two ends (gtm_sed.h5), against the
        # station's turbidity through its part of the Delta's relation (dsm2.toml).
        from fdmr_plugins.dsm2.sediment import ssc_from_turbidity

        m = output.channel_concentration(output.files(run_dir)["sediment"], "ssc", c["channel"])
        if m is None:
            raise ValueError(f"no SSC for channel {c['channel']}")
        r = c["relation"]
        meas = [None if v is None else ssc_from_turbidity(v, r["a"], r["b"]) for v in grid(store, c, first, n)]
        return _compare(c, m.sampled(first, n, STEP), meas)
    if kind == "flow" and ours.made_by(run_dir) == "ours":
        # Our solver's flows (#126): the station's flow from the tidefile, as the shadow reads it.
        q = output.tidefile_output_flow(output.tidefile(run_dir), c["output"])
        if q is None:
            raise ValueError(f"{c['output']} is not one of the study's flow stations")
        return _compare(c, q.sampled(first, n, STEP), grid(store, c, first, n))
    model = output.station_series(run_dir, str(DSM2_ROOT / "bin" / "dsstool"), cfg["output_a"], kind, c["output"], first, n)
    return _compare(c, model, grid(store, c, first, n))


def net_check(store: Store, run_dir: Path, c: dict, start: int, end: int) -> dict:
    """DSM2's net flow in a channel against a gauge's tidally filtered flow,
    day by day over [start, end) (whole days, PST): DSM2's flow through the
    channel (the mean of its two ends, from HYDRO's tidefile), filtered by
    Godin's filter (ref:godin1972), and the gauge's own tidally filtered flow, each as daily
    means. A measured day needs 18 hours of values (one daily value, for a
    gauge that publishes only those)."""
    import numpy as np

    from fdmr_plugins.fvcom.correct import tidal_mean

    s = output.channel_flow(run_dir, c["channel"])
    if s is None:
        raise ValueError(f"channel {c['channel']} is not in the tidefile")
    tq, per_hour = s.times(), 3600 // s.step
    qf = tidal_mean(s.values, float(per_hour), edges="missing")  # no held ends in a compared mean (#71)
    days = range(start, end - DAY + 1, DAY)
    rows = []
    for d in days:
        sel = (tq >= d) & (tq < d + DAY)
        ok = sel & np.isfinite(qf)
        model = float(qf[ok].mean()) if ok.sum() >= per_hour * 18 else None
        vs = store.values(c["source"], c["site"], c["parameter"], d, d + DAY - 1, present=True)
        if c.get("duration") == "D":
            meas = vs[0].value if vs else None
        else:
            meas = float(np.mean([v.value for v in vs])) if len({v.t // 3600 for v in vs}) >= 18 else None
        if model is not None and meas is not None:
            rows.append((model, meas))
    if not rows:
        return {"name": c["name"], "site": c["site"], "days": 0}
    m, g = np.array(rows).T
    return {
        "name": c["name"], "site": c["site"], "channel": c["channel"], "days": len(rows),
        "measured_mean": round(float(g.mean()), 1), "model_mean": round(float(m.mean()), 1),
        "mean_difference": round(float((m - g).mean()), 1), "daily_mae": round(float(np.abs(m - g).mean()), 1),
        # The standard measures of the daily net flows, modelled less observed (#132): filtered only, as both are.
        "measures": measures.rounded({"filtered": measures.standard(g, m)}),
    }


def _compare(c: dict, model: list[float | None], meas: list[float | None]) -> dict:
    w = 100  # 25 hours
    tm, tmeas = running_mean(model, w), running_mean(meas, w)
    both = [(a, b) for a, b in zip(model, meas) if a is not None and b is not None]
    tide = [(a, b) for a, b in zip(tm, tmeas) if a is not None and b is not None]
    if not both:
        return {"name": c["name"], "n": 0}
    return {
        "name": c["name"], "hours": round(len(both) / 4),
        "measured_mean": round(mean(b for _, b in both), 1),
        "model_mean": round(mean(a for a, _ in both), 1),
        "instant_mae": round(mean(abs(a - b) for a, b in both), 1),
        "tidal_mae": round(mean(abs(a - b) for a, b in tide), 1) if tide else None,
        "measured_range": round(max(b for _, b in both) - min(b for _, b in both), 1),
        # The standard measures, raw and tidally filtered (Godin's filter) apart, modelled less observed (#132).
        "measures": measures.rounded(measures.compare(meas, model, per_hour=3600 / STEP, max_lag_s=3 * 3600)),
    }


def publish_run(run_dir: Path, cfg: dict, region_dir: Path, now: int, end: int, out_root: Path, keep: int = 3,
                net_checks: list[dict] | None = None, assumptions: list[dict] | None = None,
                sediment_checks: list[dict] | None = None, problems: list[dict] | None = None,
                files: dict[str, Path | None] | None = None, flow_source: str | None = None,
                maths_chosen: dict | None = None, requested_duration_s: int | None = None) -> Path:
    """Publish a finished run as a network reach (docs/format.md): geometry,
    daily field files from 14 days before now to the end of the forecast, and
    the reach's entry for index.json. Points out_root/latest at it. `files`
    (output.files' keys; None or a missing file: none) publishes other output
    of the run than its own, with `flow_source` saying whose, and
    `maths_chosen` the maths it ran in place of the region's (a model
    version's reach, fdmr_runner.shadow, #172)."""
    from fdmr_plugins.dsm2 import fields, grid

    from .region import load_region

    out_files = {**output.files(run_dir), **(files or {})}
    out_files = {k: v if v is not None else run_dir / f".no-{k}" for k, v in out_files.items()}
    tidefile = out_files["tidefile"]
    channels, nodes = grid.load(str(DSM2_ROOT / "inputs" / cfg["grid"]), grid.read_channels(tidefile))
    reach = cfg["reach"]  # the network reach's id, from dsm2.toml (#68)
    stamp = datetime.fromtimestamp(now, timezone.utc).strftime("%Y%m%dT%H%MZ")
    pub = out_root / stamp
    if pub.exists():
        # Never rewrite a published file in place: hourly cycles hard-link these
        # files, and a browser may be reading one. Fresh files, fresh folder.
        import shutil

        shutil.rmtree(pub)
    (pub / "geometry").mkdir(parents=True)
    extras = grid.read_extras(tidefile)
    exports = cfg.get("exports", {})
    # Points over each pool's mapped water (fdmr_runner.pool_water), where the region has them.
    from .pool_water import mapped_pools

    mapped = mapped_pools(region_dir)
    water = {k: v["points"] for k, v in mapped.items()} or None
    polygons = {k: v["polygons"] for k, v in mapped.items() if v.get("polygons")}
    outlines = {k: v["outline"] for k, v in mapped.items() if k not in polygons and v.get("outline")}
    params = with_banks(grid.read_params(tidefile), channels, region_dir)
    geo = grid.add_extras(grid.geometry(reach, channels, nodes, widths=grid.read_widths(tidefile), params=params), extras, nodes, exports,
                          centres=cfg.get("pool_centres"), water=water, outlines=outlines, polygons=polygons)
    (pub / "geometry" / f"{reach}.json").write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")
    start = (now - 14 * DAY) // DAY * DAY
    qual_file, temp_file, sed_file = (out_files[k] for k in ("ec", "temperature", "sediment"))
    days = fields.write_days(tidefile, reach, pub / reach, start, end,
                             node_ids=[n["id"] for n in geo["nodes"]], extras=extras, exports=set(exports),
                             qual_file=qual_file if qual_file.exists() else None,
                             temp_file=temp_file if temp_file.exists() else None,
                             sediment_file=sed_file if sed_file.exists() else None)
    vertical = None
    if qual_file.exists():
        try:  # a check of the published water: its failure never stops the reach being published
            vertical = vertical_checks(pub, reach, geo, days, region_dir)
        except Exception as e:  # noqa: BLE001
            print(f"vertical checks (#181) FAILED: {type(e).__name__}: {e}", flush=True)
            if problems is not None:
                problems.append({"step": "vertical checks (#181)", "error": f"{type(e).__name__}: {e}"[:300]})
    solid, floor = writer.certainty_for(load_region(region_dir).reaches, reach)  # region.toml only (#77)
    import fdmr_py

    utc = writer.utc
    steps = (end - start) // STEP
    entry = {
        "id": reach, "kind": "1d-tidal-network", "dims": 1, "network": True,
        "elements": len(channels), "layers": 1, "fields": fields.FIELDS,
        # How many channels have a bank type (#139): what floats can strand on them.
        **({"banks": sum(1 for p in params if p.get("bank"))} if any(p.get("bank") for p in params) else {}),
        # In <day>.quality.fdf, loaded only to show them (docs/format.md).
        "quality_fields": (["ec", "salinity"] + (["ri_e"] if vertical else []) if qual_file.exists() else [])
        + (["temperature"] if temp_file.exists() else [])
        + (["ssc"] + (["bed_mud", "erosion"] if sed_file.with_name("gtm_sed_bed.bin").exists() else []) if sed_file.exists() else [])
        + ["depth"],
        # Of those, the ones describing the bed rather than the water: not carried on with it (#49).
        # The water's depth describes the place, not the water, so it is one too (#48).
        "bed_fields": (["bed_mud", "erosion"] if sed_file.exists() and sed_file.with_name("gtm_sed_bed.bin").exists() else []) + ["depth"],
        # The sediment's settling velocity, for pollutants that ride on it (#16).
        **({"sediment": {"settling_velocity_m_s": cfg["sediment"]["scalars"]["sed_settling"]}}
           if sed_file.exists() and cfg.get("sediment") else {}),
        "time": {"start": utc(start), "step_s": STEP, "days": days},
        "now": utc(now),
        "certainty": [round(fdmr_py.certainty_at(start + i * STEP - now, solid, end - now, floor), 4) for i in range(steps)],
        "flow_source": flow_source or f"dsm2 run {run_dir.name}",
        **({"maths_chosen": maths_chosen} if maths_chosen else {}),
        # Net flow against the gauges' own tidally filtered flow, the last 14 days (net_check).
        **({"net_checks": net_checks} if net_checks else {}),
        # GTM's SSC against station turbidity through the relations, the last 14 days (#16).
        **({"sediment_checks": sediment_checks} if sediment_checks else {}),
        # Where the well-mixed assumption breaks (#181): stratified channels, salt reaching a seam.
        **({"vertical_checks": vertical} if vertical else {}),
        # How each input was carried past its last reading (#22).
        **({"assumptions": assumptions} if assumptions else {}),
        # What failed in this run (#55): the cycle that links it in reports it.
        **({"problems": problems} if problems else {}),
    }
    if requested_duration_s is not None:
        from .dsm2_coverage import publication
        from .forecast_coverage import Window

        coverage = publication(Window(now, requested_duration_s, STEP), tidefile, qual_file, pub, reach, days)
        entry["forecast_coverage"] = coverage
        if coverage["record_extent_status"] != "complete":
            # Report a partial ordinary product; do not extend or newly reject it.
            entry["problems"] = [*entry.get("problems", []), {
                "step": "forecast record extent (#267)",
                "error": "Requested future targets exceed or cannot be established from native/published flow or EC records; source validity unknown.",
            }]
    # The residence and exposure times by tide (fdmr_runner.network_timescales,
    # #197), worked out each night into the work dir, carried by each publish after it.
    from .network_timescales import carry

    carry(out_root, pub / reach, entry)
    (pub / "reach.json").write_text(json.dumps(entry, separators=(",", ":")), encoding="utf-8")
    writer.swap_link(out_root, stamp)
    writer.prune_folders(out_root, keep, stamp)  # keep the newest few
    return pub


def vertical_checks(pub: Path, reach: str, geo: dict, days: list[str], region_dir: Path) -> dict | None:
    """Fischer's estuarine Richardson number for every channel and step, from
    the published days' flows, areas, salinity and temperature, written into
    each day's quality file as `ri_e`; and the reach's `vertical_checks`
    (#181, fdmr_plugins.stratification). None where there is no salinity."""
    import numpy as np

    from fdmr_plugins import carve, stratification

    from .cycle_fields import read_days

    t0, step, flow = read_days(pub, reach, days, ["flow_up", "flow_down", "area"], "flow")
    _, _, qual = read_days(pub, reach, days, ["salinity", "temperature"], "quality")
    if t0 is None or not qual or not np.isfinite(qual["salinity"]).any():
        return None
    n = min(len(flow["area"]), len(qual["salinity"]))
    times = t0 + step * np.arange(n)
    els = geo["elements"]
    block = carve.block_of_reach(region_dir, reach) or reach
    temp = qual["temperature"][:n] if np.isfinite(qual["temperature"]).any() else None
    ri, out = stratification.check(
        times, (flow["flow_up"][:n] + flow["flow_down"][:n]) / 2, flow["area"][:n],
        [e.get("width_m", np.nan) for e in els], qual["salinity"][:n], [str(e["id"]) for e in els],
        [e["up"] for e in els], [e["down"] for e in els], [e["end_m"] for e in els],
        stratification.seams(region_dir, block), {str(nd["id"]): nd["id"] for nd in geo["nodes"]},
        stratification.vertical_of(region_dir, block), temp)
    stratification.add_to_days(pub, reach, days, ri, times)
    return out


def tidal_pools(path: Path, region_dir: Path) -> tuple[list, dict]:
    """Tidal pools from a region's file (regions/<id>/tidal_pools.toml, #163):
    each pool's area against level from its ground block's cells (each cell
    water at and above its bed, `flooded.surveyed_areas`), and where each is
    drawn (its `centre`)."""
    from fdmr_plugins import flooded
    from fdmr_plugins.dsm2 import breach

    pools, centres = [], {}
    for name, p in tomllib.loads(Path(path).read_text(encoding="utf-8"))["pool"].items():
        g = json.loads((Path(region_dir) / p["ground"]).read_text(encoding="utf-8"))
        rows = flooded.surveyed_areas([(0.0, 0.0, b, 1) for b in g["bed"] if b is not None], g["dx"])
        val = lambda v: float(v["value"] if isinstance(v, dict) else v)  # noqa: E731
        openings = tuple(breach.Opening(int(o["node"]), float(o["width_m"]), float(o["crest_m"]), float(o["coef"]))
                         for o in p["opening"])
        pools.append(breach.TidalPool(name, tuple(z for z, _ in rows), tuple(a for _, a in rows), val(p["start_m"]), openings))
        if p.get("centre"):
            centres[name] = {"lon": p["centre"]["lon"], "lat": p["centre"]["lat"]}
    return pools, centres


def with_banks(params: list[dict], channels: list, region_dir: Path) -> list[dict]:
    """Each channel's own values with its bank type (#139), where the region's
    bank_channels.json (tools/bank_channels.py) types it; the rest as given."""
    f = Path(region_dir) / "bank_channels.json"
    if not f.exists():
        return params
    typed = {int(c): v["type"] for c, v in json.loads(f.read_text(encoding="utf-8"))["channels"].items()}
    return [{**p, "bank": typed[c.number]} if c.number in typed else p for p, c in zip(params, channels)]


def temp_dir() -> Path:
    """DSM2's temporary files: on disk beside its install, not in /tmp, which
    is memory on the runner (#36); a short path, which QUAL needs."""
    d = DSM2_ROOT.parent / "qt"
    d.mkdir(exist_ok=True)
    return d


def prune_runs(work: Path, keep: int = 2) -> None:
    """Keep the newest few run folders: each holds HYDRO's full output, hundreds of MB."""
    import shutil

    runs = sorted((p for p in work.iterdir() if p.is_dir() and p.name[:2].isdigit()), key=lambda p: p.stat().st_mtime)
    for p in runs[: max(0, len(runs) - keep)]:
        shutil.rmtree(p)


def _reservoir_surveys(cfg: dict, region_dir: Path) -> dict:
    """The surveyed reservoirs' area against level, where the region's DSM2
    settings name a folder of surveys (`reservoir_surveys`, #123); none: DWR's."""
    if not cfg.get("reservoir_surveys"):
        return {}
    from fdmr_plugins import flooded

    return flooded.load_surveys(region_dir / cfg["reservoir_surveys"])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("store")
    ap.add_argument("work")
    ap.add_argument("--days", type=int, help="days before today: warm-up plus the past window (default: days_back in dsm2.toml)")
    ap.add_argument("--ahead", type=int, default=14, help="days of forecast")
    ap.add_argument("--as-of", help="pretend it is this UTC time, to check the forecast against what happened")
    ap.add_argument("--publish", help="publish the run as a reach into this folder (its `latest` link)")
    ap.add_argument("--what-if", help="a what-if's scenario file (fdmr_runner.scenario, #130)")
    ap.add_argument("--tidal-pools", help="tidal pools missing from DWR's grid to add to this run (#163; a file such as "
                                          "regions/<id>/tidal_pools.toml); default: dsm2.toml `tidal_pools`, if set")
    args = ap.parse_args(argv)
    region_dir = Path(args.region)
    cfg = load(region_dir)
    if cfg is None:
        print("no dsm2.toml in this region")
        return 1
    from . import scenario

    whatif = scenario.read(args.what_if)
    if whatif.get("flows"):
        cfg["flows"] = whatif["flows"]
    store = Store(args.store)
    hindcast = args.as_of is not None
    if hindcast:
        requested = int(datetime.fromisoformat(args.as_of).replace(tzinfo=timezone.utc).timestamp())
    else:
        requested = int(time.time())
    issue = requested // STEP * STEP
    # Stop observations at the issue before interpolation. A later sample could
    # otherwise bracket the issue and change even the last in-window value.
    # Only an offline replay has no published quarter-hour constraint.
    now = requested if hindcast and not args.publish else issue
    today = pst_midnight(now)
    if args.days is None:
        args.days = cfg.get("days_back", 28)
    from .forecast_coverage import pst_coupled_end

    start, end = today - args.days * DAY, pst_coupled_end(issue, args.ahead * DAY)
    t0 = start - DAY
    n = (end + DAY - t0) // STEP + 1
    live: list[study.LiveSeries | study.LiveSetting] = []
    assumed: list[dict] = []  # how each input was carried past its last reading (index.json `assumptions`)
    problems: list[dict] = []  # what failed in this run, published with it (#55)

    def last_reading(f: dict, lookback: int = 3 * DAY) -> int | None:
        # Clipping a later reading to the issue would invent a reading there.
        value = store.last_value(f["source"], f["site"], f["parameter"], t0 - lookback, now + 1)
        return value.t if value else None

    from . import virtual

    for f in cfg["live"]:
        series, how = carried_on(store, f, t0, n, now, use_river_forecasts=True, hindcast=hindcast)
        # The virtual gauges joining this inflow below its gauge (#116): estimates, added and labelled.
        for vg in virtual.for_delta_input(region_dir, f["path"]):
            q_v, a_v = virtual.series(store, vg, t0, STEP, n, now, hindcast)
            series = [a + b for a, b in zip(series, q_v)]
            assumed.append({**a_v, "input": f"{a_v['input']} (added to {f['path']})"})
            how += f" + virtual gauge {vg['id']}"
        # A what-if's changed release, carried down the river to this input (#130).
        for a in whatif.get("added", []):
            if (a.source, a.site, a.parameter) == (f["source"], f["site"], f["parameter"]):
                series = [v + x for v, x in zip(series, a.on(t0, STEP, n))]
                how += " + the what-if's changed release, carried down the river"
        values = resample([v * TO_DSS[f["units"]] for v in series], dss.interval(f["path"]))
        live.append(study.LiveSeries(f["path"], f["units"], t0, values))
        print(f"{f['path']:44s} {f['source']} {f['site']:9s} {how}")
        assumed.append({"input": f"{f['source']} {f['site']} {f['parameter']}", "how": how, "last_reading": last_reading(f),
                        **({"daily_held_flat": True} if f.get("duration") == "D" and not f.get("daily_shape") else {})})
    for g in cfg.get("live_gate", []):
        assumed.append({"input": f"gate {g.get('name', g['site'])}", "how": "held in its last state",
                        "last_reading": last_reading(g, 2 * DAY)})
    live += [gate_setting(store, g, t0, now) for g in cfg.get("live_gate", [])]
    live += [study.LiveSetting(f["path"], f.get("units", "UNSPECIF"), [(t0, f["value"])]) for f in cfg.get("fixed", [])]
    root = DSM2_ROOT
    dcfg = cfg.get("depletion")
    depletion = None
    if dcfg:
        days = live_depletion(store, dcfg, t0 - DAY, end + 2 * DAY, now)
        depletion = study.Depletion(dcfg["file"], tuple(dcfg["use"]), tuple(dcfg["returns"]),
                                    {t: v / CFS for t, v in days.items()}, dcfg.get("add_use", ""),
                                    dcfg.get("wetter", True), tuple(dcfg.get("rain_months", ())))
    settings = study.RunSettings(
        study=root / "inputs" / cfg["inputs"] / cfg["study"],
        replace=cfg["replace"], version=cfg["version"], version_settings=cfg["version_settings"],
        reference_year=cfg["reference_year"], tool=str(root / "bin" / "dsstool"), hydro=str(root / "bin" / "hydro"),
        qual=str(root / "bin" / "qual"), mains=cfg.get("mains", ["hydro.inp"]), depletion=depletion,
        temp_dir=str(temp_dir()),
        reservoir_surveys=_reservoir_surveys(cfg, Path(args.region)),
        forebay_guard=study.forebay_guard(cfg.get("forebay_guard")),
    )
    stamp = datetime.fromtimestamp(requested, timezone.utc).strftime("%Y%m%dT%H%MZ")
    run_dir = Path(args.work) / (stamp + ("-asof" if hindcast else ""))
    summary = study.build(settings, run_dir, start, end, live)
    # Channels with values of their own (#178): the region's parts.toml and the blocks carved out of the Delta's.
    from fdmr_plugins import carve

    own = carve.channel_values(region_dir, cfg.get("reach", "delta"))
    if own:
        rows = study.own_channel_values(settings, run_dir, summary["env"], own)
        assumed.append({"input": "channels' own values (#178)",
                        "how": "; ".join(f"channel {r['channel']}: " + ", ".join(f"{k} {r['was'][k]} to {r['now'][k]}" for k in r["now"]
                                                                                 if r["now"][k] != r["was"][k]) for r in rows)
                               + " (DWR's CHANNEL table in the run's own copy: HYDRO, our solver and QUAL read them)"})
        print(f"channels' own values (#178): {len(rows)} channels", flush=True)
    pools_file = args.tidal_pools or (str(Path(args.region) / cfg["tidal_pools"]) if cfg.get("tidal_pools") else None)
    if pools_file:  # water open to the tide that DWR's grid lacks (#163)
        from fdmr_plugins.dsm2 import breach

        pools, centres = tidal_pools(Path(pools_file), Path(args.region))
        assumed += breach.add_pools(run_dir, settings.mains, pools)
        cfg["pool_centres"] = {**centres, **dict(cfg.get("pool_centres") or {})}
        print(f"tidal pools added (#163): {', '.join(p.name for p in pools)}")
    if whatif.get("breaches"):  # a what-if's breached levees: tables added to the run (#130)
        from fdmr_plugins.dsm2 import breach

        made = [breach.Breach(**{k: tuple(v) if isinstance(v, list) else v for k, v in b.items() if k in breach.Breach.__dataclass_fields__})
                for b in whatif["breaches"]]
        assumed += breach.add(run_dir, settings.mains, made)
        centres = dict(cfg.get("pool_centres") or {})
        centres.update({b["name"]: b["centre"] for b in whatif["breaches"] if b.get("centre")})
        cfg["pool_centres"] = centres
    print(f"run folder {run_dir}: {len(summary['live'])} live inputs, {summary['reference_year']} from {cfg['reference_year']}")
    dp = summary.get("depletion") or {}
    assumed.append({"input": "island water use", "how": (f"DWR's averages, {dp['series']} series moved with {dcfg['source']} {dcfg['parameter']}"
                                                         if dp.get("series") else "DWR's averages")})
    if dp.get("series"):
        ch = [c * CFS for c in dp["change"] if c != 0.0]
        print(f"island water use: {dp['series']} series follow {dcfg['source']} {dcfg['parameter']} on {dp['days']} days"
              + (f"; net use changed by {mean(ch):+.1f} m3/s on average ({min(ch):+.1f} to {max(ch):+.1f})" if ch else ""), flush=True)
    if cfg.get("flows") == "ours":  # our own solver from DWR's inputs (#126); HYDRO's whole run if it fails
        try:
            made = ours.run(settings, run_dir)
            print(f"our solver: {args.days + args.ahead} days, {made['seconds']}", flush=True)
            assumed.append({"input": "flows", "how": "our own solver (fdmr_math::saint_venant) from DWR's inputs, DWR's gates "
                                                     "operated by DWR's rules; the tidefile's layout written from the same "
                                                     "inputs, with no HYDRO run (#126, #144)"})
        except Exception as e:  # noqa: BLE001  the cycle publishes HYDRO's flows instead
            print(f"our solver FAILED, HYDRO instead: {type(e).__name__}: {e}", flush=True)
            problems.append({"step": "our solver (flows)", "error": f"{type(e).__name__}: {e}"[:300]})
            (run_dir / ours.MARK).unlink(missing_ok=True)
            secs = study.run_hydro(settings, run_dir)
            print(f"hydro: {args.days + args.ahead} days in {secs:.0f} s")
    else:
        secs = study.run_hydro(settings, run_dir)
        print(f"hydro: {args.days + args.ahead} days in {secs:.0f} s")
    guard = summary.get("forebay_guard")
    if guard:  # how low the forebay went, and whether its gates were opened (#184)
        try:
            low = study.forebay_report(output.tidefile(run_dir), guard)
            print(f"forebay guard ({guard['reservoir']}): lowest {low['lowest_ft']} ft, {low['hours_below_open']} h below "
                  f"{guard['open_below_ft']} ft", flush=True)
            if low["hours_below_open"]:
                assumed.append({"input": f"{guard['reservoir']} intake gates",
                                "how": f"opened for {low['hours_below_open']} h with the forebay below {guard['open_below_ft']} ft "
                                       f"(lowest {low['lowest_ft']} ft): the forebay guard (#184)"})
        except (OSError, KeyError, ValueError) as e:
            print(f"forebay guard: no report ({type(e).__name__}: {e})", flush=True)
    # After HYDRO, every QUAL run and GTM only read its tidefile and write
    # files of their own: each study is written first, then they run side by
    # side (#37). jobs: (program, main, unlimited stack, label, required).
    jobs: list[tuple[str, str, bool, str, bool]] = [(settings.qual, main, False, f"qual ({main})", True) for main in settings.mains[1:]]
    # Capture the vectors once, before either solution runs. The separate
    # operated transport must never import a QUAL or GTM output field.
    own_quality = not hindcast and cfg.get("shadow", {}).get("transport_quality", False)
    forcing_weather = forcing_temp = forcing_sed = None
    weather_support = {}
    tcfg = cfg.get("temperature")
    if tcfg and len(settings.mains) > 1:
        from fdmr_plugins.dsm2 import temperature

        try:
            wx, how = weather(store, tcfg, t0, n, now, use_forecast=not hindcast, support=weather_support)
            measured = [carried_on(store, f, t0, n, now, use_river_forecasts=False) for f in tcfg["water"]]
        except ValueError as error:
            # Missing optional heat inputs must not discard EC or the independent mud run.
            if not own_quality:
                raise
            problems.append({"step": "temperature inputs", "error": str(error)[:300]})
            tcfg = None
    if tcfg and len(settings.mains) > 1:
        for p, h in how.items():
            print(f"weather {p:28s} {h}")
            assumed.append({"input": f"weather {p}", "how": h})
        climate = temperature.Climate(t0, wx["air_temperature"], wx["dew_point"], wx["wind_speed"], wx["cloud_cover"], wx["air_pressure"])
        water = {}
        for f, (values, h) in zip(tcfg["water"], measured, strict=True):
            water[f["name"]] = values
            print(f"water temperature {f['name']:10s} {f['source']} {f['site']:9s} {h}")
            assumed.append({"input": f"inflow temperature {f['name']} ({f['source']} {f['site']})", "how": h, "last_reading": last_reading(f)})
        outputs = [(c["output"], c["channel"], str(c["distance"])) for c in cfg.get("temp_checks", [])]
        forcing_weather, forcing_temp = wx, water
        counts = temperature.write_study(run_dir, settings.mains[1], summary["env"], settings.tool, climate, water,
                                         tcfg["inflows"], tcfg.get("scalars", {}), outputs)
        jobs.append((settings.qual, temperature.MAIN, False,
                     f"qual (temperature: {', '.join(f'{g} {k} inflows' for g, k in counts.items())})", True))
    scfg = cfg.get("sediment")
    gtm = root / "bin" / "gtm"
    if scfg and len(settings.mains) > 1 and (gtm.exists() or own_quality):
        from fdmr_plugins.dsm2 import sediment

        water = {}
        complete = True
        for f in scfg["water"]:
            try:
                water[f["name"]], h = ssc_series(store, f, t0, n, now)
            except ValueError as e:  # a gauge with nothing: that inflow brings none, and says so
                complete = False
                water[f["name"]], h = [0.0] * n, f"no data ({e}); taken as 0 mg/L"
            print(f"sediment {f['name']:10s} {f['source']} {f['site']:9s} {h}")
            assumed.append({"input": f"inflow sediment {f['name']} ({f['source']} {f['site']})", "how": h, "last_reading": last_reading(f)})
        if complete:
            forcing_sed = water
    if scfg and len(settings.mains) > 1 and gtm.exists():
        outputs = [(c["output"], c["channel"], str(c["distance"])) for c in cfg.get("sediment_checks", [])]
        counts = sediment.write_study(run_dir, settings.mains[1], summary["env"], settings.tool, t0, water,
                                      scfg["inflows"], scfg["scalars"], scfg["diameter_mm"], outputs, scfg.get("constants"))
        for name, v in (scfg.get("constants") or {}).items():
            if counts.get(name):
                assumed.append({"input": f"inflow sediment, {name}", "how": f"{counts[name]} inflows at a fixed {v:g} mg/L (dsm2.toml [sediment.constants])"})
        if counts.get("none"):
            assumed.append({"input": "inflow sediment, other inflows",
                            "how": f"{counts['none']} inflows (eastside streams, treatment plants and any others) bring no sediment: no live gauge"})
        # Not required: a failed sediment run leaves the rest of the run as it is.
        jobs.append((str(gtm), sediment.MAIN, True, f"gtm (sediment: {', '.join(f'{g} {k} inflows' for g, k in counts.items())})", False))
    if own_quality:
        from fdmr_plugins.dsm2 import operated_quality

        operated_quality.write_inputs(run_dir, t0, issue, forcing_weather, forcing_temp, forcing_sed,
                                      weather_support=weather_support)
    t_side = time.time()
    done = study.side_by_side([(p, m, big) for p, m, big, _, _ in jobs], run_dir, settings.temp_dir)
    for _, main, _, label, required in jobs:
        r = done[main]
        if isinstance(r, Exception):
            print(f"{label} FAILED: {r}", flush=True)
            if required:
                raise r
            problems.append({"step": "GTM sediment run", "error": str(r)[:300]})
        else:
            print(f"{label}: {r:.0f} s")
    print(f"after hydro, side by side: {time.time() - t_side:.0f} s")
    kinds = [(c, "flow") for c in cfg.get("checks", [])]
    if len(settings.mains) > 1:
        kinds += [(c, "ec") for c in cfg.get("ec_checks", [])]
        kinds += [(c, "temp") for c in cfg.get("temp_checks", []) if tcfg]
        kinds += [(c, "ssc") for c in cfg.get("sediment_checks", []) if output.files(run_dir)["sediment"].exists()]
    sediment_checks = []
    for c, kind in kinds:
        try:  # one check's failure, any part of it, does not stop the run
            r = check(store, run_dir, cfg, c, start + 7 * DAY, issue, kind)
            print("past    ", json.dumps(r))
            if kind == "ssc":
                r14 = check(store, run_dir, cfg, c, today - 14 * DAY, issue, kind)
                sediment_checks.append({**r14, "site": f"{c['source']} {c['site']}", "channel": c["channel"],
                                        "relation": c["relation"]["area"], "unit": "mg/L"})
            if hindcast:
                print("forecast", json.dumps(check(store, run_dir, cfg, c, issue, min(end, int(time.time())) // STEP * STEP, kind)))
        except Exception as e:
            print(f"check {c['name']} ({kind}) FAILED {e}", flush=True)
            problems.append({"step": f"check {c['name']} ({kind})", "error": str(e)[:300]})
    nets = []
    for c in cfg.get("net_checks", []):
        try:
            nets.append(net_check(store, run_dir, c, today - 14 * DAY, today))
        except Exception as e:  # one check's failure does not stop the run
            print(f"net check {c['name']} FAILED {e}", flush=True)
            problems.append({"step": f"net check {c['name']}", "error": str(e)[:300]})
    for r in nets:
        print("net     ", json.dumps(r))
    store.close()
    if args.publish:  # a hindcast publishes too, wherever it is told (fdmr_runner.nightly)
        pub = publish_run(run_dir, cfg, region_dir, issue, end, Path(args.publish), net_checks=nets, assumptions=assumed,
                          sediment_checks=sediment_checks, problems=problems, requested_duration_s=args.ahead * DAY)
        size = sum(p.stat().st_size for p in pub.rglob("*") if p.is_file())
        print(f"published {pub} ({size / 1e6:.1f} MB)")
        prune_runs(Path(args.work))
    return 0


if __name__ == "__main__":
    sys.exit(main())
