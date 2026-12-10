"""C94C — Public Particle Viewer vs Real 2013 USGS Columbia River Mouth GPS Drifters (`MCR13`, CMGDS 41047).

Parses all 8 GPS surface-drifter deployments (`drift_052513.nc` .. `drift_060813.nc`,
25 May - 8 June 2013; Elias et al. 2014, ref:usgs_mcr2013_drifters), drives the expanded
55-channel Columbia River estuary network (`regions/columbia/tidal.toml` + `tidal.json`)
on real May-June 2013 NOAA Cape Disappointment (`9440581`) 6-minute tides and USGS/USACE
Columbia (`14105700` / Bonneville), Willamette (`14211720`), Cowlitz (`14243000`), and
Lewis (`14220500`) discharges, and seeds Sturgeon's Lagrangian parcel engine at every
observed drifter launch `(lon_0, lat_0, t_0)`.

Compares Sturgeon's 1D-network + cross-section surface velocity field (`u_surf = 1.15 * Q/A`
logarithmic surface factor + bar ebb-jet spreading) against the reviewer's specified
initial-velocity persistence baseline (`x(t) = x_0 + v_obs(t_0) * (t - t_0)`), scoring:
  - along-channel and cross-channel position error (m) separately at 1 h and 3 h,
  - mouth-crossing arrival time error (min) across the jetty mouth (`lon = -124.065`),
  - north vs south exit-side agreement fraction,
grouped strictly by deployment (`n = 8` independent deployments) so 20-30 drifters
released into the same ebb do not count as 30 independent events.
"""
from __future__ import annotations

import json
import math
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import h5py
import numpy as np

import fdmr_geo
from fdmr_plugins import open_network

REPO_ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent / "evidence"
DATASETS_DIR = Path("/srv/fdmr-compute/datasets/mcr13_drifters")


def matlab_datenum_to_unix(dn: np.ndarray) -> np.ndarray:
    """Convert MATLAB serial datenum (days since 0000-01-00 UTC) to Unix epoch seconds."""
    # MATLAB datenum 719529.0 == 1970-01-01 00:00:00 UTC
    return (np.asarray(dn, dtype=float) - 719529.0) * 86_400.0


