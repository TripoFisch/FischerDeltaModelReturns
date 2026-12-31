"""A channel network built from open data, run every cycle and published as
a network reach (#152): the region's reach with a `network` file
(region.toml; the network's `<network>.toml` and `.json`, fdmr_runner.network_build),
driven by `fdmr_plugins.open_network` on the store's readings.

Each run starts from rest a week (with salt; two days without) before the
published window, so that what is published has settled; the window runs
from 14 days before now to the common supported sea-level horizon
(up to 15 days, allowing for publication delay). "Now" is the sea station's last measured level. Published at
STEP_S steps, as the Delta's network is (docs/format.md, network geometry):

- `geometry/<reach>.json`: every channel an element, its two junctions, its
  line and its mean water-surface width. A barrier that stands open but in
  storms (`close-at-level`) joins its two junctions into one on the map;
  the inner side of a discharge sluice is where water leaves to sea
  (`stage_boundary`), as is the sea's own junction; a river's is a
  `flow_boundary`.
- `<day>.fdf`: `flow_up`, `flow_down` (m3/s), `area` (the channel's water
  over its length, m2) and `level` (the mean of its points, m on the
  network's datum).
- `<day>.quality.fdf`: `salinity` from the carried chloride (psu;
  `salinity_from_chloride`), `ri_e`, Fischer's estuarine Richardson
  number over a lunar day (#181, `fdmr_plugins.stratification`), and
  `depth`, the water over the channel's deepest bed, the mean along it (m).
- `<day>.nodes.fdf`: each junction's `inflow` from the rivers (m3/s).
- `reach.json`: the reach's index entry, with what was assumed past the
  readings (`assumptions`), and `station_checks`: over the last CHECK_DAYS,
  the model at each of the network's stations (`<network>.toml`
  [[stations]]) against its 10-minute readings: the level's RMSE, mean error
  and tidal range (the daily high less low, model over measured); beside it,
  each other model the station names (`beside`, such as NOAA's own model of
  the estuary; `beside()`), scored on the same readings with ours; and the
  chloride's medians, measured and modelled; and, with salt, `intakes`
  (#195): each intake's (`<network>.toml` [[intakes]]) modelled chloride,
  its mean over the day to now and its highest from now to the run's end
  (the forecast), mg/L; and `vertical_checks` (#181): where and when the
  network's declared vertical profile breaks, stratified channels and salt
  reaching a seam.

    python -m fdmr_runner.network_run ../regions/rhine-meuse <store> <out>
"""

from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import sys
import time
from pathlib import Path

import fdmr_geo
import numpy as np

from fdmr_plugins import open_network
from fdmr_plugins.open_network.salt import KNUDSEN
from fdmr_store import Store

from . import tidal_window, writer
from .region import load_region

STEP_S = 900  # published every 15 minutes, as the Delta's network (FDMR's choice)
DAY = 86_400
DAYS_BACK = 14
SALT_SPIN_UP_S = 7 * DAY  # chloride settles from the rivers' water in about a week (tools/validation/rhine_meuse_tidal)
CHECK_DAYS = 7  # each run is checked against the stations over its last week (FDMR's choice: tools/validation/rhine_meuse_tidal judges fortnights)


def salinity_from_chloride(cl_mg_l):
    """Salinity (psu) from chloride (mg/L): S = 1.80655 Cl, chlorinity in g/kg
    (ref:wooster1969), a litre of the water taken as a kilogram (at sea water's
    density, 1025 kg/m3, this reads 2.5% high; in the brackish rivers, less)."""
    return KNUDSEN * np.asarray(cl_mg_l, dtype=float) / 1000.0


def store_series(store: Store):
    def series(source, site, quantity, t0, t1):
        return [(v.t, v.value) for v in store.values(source, site, quantity, int(t0), int(t1) + 1, present=True)]
    return series


BESIDE_GAP_S = 1800  # a reading is scored beside another model only where that model's levels lie at most this far apart round it


def tide_rmse(a: np.ndarray, b: np.ndarray) -> float:
    """The RMS difference of two level series with each one's own mean taken
    off: the tide's shape and size, whatever datum each is on."""
    return round(float(np.sqrt(np.mean(((a - a.mean()) - (b - b.mean())) ** 2))), 3)


def high_water_metrics(tm: np.ndarray, model: np.ndarray, obs: np.ndarray) -> dict:
    """Mean absolute high-water peak level error (m) and peak timing error (min)
    over 12.42-h semidiurnal tidal windows with sufficient coverage."""
    if len(tm) < 40:
        return {}
    half_tide = 6.21 * 3600.0
    t_end = float(tm[-1])
    cur = float(tm[0])
    dh_err, dt_min = [], []
    while cur + 2 * half_tide <= t_end + 600.0:
        mask = (tm >= cur) & (tm < cur + 2 * half_tide)
        if int(mask.sum()) >= 12:
            tw, mw, ow = tm[mask], model[mask], obs[mask]
            io = int(np.argmax(ow))
            if 0 < io < len(ow) - 1:
                im = int(np.argmax(mw))
                dh_err.append(abs(float(mw[im]) - float(ow[io])))
                dt_min.append(abs(float(tw[im]) - float(tw[io])) / 60.0)
        cur += 2 * half_tide
    if not dh_err:
        return {}
    return {
        "high_water_mae_m": round(float(np.mean(dh_err)), 3),
        "high_water_timing_mae_min": round(float(np.mean(dt_min)), 1),
    }