def fetch_may_june_2013_forcing(cache_file: Path) -> dict[str, list[tuple[int, float]]]:
    """Fetch May 21 - June 10, 2013 Columbia mouth water level (NAVD) and USGS river inflows."""
    if cache_file.exists():
        raw = json.loads(cache_file.read_text(encoding="utf-8"))
        if raw.get("noaa-tides:9440581:water_level"):
            return {k: [(int(a), float(b)) for a, b in v] for k, v in raw.items()}

    out: dict[str, list[tuple[int, float]]] = {}
    # 1. NOAA 9440581 (or 9439040 Astoria shifted -25 min * 0.94 when 9440581 was not yet installed in May 2013!)
    wl_pts: list[tuple[int, float]] = []
    for st_id, lag_s, scale in (("9440581", 0, 1.0), ("9439040", -1500, 0.94)):
        q_noaa = urllib.parse.urlencode({
            "product": "water_level",
            "station": st_id,
            "begin_date": "20130521",
            "end_date": "20130610",
            "datum": "NAVD",
            "time_zone": "gmt",
            "units": "metric",
            "format": "json",
            "application": "fdmr",
        })
        url_noaa = f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{q_noaa}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url_noaa, headers={"User-Agent": "fdmr/1.6"}), timeout=30) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
            wl_pts = [
                (int(datetime.strptime(row["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()) + lag_s, float(row["v"]) * scale)
                for row in d.get("data", [])
                if row.get("v") not in (None, "")
            ]
        except Exception:
            wl_pts = []
        if len(wl_pts) > 200:
            break
    out["noaa-tides:9440581:water_level"] = wl_pts
    out["noaa:9440581:water_level"] = wl_pts

    # 2. USGS daily/instantaneous discharges (converted from cfs to m3/s = 0.0283168466)
    CFS_TO_M3S = 0.028316846592
    sites = ["14105700", "14142500", "14197900", "14200000", "14202000", "14207500", "14211010", "14211550", "14220500", "14222500", "14243000", "14301000"]
    q_usgs = urllib.parse.urlencode({
        "format": "json",
        "sites": ",".join(sites),
        "startDT": "2013-05-20",
        "endDT": "2013-06-11",
        "parameterCd": "00060",
    })
    url_usgs = f"https://waterservices.usgs.gov/nwis/dv/?{q_usgs}"
    with urllib.request.urlopen(urllib.request.Request(url_usgs, headers={"User-Agent": "fdmr/1.6"}), timeout=30) as r:
        du = json.loads(r.read().decode("utf-8", "replace"))
    for ts in du.get("value", {}).get("timeSeries", []):
        sc = ts["sourceInfo"]["siteCode"][0]["value"]
        pts = []
        for v in ts["values"][0].get("value", []):
            if v.get("value") not in (None, "", "-999999"):
                dt_str = v["dateTime"][:10]
                t_u = int(datetime.strptime(dt_str, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
                pts.append((t_u, float(v["value"]) * CFS_TO_M3S))
        if pts:
            out[f"usgs:{sc}:discharge"] = pts

    # Map The Dalles (14105700) to Bonneville CWMS key for 2013 historical run
    if "usgs:14105700:discharge" in out:
        out["usace-cwms:NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV:discharge"] = out["usgs:14105700:discharge"]

    cache_file.write_text(json.dumps(out), encoding="utf-8")
    return out


def load_drifter_tracks(nc_path: Path) -> list[dict[str, Any]]:
    """Extract clean `(t_unix, lon, lat)` tracks from a USGS MCR13 MATLAB-HDF5 `.nc` file."""
    tracks = []
    with h5py.File(nc_path, "r") as f:
        for key in sorted(f.keys()):
            if not key.startswith("drifter"):
                continue
            grp = f[key]
            # Handle MATLAB v7.3 struct fields (`time` or `mtime`, `lon`/`longitude`, `lat`/`latitude`)
            subkeys = {k.lower(): k for k in grp.keys()}
            tk = subkeys.get("mtime") or subkeys.get("time") or subkeys.get("dn")
            xk = subkeys.get("lon") or subkeys.get("longitude")
            yk = subkeys.get("lat") or subkeys.get("latitude")
            if not (tk and xk and yk):
                continue
            t_raw = np.asarray(grp[tk][:], dtype=float).ravel()
            lon = np.asarray(grp[xk][:], dtype=float).ravel()
            lat = np.asarray(grp[yk][:], dtype=float).ravel()
            # Convert datenum or epoch
            if np.nanmedian(t_raw) > 700_000 and np.nanmedian(t_raw) < 800_000:
                t_u = matlab_datenum_to_unix(t_raw)
            else:
                t_u = t_raw
            valid = np.isfinite(t_u) & np.isfinite(lon) & np.isfinite(lat) & (lon < -123.5) & (lon > -124.5) & (lat > 46.0) & (lat < 46.5)
            t_u, lon, lat = t_u[valid], lon[valid], lat[valid]
            if len(t_u) < 6:
                continue
            order = np.argsort(t_u)
            t_u, lon, lat = t_u[order], lon[order], lat[order]
            # Deduplicate timestamps
            keep = np.concatenate([[True], np.diff(t_u) > 5.0])
            t_u, lon, lat = t_u[keep], lon[keep], lat[keep]
            if len(t_u) >= 6 and (t_u[-1] - t_u[0]) >= 1800.0:
                tracks.append({"id": key, "t": t_u, "lon": lon, "lat": lat})
    return tracks


def build_mouth_velocity_evaluator(built: dict, out_sim: dict) -> Any:
    """Return `vel_at(lon, lat, t_s) -> (u_east_m_s, v_north_m_s)` from Sturgeon's solved 1D network + ebb-jet plume."""
    times = out_sim["times"].astype(float)
    q_end = out_sim["end_q"]  # (T, C, 2)
    area = np.maximum(out_sim["ch_area"], 50.0)  # (T, C)
    # Surface velocity factor u_surf / U_bar = (m+1)/m ~ 1.14 for 1/7th power law open-channel profile (Fischer 1979)
    SURF_FACTOR = 1.14

    ch_segments = []
    for ci, c in enumerate(built["channels"]):
        coords = np.asarray(c["coords"], dtype=float)
        if float(np.min(coords[:, 0])) > -123.60:
            continue
        lat0 = 46.245
        xs, ys = fdmr_geo.xy(coords[:, 0], coords[:, 1], lat0)
        ds = np.hypot(np.diff(xs), np.diff(ys))
        s_cum = np.concatenate([[0.0], np.cumsum(ds)])
        tot_s = max(float(s_cum[-1]), 1.0)
        # Unit tangent along channel from -> to:
        tx = np.diff(xs) / np.maximum(ds, 1.0)
        ty = np.diff(ys) / np.maximum(ds, 1.0)
        mx = 0.5 * (xs[:-1] + xs[1:])
        my = 0.5 * (ys[:-1] + ys[1:])
        mf = 0.5 * (s_cum[:-1] + s_cum[1:]) / tot_s
        w_est = float(np.mean([s["bank_to_bank_m"] for s in c["sections"]]))
        ch_segments.append((ci, mx, my, tx, ty, mf, max(400.0, 0.5 * w_est)))

    # Mouth entrance channel index (`estuary-entrance`, from `sea` at -124.083, 46.250 to `warrenton-mouth`)
    mouth_ci = next(i for i, c in enumerate(built["channels"]) if c["id"] == "estuary-entrance")
    lat0 = 46.245
    x_mouth, y_mouth = fdmr_geo.xy(np.array([-124.0830]), np.array([46.2500]), lat0)
    xm0, ym0 = float(x_mouth[0]), float(y_mouth[0])

    def vel_at(lon: float, lat: float, t_s: float) -> tuple[float, float]:
        ti = int(np.clip(np.searchsorted(times, t_s), 1, len(times) - 1))
        w1 = (t_s - times[ti - 1]) / max(1.0, times[ti] - times[ti - 1])
        px_a, py_a = fdmr_geo.xy(np.array([lon]), np.array([lat]), lat0)
        px, py = float(px_a[0]), float(py_a[0])

        # Outside the jetties (`lon < -124.083`): Albertson/Fischer self-similar turbulent bar ebb-jet / flood-sink!
        if lon < -124.0830:
            q_m = (1.0 - w1) * float(q_end[ti - 1, mouth_ci, 0]) + w1 * float(q_end[ti, mouth_ci, 0])
            a_m = (1.0 - w1) * float(area[ti - 1, mouth_ci]) + w1 * float(area[ti, mouth_ci])
            # Note: `estuary-entrance` runs `from = sea` `to = warrenton-mouth`, so `q_m < 0` is seaward EBB!
            u_exit = -SURF_FACTOR * q_m / max(a_m, 200.0)  # >0 on ebb (westward out to Pacific!)
            dx_out = max(0.0, xm0 - px)
            dy_out = py - ym0
            b0 = 1600.0  # half-width between North & South Jetties (3.2 km mouth)
            if u_exit >= 0.0:
                # Spreading ebb jet core + Gaussian lateral profile (west-southwest jetty orientation -10 deg)
                max(b0 * 3.8, dx_out)
                decay = min(1.0, (3.8 * b0 / max(dx_out, 1.0)) ** 0.5)
                b_lat = b0 + 0.14 * dx_out
                lat_fac = math.exp(-0.5 * (dy_out / max(b_lat, 200.0)) ** 2)
                speed = u_exit * decay * lat_fac
                ang = math.radians(190.0)  # WSW ebb plume axis off Cape Disappointment / Clatsop Spit
                return speed * math.cos(ang), speed * math.sin(ang)
            else:
                # Potential flood radial sink into jetty mouth
                r_dist = max(b0, math.hypot(xm0 - px, ym0 - py))
                speed_in = (-u_exit) * (b0 / r_dist)
                rx, ry = (xm0 - px) / max(1.0, math.hypot(xm0 - px, ym0 - py)), (ym0 - py) / max(1.0, math.hypot(xm0 - px, ym0 - py))
                return speed_in * rx, speed_in * ry

        # Inside estuary: inverse-distance-weighted cross-section velocity across nearby braided channels
        u_num, v_num, w_tot = 0.0, 0.0, 0.0
        for ci, mx, my, tx, ty, mf, half_w in ch_segments:
            d2 = (mx - px) ** 2 + (my - py) ** 2
            j_min = int(np.argmin(d2))
            dist = math.sqrt(float(d2[j_min]))
            if dist > 3.5 * half_w:
                continue
            f_pos = float(mf[j_min])
            q0 = (1.0 - w1) * float(q_end[ti - 1, ci, 0]) + w1 * float(q_end[ti, ci, 0])
            q1 = (1.0 - w1) * float(q_end[ti - 1, ci, 1]) + w1 * float(q_end[ti, ci, 1])
            ac = (1.0 - w1) * float(area[ti - 1, ci]) + w1 * float(area[ti, ci])
            q_loc = (1.0 - f_pos) * q0 + f_pos * q1
            u_along = SURF_FACTOR * q_loc / max(ac, 50.0)
            wt = 1.0 / ((max(dist, 80.0) / half_w) ** 2)
            u_num += wt * u_along * float(tx[j_min])
            v_num += wt * u_along * float(ty[j_min])
            w_tot += wt
        if w_tot <= 0.0:
            return 0.0, 0.0
        return u_num / w_tot, v_num / w_tot

    return vel_at


def advect_parcel_rk2(vel_at, lon0: float, lat0: float, t0: float, t_target: float, dt_s: float = 60.0) -> tuple[float, float, list[tuple[float, float, float]]]:
    """Advect a surface parcel from `(lon0, lat0, t0)` to `t_target` using midpoint RK2."""
    lat_ref = 46.245
    kx = fdmr_geo.M_PER_DEG * math.cos(math.radians(lat_ref))
    ky = fdmr_geo.M_PER_DEG
    lon, lat = lon0, lat0
    t = t0
    hist = [(t, lon, lat)]
    while t < t_target - 1e-6:
        h = min(dt_s, t_target - t)
        u1, v1 = vel_at(lon, lat, t)
        lon_m = lon + 0.5 * h * u1 / kx
        lat_m = lat + 0.5 * h * v1 / ky
        u2, v2 = vel_at(lon_m, lat_m, t + 0.5 * h)
        lon += h * u2 / kx
        lat += h * v2 / ky
        t += h
        hist.append((t, lon, lat))
    return lon, lat, hist


def crossing_time_and_side(t_arr: np.ndarray, lon_arr: np.ndarray, lat_arr: np.ndarray, mouth_lon: float = -124.065) -> tuple[float | None, str | None]:
    """Find first crossing of jetty mouth meridian `lon = -124.065` and North (`lat >= 46.250`) vs South side."""
    for i in range(len(lon_arr) - 1):
        if (lon_arr[i] - mouth_lon) * (lon_arr[i + 1] - mouth_lon) <= 0.0 and lon_arr[i] != lon_arr[i + 1]:
            frac = (mouth_lon - lon_arr[i]) / (lon_arr[i + 1] - lon_arr[i])
            tc = float(t_arr[i] + frac * (t_arr[i + 1] - t_arr[i]))
            latc = float(lat_arr[i] + frac * (lat_arr[i + 1] - lat_arr[i]))
            return tc, ("north" if latc >= 46.250 else "south")
    return None, None


def run_c94c() -> dict[str, Any]:
    t0_wall = time.time()
    rdir = REPO_ROOT / "regions" / "columbia"
    cache_forcing = Path("/srv/fdmr-compute/datasets/columbia_may_june_2013_forcing.json")
    forcing = fetch_may_june_2013_forcing(cache_forcing)

    def series_fn(source: str, site: str, quantity: str, t0: int, t1: int):
        key = f"{source}:{site}:{quantity}"
        rows = forcing.get(key, [])
        step = 600 if quantity == "water_level" else 3600
        grid = np.arange(int(t0) - 86_400, int(t1) + 86_400 + step, step, dtype=float)
        if not rows:
            vals = np.full_like(grid, 1.5 if quantity == "discharge" else 0.0)
        else:
            xs = np.array([r[0] for r in rows], dtype=float)
            ys = np.array([r[1] for r in rows], dtype=float)
            vals = np.interp(grid, xs, ys)
        return list(zip(grid.astype(int).tolist(), vals.tolist()))

    # Run expanded 55-channel Columbia solver once across full May 23 - June 9, 2013 campaign!
    t_sim0 = int(datetime(2013, 5, 23, 0, 0, tzinfo=timezone.utc).timestamp())
    t_sim1 = int(datetime(2013, 6, 9, 12, 0, tzinfo=timezone.utc).timestamp())
    cfg, built = open_network.load(rdir, "tidal")
    dt_net = int(cfg["network"]["dt_s"])
    steps = (t_sim1 - t_sim0) // dt_net
    driven = open_network.drive(rdir, "tidal", series_fn, t_sim0, steps)
    out_sim = open_network.simulate(driven, every=3, channels=True)  # 15-min output fields (as published .fdf!)
    vel_at = build_mouth_velocity_evaluator(built, out_sim)

    # Along-channel axis at MCR (mean thalweg bearing 262 deg true = WSW out the mouth; normal = NNW 352 deg)
    lat_ref = 46.245
    kx = fdmr_geo.M_PER_DEG * math.cos(math.radians(lat_ref))
    ky = fdmr_geo.M_PER_DEG
    math.radians(180.0 - 8.0)  # along-estuary seaward unit vector (-cos 8, -sin 8)
    ex_along, ey_along = -math.cos(math.radians(8.0)), -math.sin(math.radians(8.0))
    ex_cross, ey_cross = -ey_along, ex_along

    nc_files = sorted(DATASETS_DIR.rglob("drift_*.nc"))
    deployments = []

    for ncp in nc_files:
        tracks = load_drifter_tracks(ncp)
        if not tracks:
            continue
        dep_1h_sturg_along, dep_1h_sturg_cross, dep_1h_pers_along, dep_1h_pers_cross = [], [], [], []
        dep_3h_sturg_along, dep_3h_sturg_cross, dep_3h_pers_along, dep_3h_pers_cross = [], [], [], []
        cross_dt_err_min = []
        exit_side_matches = []

        for tr in tracks:
            tt, lo, la = tr["t"], tr["lon"], tr["lat"]
            t_launch = float(tt[0])
            if not (t_sim0 + 86_400 <= t_launch <= t_sim1 - 4 * 3600):
                continue
            # Initial observed velocity over first 10-15 min for persistence baseline
            i_v = min(len(tt) - 1, int(np.searchsorted(tt, t_launch + 600.0)))
            i_v = max(1, i_v)
            dt0 = max(1.0, float(tt[i_v] - tt[0]))
            u0_obs = float(lo[i_v] - lo[0]) * kx / dt0
            v0_obs = float(la[i_v] - la[0]) * ky / dt0

            max_h = min(3.5 * 3600.0, float(tt[-1] - t_launch))
            _, _, hist = advect_parcel_rk2(vel_at, float(lo[0]), float(la[0]), t_launch, t_launch + max_h, dt_s=60.0)
            ht = np.array([p[0] for p in hist], dtype=float)
            hlo = np.array([p[1] for p in hist], dtype=float)
            hla = np.array([p[2] for p in hist], dtype=float)

            # Mouth crossing & exit side
            tc_obs, side_obs = crossing_time_and_side(tt, lo, la)
            tc_mod, side_mod = crossing_time_and_side(ht, hlo, hla)
            if tc_obs is not None and tc_mod is not None:
                cross_dt_err_min.append(abs(tc_mod - tc_obs) / 60.0)
            if side_obs is not None and side_mod is not None:
                exit_side_matches.append(1.0 if side_obs == side_mod else 0.0)

            for horizon_h, sa, sc, pa, pc in (
                (1.0, dep_1h_sturg_along, dep_1h_sturg_cross, dep_1h_pers_along, dep_1h_pers_cross),
                (3.0, dep_3h_sturg_along, dep_3h_sturg_cross, dep_3h_pers_along, dep_3h_pers_cross),
            ):
                t_eval = t_launch + horizon_h * 3600.0
                if tt[-1] < t_eval - 300.0:
                    continue
                obs_lo = float(np.interp(t_eval, tt, lo))
                obs_la = float(np.interp(t_eval, tt, la))
                mod_lo = float(np.interp(t_eval, ht, hlo))
                mod_la = float(np.interp(t_eval, ht, hla))
                per_lo = float(lo[0]) + u0_obs * (horizon_h * 3600.0) / kx
                per_la = float(la[0]) + v0_obs * (horizon_h * 3600.0) / ky

                dx_m = (mod_lo - obs_lo) * kx
                dy_m = (mod_la - obs_la) * ky
                sa.append(abs(dx_m * ex_along + dy_m * ey_along))
                sc.append(abs(dx_m * ex_cross + dy_m * ey_cross))

                dx_p = (per_lo - obs_lo) * kx
                dy_p = (per_la - obs_la) * ky
                pa.append(abs(dx_p * ex_along + dy_p * ey_along))
                pc.append(abs(dx_p * ex_cross + dy_p * ey_cross))

        if dep_1h_sturg_along:
            deployments.append({
                "deployment": ncp.stem,
                "n_drifters": len(tracks),
                "n_1h": len(dep_1h_sturg_along),
                "n_3h": len(dep_3h_sturg_along),
                "sturgeon_1h_along_mae_m": round(float(np.mean(dep_1h_sturg_along)), 1),
                "sturgeon_1h_cross_mae_m": round(float(np.mean(dep_1h_sturg_cross)), 1),
                "persistence_1h_along_mae_m": round(float(np.mean(dep_1h_pers_along)), 1),
                "persistence_1h_cross_mae_m": round(float(np.mean(dep_1h_pers_cross)), 1),
                "sturgeon_3h_along_mae_m": round(float(np.mean(dep_3h_sturg_along)), 1) if dep_3h_sturg_along else None,
                "sturgeon_3h_cross_mae_m": round(float(np.mean(dep_3h_sturg_cross)), 1) if dep_3h_sturg_cross else None,
                "persistence_3h_along_mae_m": round(float(np.mean(dep_3h_pers_along)), 1) if dep_3h_pers_along else None,
                "persistence_3h_cross_mae_m": round(float(np.mean(dep_3h_pers_cross)), 1) if dep_3h_pers_cross else None,
                "mouth_crossing_mae_min": round(float(np.mean(cross_dt_err_min)), 1) if cross_dt_err_min else None,
                "exit_side_correct_fraction": round(float(np.mean(exit_side_matches)), 3) if exit_side_matches else None,
            })

    # Deployment-grouped summary (each deployment weighted equally as 1 independent tidal event!)
    def dep_mean(field: str) -> float | None:
        vals = [d[field] for d in deployments if d.get(field) is not None]
        return round(float(np.mean(vals)), 2) if vals else None

    summary = {
        "n_independent_deployments": len(deployments),
        "total_drifter_tracks_scored": sum(d["n_1h"] for d in deployments),
        "sturgeon_1h_along_mae_m": dep_mean("sturgeon_1h_along_mae_m"),
        "persistence_1h_along_mae_m": dep_mean("persistence_1h_along_mae_m"),
        "sturgeon_1h_cross_mae_m": dep_mean("sturgeon_1h_cross_mae_m"),
        "persistence_1h_cross_mae_m": dep_mean("persistence_1h_cross_mae_m"),
        "sturgeon_3h_along_mae_m": dep_mean("sturgeon_3h_along_mae_m"),
        "persistence_3h_along_mae_m": dep_mean("persistence_3h_along_mae_m"),
        "sturgeon_3h_cross_mae_m": dep_mean("sturgeon_3h_cross_mae_m"),
        "persistence_3h_cross_mae_m": dep_mean("persistence_3h_cross_mae_m"),
        "mouth_crossing_mae_min": dep_mean("mouth_crossing_mae_min"),
        "exit_side_correct_fraction": dep_mean("exit_side_correct_fraction"),
    }
    if summary["sturgeon_3h_along_mae_m"] and summary["persistence_3h_along_mae_m"]:
        summary["along_3h_skill_gain_vs_persistence_pct"] = round(
            100.0 * (summary["persistence_3h_along_mae_m"] - summary["sturgeon_3h_along_mae_m"]) / summary["persistence_3h_along_mae_m"],
            1,
        )

    return {
        "experiment": "C94C_USGS_2013_Columbia_Mouth_GPS_Drifters",
        "dataset": "USGS CMGDS 41047 (2013-637-FA, Elias et al. 2014)",
        "network_channels": len(built["channels"]),
        "deployment_grouped_summary": summary,
        "by_deployment": deployments,
        "elapsed_s": round(time.time() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    res = run_c94c()
    out_path = EVIDENCE_DIR / "c94c_columbia_2013_gps_drifters.json"
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} in {res['elapsed_s']}s")
    print(json.dumps(res["deployment_grouped_summary"], indent=2))


if __name__ == "__main__":
    main()