def daily_range_ratio(tm: np.ndarray, a: np.ndarray, b: np.ndarray) -> float | None:
    """The mean daily range (high less low) of `a` over that of `b`, over the
    whole days of readings (more than 100 in a day, as station_checks)."""
    days = ((tm - tm[0]) // DAY).astype(int)
    full = [d for d in np.unique(days) if (days == d).sum() > 100]
    if not full:
        return None
    return round(float(np.mean([np.ptp(a[days == d]) for d in full]) / np.mean([np.ptp(b[days == d]) for d in full])), 3)


def beside(store: Store, other: dict, tm: np.ndarray, v: np.ndarray, m: np.ndarray, t0: int, now: int) -> dict | None:
    """Another model's level at a check station (`<network>.toml` [[stations]]
    `beside`: its `name`, `source` and `site` in the store) scored with ours,
    on the readings `v` (at times `tm`, ours there `m`) its own series covers:
    the RMS difference of each from the readings with each series' own mean
    taken off (`rmse_tide_m`, `ours_rmse_tide_m`), its mean daily range over
    the readings' (`range_ratio`), and its mean less the readings' mean
    (`offset_m`), which holds the difference of datums where its own is not
    stated. None with fewer than 100 readings covered."""
    vals = store.values(other["source"], other["site"], "water_level", t0 - BESIDE_GAP_S, now + BESIDE_GAP_S + 1, present=True)
    if len(vals) < 2:
        return None
    ot = np.array([x.t for x in vals], dtype=float)
    ov = np.array([x.value for x in vals])
    i = np.clip(np.searchsorted(ot, tm), 1, len(ot) - 1)
    covered = (tm >= ot[0]) & (tm <= ot[-1]) & (ot[i] - ot[i - 1] <= BESIDE_GAP_S)
    if covered.sum() < 100:
        return None
    tc, vc, mc = tm[covered], v[covered], m[covered]
    oc = np.interp(tc, ot, ov)
    return {"readings": int(covered.sum()), "rmse_tide_m": tide_rmse(oc, vc), "ours_rmse_tide_m": tide_rmse(mc, vc),
            **({"range_ratio": r} if (r := daily_range_ratio(tc, oc, vc)) is not None else {}),
            "offset_m": round(float(oc.mean() - vc.mean()), 3)}


def station_checks(cfg: dict, store: Store, out: dict, now: int) -> list[dict]:
    """Each station's check over the last CHECK_DAYS (module docstring)."""
    t = out["times"].astype(float)
    t0 = now - CHECK_DAYS * DAY
    k = (t > t0) & (t <= now)
    res = []
    sea_source = next(j["stage"]["source"] for j in cfg["junctions"] if "stage" in j)  # a station's agency, unless it names its own
    for st in cfg.get("stations", []):
        site, source = st["site"], st.get("source", sea_source)
        rec = {"site": site}
        if st.get("level", True) and site in out["stations"]:
            vals = store.values(source, site, "water_level", t0, now + 1, present=True)
            if len(vals) > 100:
                tm = np.array([v.t for v in vals], dtype=float)
                v = np.array([v.value for v in vals])
                m = np.interp(tm, t[k], out["stations"][site][k])
                days = ((tm - tm[0]) // DAY).astype(int)
                rm = [np.ptp(m[days == d]) for d in np.unique(days) if (days == d).sum() > 100]
                ro = [np.ptp(v[days == d]) for d in np.unique(days) if (days == d).sum() > 100]
                rec |= {"level_readings": int(len(v)), "level_rmse_m": round(float(np.sqrt(np.mean((m - v) ** 2))), 3),
                        "level_bias_m": round(float(np.mean(m - v)), 3),
                        **({"range_ratio": round(float(np.mean(rm) / np.mean(ro)), 3)} if ro else {}),
                        **high_water_metrics(tm, m, v)}
                for other in st.get("beside", []):
                    got = beside(store, other, tm, v, m, t0, now)
                    if got:
                        rec[other["name"]] = got
        if st.get("chloride") and "stations_c" in out and site in out["stations_c"]:
            vals = store.values(source, site, "chloride", t0, now + 1, present=True)
            if len(vals) > 100:
                tm = np.array([v.t for v in vals], dtype=float)
                m = np.interp(tm, t[k], out["stations_c"][site][k])
                rec |= {"chloride_readings": len(vals), "chloride_median_measured": round(float(np.median([v.value for v in vals]))),
                        "chloride_median_model": round(float(np.median(m)))}
        if len(rec) > 1:
            res.append(rec)
    return res


def intakes(cfg: dict, out: dict, now: int) -> list[dict]:
    """Each intake's modelled chloride: the mean over the day to now, and
    the highest from now on (module docstring)."""
    t = out["times"].astype(float)
    day, ahead = (t > now - DAY) & (t <= now), t > now
    res = []
    for i in cfg["intakes"]:
        c = out["intakes_c"][i["id"]]
        res.append({"id": i["id"], "name": i["name"], "lon": i["lon"], "lat": i["lat"],
                    "chloride_day_mg_l": round(float(np.mean(c[day]))) if day.any() else None,
                    "chloride_ahead_max_mg_l": round(float(np.max(c[ahead]))) if ahead.any() else None})
    return res


def sea_forecast(stage: dict) -> tuple[dict, str]:
    """Where the sea level's forecast comes from (the series that sets how far
    a run reaches past now): the station's own `water_level_forecast`; or its
    `forecast_from` station's, or the series that one names (`quantity`, such
    as a tide prediction, #194)."""
    other = stage.get("forecast_from")
    if other and not stage.get("forecast"):
        return other, other.get("quantity", "water_level_forecast")
    return stage, "water_level_forecast"


def network_reach(region) -> dict | None:
    return next((r for r in region.reaches if r.get("network")), None)


def first_reading(cfg: dict, store: Store, since: int) -> int:
    """The latest of the first readings since `since` among every series the
    network is driven by (a river's moved by its lag): where a run can start."""
    srcs = [(j["stage"], "water_level") for j in cfg["junctions"] if "stage" in j]
    srcs += [(src, "discharge") for j in cfg["junctions"] for src in open_network.inflows(j)]
    srcs += [(g["discharge"], "discharge") for g in cfg.get("gates", []) if "discharge" in g]
    srcs += [(b, "chloride") for b in (cfg.get("salt") or {}).get("boundary", {}).values()]
    first = since
    for src, q in srcs:
        if not isinstance(src, dict) or "source" not in src or "site" not in src:
            continue
        lag_h = src.get("lag_h", 0)
        lag = int(max(lag_h) * 3600) if isinstance(lag_h, list) else int(lag_h * 3600)  # a window of lags: its far end
        vals = store.values(src["source"], src["site"], q, since - lag - 3 * DAY, since + 400 * DAY, present=True)
        if not vals:
            raise ValueError(f"no {q} at {src['site']} in the store")
        first = max(first, vals[0].t + lag)
    return first


def _ring_tester():
    # A single shoreline may have tens of thousands of edges. For a pool
    # sample only edges at its latitude can contribute to the crossing count.
    bands = {}

    def _pt_in_ring(x: float, y: float, ring: list) -> bool:
        if id(ring) not in bands:
            xs, ys = zip(*ring)
            bottom, top = min(ys), max(ys)
            height = (top - bottom) or 1.0
            count = min(512, 1 + len(ring) // 12)
            rows = [[] for _ in range(count)]
            scale = count / height
            for a, b in zip(ring, ring[1:]):
                lo, hi = sorted((int((a[1] - bottom) * scale), int((b[1] - bottom) * scale)))
                for k in range(lo, min(hi + 1, count)):
                    rows[k].append((a, b))
            bands[id(ring)] = min(xs), max(xs), bottom, top, scale, rows, ring
        left, right, bottom, top, scale, rows, _ = bands[id(ring)]
        if x < left or x > right or y < bottom or y >= top:
            return False
        inside_r = False
        for (x0, y0), (x1, y1) in rows[min(len(rows) - 1, int((y - bottom) * scale))]:
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                inside_r = not inside_r
        return inside_r

    return _pt_in_ring


def _make_display_water_tester(region_dir: Path | None):
    """Return a fast `(lon, lat) -> bool` tester from `display_water.json`, or `None` if absent."""
    if region_dir is None:
        return None
    dw_path = Path(region_dir) / "display_water.json"
    if not dw_path.exists():
        return None
    try:
        dw = json.loads(dw_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None
    features = (dw.get("geojson") or {}).get("features") or []
    all_rings: list[tuple[tuple[float, float, float, float], list[list[float]]]] = []
    for feat in features:
        geom = feat.get("geometry") or {}
        gtype = geom.get("type")
        polys = [geom.get("coordinates", [])] if gtype == "Polygon" else (geom.get("coordinates", []) if gtype == "MultiPolygon" else [])
        for poly in polys:
            if not poly or not poly[0]:
                continue
            outer = poly[0]
            xs = [pt[0] for pt in outer]
            ys = [pt[1] for pt in outer]
            all_rings.append(((min(xs), min(ys), max(xs), max(ys)), poly))
    if not all_rings:
        return None

    _pt_in_ring = _ring_tester()

    def _is_wet(px: float, py: float) -> bool:
        for (rw, rs, re, rn), poly in all_rings:
            if px < rw or px > re or py < rs or py > rn:
                continue
            if _pt_in_ring(px, py, poly[0]) and not any(_pt_in_ring(px, py, hole) for hole in poly[1:]):
                return True
        return False

    return _is_wet


def _centered_display_line(coords: list, sections: list, is_wet=None) -> list:
    """Shift interior display vertices to the wet cross-section midpoint
    `0.5 * (left_bank_m + right_bank_m)` where surveyed banks are asymmetric,
    never shifting sections borrowed via `from_channel` and never pushing a
    wet centerline vertex onto dry land outside `display_water.json`."""
    if len(coords) < 3 or not sections or not all("banks_m" in s and "at_m" in s for s in sections):
        return coords
    import math
    import fdmr_geo

    mids = np.array(
        [0.0 if "from_channel" in s else 0.5 * (float(s["banks_m"][0]) + float(s["banks_m"][1])) for s in sections],
        dtype=float,
    )
    if float(np.max(np.abs(mids))) < 25.0:
        return coords
    # 3-point moving average along sections to prevent zig-zags across side coves:
    if len(mids) >= 3:
        mids = np.convolve(np.pad(mids, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid")
    sec_s = np.array([float(s["at_m"]) for s in sections], dtype=float)
    pts = np.asarray(coords, dtype=float)
    lat0 = float(np.mean(pts[:, 1]))
    x, y = fdmr_geo.xy(pts[:, 0], pts[:, 1], lat0)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    total = float(s[-1])
    if total <= 1.0:
        return coords
    kx = fdmr_geo.M_PER_DEG * math.cos(math.radians(lat0))
    out = [list(coords[0])]
    taper_len = min(1200.0, 0.2 * total)
    for i in range(1, len(coords) - 1):
        si = float(s[i])
        f_idx = min(len(pts) - 1, i + 1)
        b_idx = max(0, i - 1)
        tx, ty = float(x[f_idx] - x[b_idx]), float(y[f_idx] - y[b_idx])
        norm = math.hypot(tx, ty)
        if norm < 1e-6:
            out.append(list(coords[i]))
            continue
        nx, ny = -ty / norm, tx / norm
        off_m = float(np.interp(si, sec_s, mids))
        edge_d = min(si, total - si)
        if edge_d < taper_len and taper_len > 0:
            off_m *= edge_d / taper_len
        cand = [round((float(x[i]) + off_m * nx) / kx, 6), round((float(y[i]) + off_m * ny) / fdmr_geo.M_PER_DEG, 6)]
        if is_wet is not None and not is_wet(cand[0], cand[1]):
            placed = list(coords[i])
            for frac in (0.5, 0.25):
                sub = [round((float(x[i]) + frac * off_m * nx) / kx, 6), round((float(y[i]) + frac * off_m * ny) / fdmr_geo.M_PER_DEG, 6)]
                if is_wet(sub[0], sub[1]):
                    placed = sub
                    break
            out.append(placed)
        else:
            out.append(cand)
    out.append(list(coords[-1]))
    return out


def _pool_points_from_display_water(
    region_dir: Path | None,
    cfg: dict,
    built_pools: list[dict],
    pos: dict[str, tuple[float, float]],
    max_points: int = 900,
) -> dict[str, list[list[float]]]:
    """Sample wet (lon, lat) grid points inside `display_water.json` for each pool's basin."""
    if region_dir is None or not built_pools:
        return {}
    dw_path = Path(region_dir) / "display_water.json"
    if not dw_path.exists():
        return {}
    try:
        dw = json.loads(dw_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}
    features = (dw.get("geojson") or {}).get("features") or []
    all_rings: list[tuple[tuple[float, float, float, float], list[list[float]]]] = []
    for feat in features:
        geom = feat.get("geometry") or {}
        gtype = geom.get("type")
        polys = [geom.get("coordinates", [])] if gtype == "Polygon" else (geom.get("coordinates", []) if gtype == "MultiPolygon" else [])
        for poly in polys:
            if not poly or not poly[0]:
                continue
            outer = poly[0]
            xs = [pt[0] for pt in outer]
            ys = [pt[1] for pt in outer]
            all_rings.append(((min(xs), min(ys), max(xs), max(ys)), poly))
    if not all_rings:
        return {}

    _pt_in_ring = _ring_tester()

    cfg_pools = {p["id"]: p for p in cfg.get("pools", [])}
    out_pts: dict[str, list[list[float]]] = {}
    for bp in built_pools:
        pid = bp["id"]
        cp = cfg_pools.get(pid, {})
        j_lon, j_lat = pos.get(bp["junction"], (0.0, 0.0))
        basin_ring: list[list[float]] | None = None
        if "coords" in cp and isinstance(cp["coords"], list) and len(cp["coords"]) >= 3:
            raw_ring = [[float(pt[0]), float(pt[1])] for pt in cp["coords"]]
            if raw_ring[0] != raw_ring[-1]:
                raw_ring.append(list(raw_ring[0]))
            basin_ring = raw_ring
            rxs = [pt[0] for pt in basin_ring]
            rys = [pt[1] for pt in basin_ring]
            w, s, e, n = min(rxs), min(rys), max(rxs), max(rys)
        elif "bbox" in cp and len(cp["bbox"]) == 4:
            w, s, e, n = [float(v) for v in cp["bbox"]]
        else:
            rad_m = max(1200.0, math.sqrt(max(float(bp.get("area_m2", 1.0)), 1.0) / math.pi) * 1.45)
            dlat = rad_m / fdmr_geo.M_PER_DEG
            dlon = dlat / max(math.cos(math.radians(j_lat)), 0.1)
            w, s, e, n = j_lon - dlon, j_lat - dlat, j_lon + dlon, j_lat + dlat
        cand_polys = [
            ((rw, rs, re, rn), poly) for (rw, rs, re, rn), poly in all_rings
            if not (re < w or rw > e or rn < s or rs > n)
        ]
        if not cand_polys:
            continue
        nx_g = ny_g = 44
        dx = (e - w) / nx_g
        dy = (n - s) / ny_g
        pts: list[list[float]] = []
        # A fixed sample per cell avoids rows of dots and keeps locations stable
        # across cycles. Test the rounded coordinates the browser will receive.
        rng = random.Random(pid)
        for iy in range(ny_g):
            for ix_g in range(nx_g):
                px = round(w + (ix_g + rng.random()) * dx, 5)
                py = round(s + (iy + rng.random()) * dy, 5)
                if basin_ring is not None and not _pt_in_ring(px, py, basin_ring):
                    continue
                wet = any(
                    rw <= px <= re and rs <= py <= rn and _pt_in_ring(px, py, poly[0])
                    and not any(_pt_in_ring(px, py, hole) for hole in poly[1:])
                    for (rw, rs, re, rn), poly in cand_polys
                )
                if wet:
                    pts.append([px, py])
        if len(pts) > max_points:
            step = len(pts) / max_points
            pts = [pts[int(i * step)] for i in range(max_points)]
        if pts:
            out_pts[pid] = pts
    return out_pts


def _interior_passage_gates(cfg: dict, built: dict) -> list[tuple[int, dict]]:
    """Regulated interior sluices/locks/culverts between two used non-staged junctions."""
    used = {c[k] for c in built["channels"] for k in ("from", "to")}
    staged = {j["id"] for j in cfg["junctions"] if "stage" in j}
    out: list[tuple[int, dict]] = []
    for g_idx, g in enumerate(cfg.get("gates", [])):
        if g["rule"] != "close-at-level" and g["from"] in used and g["to"] in used and g["to"] not in staged:
            out.append((g_idx, g))
    return out


def _channel_paths(region_dir: Path | None, reach: str) -> dict:
    """Geographic paths for published positions, distinct from surveyed
    hydraulic spacing, sections and storage in the network build."""
    if region_dir is None or not (path := region_dir / f"{reach}_paths.json").exists():
        return {}
    paths = json.loads(path.read_text(encoding="utf-8"))
    if paths["schema"] != 1 or not paths["source"]:
        raise ValueError(f"invalid channel path file {path}")
    for key, line in paths["lines"].items():
        if len(line) < 2 or any(p == q for p, q in zip(line, line[1:])):
            raise ValueError(f"degenerate channel path {key}")
    for points in (paths["nodes"].values(), *paths["lines"].values()):
        if any(not (-180 <= x <= 180 and -90 <= y <= 90) for x, y in points):
            raise ValueError(f"invalid geographic coordinates in {path}")
    return paths


def geometry(
    reach: str,
    cfg: dict,
    built: dict,
    mean_level: np.ndarray,
    region_dir: Path | None = None,
) -> tuple[dict, dict]:
    """The published geometry, and each junction's id there (merged open storm
    barriers sharing one; regulated interior locks/sluices kept distinct with
    explicit gate-passage elements so closed structures pass zero parcels)."""
    ids = {j["id"]: k + 1 for k, j in enumerate(cfg["junctions"])}
    used = {c[k] for c in built["channels"] for k in ("from", "to")}
    for p in built.get("pools", []):
        if p.get("junction"):
            used.add(p["junction"])
    passage_gates = _interior_passage_gates(cfg, built)
    passage_gate_ids = {g["id"] for _, g in passage_gates}
    for g in cfg.get("gates", []):
        if g["rule"] == "close-at-level":
            ids[g["from"]] = ids[g["to"]]  # open storm barrier: one junction on the map
    kind = {}
    for j in cfg["junctions"]:
        if "stage" in j:
            kind[j["id"]] = "stage_boundary"
        elif "inflow" in j:
            kind[j["id"]] = "flow_boundary"
    for g in cfg.get("gates", []):
        if ids[g["from"]] != ids[g["to"]] and g["id"] not in passage_gate_ids:
            kind[g["from"]] = "stage_boundary"  # water leaving through sea sluices goes to sea
    pos = {j["id"]: (j["lon"], j["lat"]) for j in cfg["junctions"]}
    paths = _channel_paths(region_dir, reach)
    routes = paths.get("lines", {})
    if unknown := paths.get("nodes", {}).keys() - pos.keys():
        raise ValueError(f"unknown junctions in channel paths: {sorted(unknown)}")
    hydraulic_pos = pos.copy()
    pos.update(paths.get("nodes", {}))
    nodes, seen = [], set()
    for j in cfg["junctions"]:
        if j["id"] not in used or ids[j["id"]] in seen:
            continue
        seen.add(ids[j["id"]])
        nodes.append({"id": ids[j["id"]], "lon": pos[j["id"]][0], "lat": pos[j["id"]][1], "name": j["id"],
                      **({"kind": kind[j["id"]]} if j["id"] in kind else {})})
    cfg_channels = {c["id"]: c for c in cfg.get("channels", [])}
    is_wet = _make_display_water_tester(region_dir)
    elements, lines = [], []
    for k, c in enumerate(built["channels"]):
        widths = [float(np.interp(mean_level[k], s["z"], s["w"])) for s in c["sections"]]
        ccfg = cfg_channels.get(c["id"], {})
        el = {
            "id": k + 1,
            "name": c["id"],
            "up": ids[c["from"]],
            "down": ids[c["to"]],
            "start_m": 0.0,
            "end_m": c["length_m"],
            "width_m": round(float(np.mean(widths)), 1),
        }
        if "display_width_m" in ccfg:
            el["display_width_m"] = round(float(ccfg["display_width_m"]), 1)
        if "ambient_width_m" in ccfg:
            el["ambient_width_m"] = round(float(ccfg["ambient_width_m"]), 1)
        elements.append(el)
        lines.append(routes.get(c["id"]) or _centered_display_line(c["coords"], c["sections"], is_wet=is_wet))
    for _, g in passage_gates:
        p0, p1 = hydraulic_pos[g["from"]], hydraulic_pos[g["to"]]
        kx = fdmr_geo.M_PER_DEG * math.cos(math.radians(0.5 * (p0[1] + p1[1])))
        dist_m = max(25.0, round(math.hypot((p1[0] - p0[0]) * kx, (p1[1] - p0[1]) * fdmr_geo.M_PER_DEG), 1))
        elements.append({
            "id": len(elements) + 1,
            "name": f"gate:{g['id']}",
            "up": ids[g["from"]],
            "down": ids[g["to"]],
            "start_m": 0.0,
            "end_m": dist_m,
            "width_m": round(float(g.get("width_m", 20.0)), 1),
        })
        lines.append(routes.get(elements[-1]["name"]) or [
            [round(v, 6) for v in pos[g[side]]] for side in ("from", "to")
        ])
    if unknown := routes.keys() - {e["name"] for e in elements}:
        raise ValueError(f"unknown channels in paths: {sorted(unknown)}")
    # Each gate at the junction on its network side (#177): the sluices, or a barrier shut only in storms.
    gates = [{"name": g["id"], "node": ids[g["from"]]} for g in cfg.get("gates", []) if g.get("from") in ids]
    out_geo: dict = {"reach": reach, "dims": 1, "network": True, "elements": elements, "nodes": nodes, "lines": lines, "gates": gates}
    built_pools = built.get("pools") or []
    if built_pools:
        pool_pts = _pool_points_from_display_water(region_dir, cfg, built_pools, pos)
        pools_geo = []
        links_geo = []
        for bp in built_pools:
            pid = bp["id"]
            j_id = ids[bp["junction"]]
            pts = pool_pts.get(pid)
            if pts:
                clon = round(sum(pt[0] for pt in pts) / len(pts), 5)
                clat = round(sum(pt[1] for pt in pts) / len(pts), 5)
            else:
                clon, clat = round(pos[bp["junction"]][0], 5), round(pos[bp["junction"]][1], 5)
            p_entry: dict = {
                "id": pid,
                "nodes": [j_id],
                "area_m2": float(bp["area_m2"]),
                "bottom_m": float(bp.get("bed", -3.0)),
                "lon": clon,
                "lat": clat,
            }
            if pts:
                p_entry["points"] = pts
            pools_geo.append(p_entry)
            links_geo.append({"pool": pid, "node": j_id})
        out_geo["pools"] = pools_geo
        out_geo["links"] = links_geo
    return out_geo, ids


def _on_grid(times, target, values):
    """Sample a time-first array between adjacent solver records, never outside them."""
    if not len(target) or times[0] > target[0] or times[-1] < target[-1]:
        raise ValueError("solver records do not bracket the publication clock")
    right = np.searchsorted(times, target)
    left = np.where(times[right] == target, right, right - 1)
    w = (target - times[left]) / np.maximum(times[right] - times[left], 1)
    w = w.reshape((-1,) + (1,) * (values.ndim - 1))
    return values[left] * (1 - w) + values[right] * w


def _publish_grid(out, target):
    """Move continuous network fields to the public clock together.

    For example, seven 120-second steps are 14 minutes. A 15-minute
    header on those records would accumulate over 90 minutes of drift
    each day. Preserve the native solve and sample at UTC quarter hours.
    """
    times = out["times"]
    for name, item in out.items():
        if name in ("stations", "stations_c", "intakes_c"):
            out[name] = {k: _on_grid(times, target, v) for k, v in item.items()}
        elif name != "times" and isinstance(item, np.ndarray):
            out[name] = _on_grid(times, target, item)
    out["times"] = target


def run(region_dir: Path, store: Store, out_root: Path, keep: int = 3) -> Path:
    import fdmr_py

    region = load_region(region_dir)
    r = network_reach(region)
    if r is None:
        raise ValueError("no reach in region.toml names a network file")
    reach, name = r["id"], r["network"]
    cfg, built = open_network.load(region_dir, name)
    dt = int(cfg["network"]["dt_s"])
    sea = next(j["stage"] for j in cfg["junctions"] if "stage" in j)
    latest = store.latest(sea["source"], sea["site"], "water_level")
    if latest is None:
        raise ValueError(f"no level at {sea['site']} in the store")
    now = latest[0] // STEP_S * STEP_S
    stages = [j["stage"] for j in cfg["junctions"] if "stage" in j]
    end, inputs, notes = tidal_window.plan(
        stages, store_series(store), now, harmonic=r.get("extend_tide", False),
    )
    start = (now - DAYS_BACK * DAY) // DAY * DAY
    salt = cfg.get("salt")
    spin = SALT_SPIN_UP_S if salt else open_network.SPIN_UP_S
    t0 = start - spin
    # A store younger than the run: start at its first readings, the published window shortened to match.
    first = first_reading(cfg, store, t0)
    if first > t0:
        t0 = -(-first // DAY) * DAY
        start = t0 + spin
        if start >= now:
            raise ValueError(f"the store's readings begin {(now - first) / DAY:.1f} days before now: too few to settle a run")
    if not 0 < dt <= STEP_S:
        raise ValueError("network dt must be positive and no longer than a publication step")
    steps = (end - t0 + dt - 1) // dt  # bracket the final quarter hour
    every = STEP_S // dt if STEP_S % dt == 0 else 1
    series = inputs
    clock = time.monotonic()
    d = open_network.drive(region_dir, name, series, t0, steps, now=now)
    out = open_network.simulate(d, every=every, salt=salt, series=series, channels=True)
    if STEP_S % dt:
        _publish_grid(out, np.arange(t0 + STEP_S, end + 1, STEP_S))
    d.notes.extend(notes)
    seconds = time.monotonic() - clock

    t = out["times"]
    keep_rec = t > start
    if not keep_rec.any():
        raise ValueError("the run published no steps")
    level_ch, area_ch, q_ch = out["ch_level"], out["ch_area"], out["end_q"]
    built = open_network.sections_at(built, t0)
    geo, ids = geometry(reach, cfg, built, np.nanmean(level_ch[keep_rec], axis=0), region_dir=region_dir)
    bed_ch = np.array([np.mean([s["z"][0] for s in c["sections"]]) for c in built["channels"]])
    depth_ch = np.clip(level_ch - bed_ch[None, :], 0.0, None)
    sal_ch = salinity_from_chloride(out["ch_conc"]) if salt else None

    # Append any regulated interior gate-passage elements so `n == len(geo["elements"])` matches `.fdf` and `.quality.fdf`
    passage_gates = _interior_passage_gates(cfg, built)
    if passage_gates:
        j_idx_map = {j["id"]: idx for idx, j in enumerate(cfg["junctions"])}
        gq_all = out.get("gate_q", np.zeros((len(t), len(cfg.get("gates", [])))))
        g_q_list, g_lvl_list, g_area_list, g_dep_list, g_sal_list = [], [], [], [], []
        ch_by_node: dict[str, int] = {}
        for ci, c in enumerate(built["channels"]):
            ch_by_node.setdefault(c["from"], ci)
            ch_by_node.setdefault(c["to"], ci)
        for g_idx, g in passage_gates:
            gq = gq_all[:, g_idx]
            g_q_list.append(np.stack([gq, gq], axis=-1)[:, None, :])
            gl = 0.5 * (out["node_z"][:, j_idx_map[g["from"]]] + out["node_z"][:, j_idx_map[g["to"]]])
            sill = float(g.get("sill", -3.5))
            gd = np.maximum(0.25, gl - sill)
            ga = gd * max(float(g.get("width_m", 20.0)), 2.0)
            g_lvl_list.append(gl[:, None])
            g_dep_list.append(gd[:, None])
            g_area_list.append(ga[:, None])
            if sal_ch is not None:
                c_up = ch_by_node.get(g["from"], 0)
                c_dn = ch_by_node.get(g["to"], c_up)
                gs = np.where(gq >= 0.0, sal_ch[:, c_up], sal_ch[:, c_dn])
                g_sal_list.append(gs[:, None])
        q = np.concatenate([q_ch, *g_q_list], axis=1)
        level = np.concatenate([level_ch, *g_lvl_list], axis=1)
        area = np.concatenate([area_ch, *g_area_list], axis=1)
        depth = np.concatenate([depth_ch, *g_dep_list], axis=1)
        sal = np.concatenate([sal_ch, *g_sal_list], axis=1) if sal_ch is not None else None
    else:
        q, level, area, depth, sal = q_ch, level_ch, area_ch, depth_ch, sal_ch

    node_order = [nd["id"] for nd in geo["nodes"]]
    col = {i: k for k, i in enumerate(node_order)}
    n_pools = len(geo.get("pools", []))
    inflow_steps = np.zeros((d.run.steps, len(node_order) + n_pools))
    for nd, s in d.run.inflow:
        j = cfg["junctions"][nd]["id"]
        if ids[j] in col:
            inflow_steps[:, col[ids[j]]] += np.asarray(s)
    if STEP_S % dt:
        inflow = _on_grid(t0 + np.arange(1, steps + 1) * dt, t, inflow_steps)
    else:
        inflow = inflow_steps[every - 1::every]

    stamp = writer.utc(now, "%Y%m%dT%H%MZ")
    pub = Path(out_root) / stamp
    if pub.exists():
        shutil.rmtree(pub)  # never rewrite a published file in place (hard links)
    (pub / "geometry").mkdir(parents=True)
    (pub / reach).mkdir()
    (pub / "geometry" / f"{reach}.json").write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")
    n = len(geo["elements"])
    # Keep the same precision if the stratification pass re-opens the daily file.
    # A changing partial-day range must not rescale earlier readings.
    salinity_f32 = True
    days = []
    for d0 in range(start, end + 1, DAY):
        k = np.where((t >= d0) & (t < d0 + DAY) & keep_rec)[0]
        if not len(k):
            continue
        a, steps_d = int(t[k[0]]), len(k)
        day = time.strftime("%Y-%m-%d", time.gmtime(d0))
        fdmr_py.write_field_file(str(pub / reach / f"{day}.fdf"), reach, 1, n, 1, steps_d, a, STEP_S, [
            ("flow_up", "m3/s", False, q[k, :, 0].ravel().tolist()),
            ("flow_down", "m3/s", False, q[k, :, 1].ravel().tolist()),
            ("area", "m2", False, area[k].ravel().tolist()),
            ("level", "m", False, level[k].ravel().tolist()),
        ])
        qf = [("depth", "m", False, depth[k].ravel().tolist())]
        if sal is not None:
            qf.insert(0, ("salinity", "psu", not salinity_f32, sal[k].ravel().tolist()))
        fdmr_py.write_field_file(str(pub / reach / f"{day}.quality.fdf"), f"{reach}:quality", 1, n, 1, steps_d, a, STEP_S, qf)
        m_nodes = len(node_order)
        m_tot = m_nodes + n_pools
        vol_mat = np.full((steps_d, m_tot), np.nan)
        if n_pools and "pool_vol" in out:
            vol_mat[:, m_nodes:] = np.maximum(0.0, out["pool_vol"][k])
        fdmr_py.write_field_file(str(pub / reach / f"{day}.nodes.fdf"), f"{reach}:nodes", 1, m_tot, 1, steps_d, a, STEP_S, [
            ("inflow", "m3/s", True, inflow[k].ravel().tolist()),
            ("export", "m3/s", True, np.zeros((steps_d, m_tot)).ravel().tolist()),
            ("withdrawal", "m3/s", True, np.zeros((steps_d, m_tot)).ravel().tolist()),
            ("volume", "m3", True, vol_mat.ravel().tolist()),
        ])
        if n_pools and "pool_q" in out:
            # `.links.fdf` convention: positive from pool TO junction (`-pool_q`, where `pool_q` is flow INTO pool)
            link_q = (-out["pool_q"][k]).ravel().tolist()
            fdmr_py.write_field_file(str(pub / reach / f"{day}.links.fdf"), f"{reach}:links", 1, n_pools, 1, steps_d, a, STEP_S, [
                ("flow", "m3/s", False, link_q),
            ])
        days.append(day)
    # Where the depth-averaged network's well-mixed assumption breaks (#181): Ri_E, and salt reaching a seam.
    vertical = None
    if sal is not None:
        from fdmr_plugins import carve, stratification

        try:  # a check of the published water: its failure never stops the network being published
            block = carve.block_of_reach(region_dir, reach) or reach
            node_ids = {str(nd["id"]): nd["id"] for nd in geo["nodes"]} | {j: i for j, i in ids.items()}
            els = geo["elements"]
            ri, vertical = stratification.check(
                t[keep_rec], q[keep_rec].mean(axis=2), area[keep_rec], [e["width_m"] for e in els], sal[keep_rec],
                [e["name"] for e in els], [e["up"] for e in els], [e["down"] for e in els], [e["end_m"] for e in els],
                stratification.seams(region_dir, block), node_ids, stratification.vertical_of(region_dir, block))
            stratification.add_to_days(pub, reach, days, ri, t[keep_rec], salinity_f32=salinity_f32, depth_f32=True)
        except Exception as e:  # noqa: BLE001
            print(f"vertical checks (#181) FAILED: {type(e).__name__}: {e}", flush=True)
            vertical = None
    solid, floor = writer.certainty_for(region.reaches, reach)
    n_steps = (end - start) // STEP_S
    entry = {
        "id": reach, "kind": r["kind"], "dims": 1, "network": True, "elements": n, "layers": 1,
        "fields": ["flow_up", "flow_down", "area", "level"],
        "quality_fields": (["salinity"] + (["ri_e"] if vertical else []) if sal is not None else []) + ["depth"], "bed_fields": ["depth"],
        "time": {"start": writer.utc(start), "step_s": STEP_S, "days": days},
        "now": writer.utc(now),
        "certainty": [round(fdmr_py.certainty_at((i + 1) * STEP_S + start - now, solid, end - now, floor), 4)
                      for i in range(n_steps)],
        "flow_source": f"our solver on the {name} network built from open data (fdmr_plugins.open_network)",
        "assumptions": [{"input": f"the {name} network's forcing", "how": note} for note in d.notes],
        "station_checks": station_checks(cfg, store, out, now),
        **({"intakes": intakes(cfg, out, now)} if "intakes_c" in out and cfg.get("intakes") else {}),
        **({"vertical_checks": vertical} if vertical else {}),
        "run": {"seconds": round(seconds, 1), "steps": int(steps), "dt_s": dt, "from": writer.utc(t0),
                "barrier_closings": {g.id: getattr(g.rule, "closings", 0) for g in d.gates if hasattr(g.rule, "closings")}},
    }
    # Station verification is optional. A bad locator must not block the map.
    if (region_dir / "tidal_scores.toml").is_file():
        from . import tidal_scores, tidal_stations

        try:
            points = [g for g in tidal_scores.gauges_for(region_dir) if g.section is not None]
            tidal_stations.write(pub, entry, points, built["channels"], d.stations, built["datum"], out, now)
        except (ValueError, OSError, KeyError, IndexError, TypeError) as exc:
            print(f"Station levels unavailable: {exc}", flush=True)
    if "gauge_forecast" in cfg:
        from .gauge_forecast import build

        forecast = build(store, cfg["gauge_forecast"], int(time.time()) // 60 * 60)
        if forecast:
            entry["gauge_forecast"] = forecast
    # The residence and exposure times by tide (#197), as the Delta's publish carries them.
    from .network_timescales import carry

    carry(Path(out_root), pub / reach, entry)
    (pub / "reach.json").write_text(json.dumps(entry, separators=(",", ":")), encoding="utf-8")
    writer.swap_link(Path(out_root), stamp)
    writer.prune_folders(Path(out_root), keep, stamp)
    return pub


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("store")
    ap.add_argument("out")
    ap.add_argument("--keep", type=int, default=3)
    args = ap.parse_args(argv)
    if network_reach(load_region(args.region)) is None:
        print("no network reach in this region")
        return 0
    Path(args.out).mkdir(parents=True, exist_ok=True)
    pub = run(Path(args.region), Store(args.store), Path(args.out), args.keep)
    entry = json.loads((pub / "reach.json").read_text(encoding="utf-8"))
    print(f"published {pub}: {len(entry['time']['days'])} days, solver {entry['run']['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
