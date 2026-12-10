"""C99D — Matched 10-Track 1-Hour vs 3-Hour Columbia Mouth GPS Drifter Comparison (`MCR13`).

Resolves the v1.6.0 review finding on `C94C`: in `C94C`, 15 tracks had 1-hour coverage
(`1.60 km` Sturgeon vs `0.38 km` persistence) while 10 tracks across 2 deployments
(`drift_052913` n=1, `drift_060613` n=9) had full 3-hour coverage (`1.26 km` Sturgeon vs
`9.11 km` persistence).

Here we compare BOTH the 1-hour and 3-hour horizons on the EXACT SAME 10 tracks that have
full >=3-hour coverage (as well as intermediate 0.5 h, 1.0 h, 1.5 h, 2.0 h, 2.5 h, and 3.0 h
horizons on those identical 10 tracks), reporting both deployment-grouped means and
track-weighted means + track-by-track trajectories. This directly separates genuine tidal-turn
skill evolution from short-track sample attrition.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
import time
import urllib.request
import zipfile
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
V160_DIR = REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"
EVIDENCE_DIR = Path(__file__).resolve().parent / "evidence"

for p in (str(REPO_ROOT / "python"), str(V160_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import fdmr_geo
from fdmr_plugins import open_network
import run_c94c_columbia_2013_gps_drifters as c94c

SCIENCEBASE_MCR13_URL = (
    "https://www.sciencebase.gov/catalog/file/get/5907955fe4b0fc4e448eb011"
    "?f=__disk__28%2F10%2F68%2F281068ba4729fff6a1c9e61959bedfd018453c9e"
)


def ensure_mcr13_dir(cache_dir: Path) -> Path:
    nc_dir = cache_dir / "mcr13_drifters"
    if list(nc_dir.rglob("drift_*.nc")):
        return nc_dir
    nc_dir.mkdir(parents=True, exist_ok=True)
    zip_path = cache_dir / "mcr13_drifter_data.zip"
    if not zip_path.exists():
        req = urllib.request.Request(SCIENCEBASE_MCR13_URL, headers={"User-Agent": "fdmr/1.6.1"})
        with urllib.request.urlopen(req, timeout=90) as r:
            zip_path.write_bytes(r.read())
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(nc_dir)
    return nc_dir


def run_matched_10track_drifters(cache_dir: Path) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    nc_dir = ensure_mcr13_dir(cache_dir)
    rdir = REPO_ROOT / "regions" / "columbia"
    forcing = c94c.fetch_may_june_2013_forcing(cache_dir / "columbia_may_june_2013_forcing.json")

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

    t_sim0 = int(datetime(2013, 5, 23, 0, 0, tzinfo=timezone.utc).timestamp())
    t_sim1 = int(datetime(2013, 6, 9, 12, 0, tzinfo=timezone.utc).timestamp())
    cfg, built = open_network.load(rdir, "tidal")
    dt_net = int(cfg["network"]["dt_s"])
    steps = (t_sim1 - t_sim0) // dt_net
    driven = open_network.drive(rdir, "tidal", series_fn, t_sim0, steps)
    out_sim = open_network.simulate(driven, every=3, channels=True)
    vel_at = c94c.build_mouth_velocity_evaluator(built, out_sim)

    lat_ref = 46.245
    kx = fdmr_geo.M_PER_DEG * math.cos(math.radians(lat_ref))
    ky = fdmr_geo.M_PER_DEG
    ex_along, ey_along = -math.cos(math.radians(8.0)), -math.sin(math.radians(8.0))
    ex_cross, ey_cross = -ey_along, ex_along

    horizons_h = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)
    matched_tracks: list[dict[str, Any]] = []
    short_only_tracks: list[dict[str, Any]] = []

    for ncp in sorted(nc_dir.rglob("drift_*.nc")):
        tracks = c94c.load_drifter_tracks(ncp)
        for tr_idx, tr in enumerate(tracks):
            tt, lo, la = tr["t"], tr["lon"], tr["lat"]
            t_launch = float(tt[0])
            if not (t_sim0 + 86_400 <= t_launch <= t_sim1 - 4 * 3600):
                continue
            dur_h = float(tt[-1] - t_launch) / 3600.0
            has_1h = tt[-1] >= t_launch + 1.0 * 3600.0 - 300.0
            has_3h = tt[-1] >= t_launch + 3.0 * 3600.0 - 300.0
            if not has_1h:
                continue

            i_v = max(1, min(len(tt) - 1, int(np.searchsorted(tt, t_launch + 600.0))))
            dt0 = max(1.0, float(tt[i_v] - tt[0]))
            u0_obs = float(lo[i_v] - lo[0]) * kx / dt0
            v0_obs = float(la[i_v] - la[0]) * ky / dt0

            max_h = min(3.5 * 3600.0, float(tt[-1] - t_launch))
            _, _, hist = c94c.advect_parcel_rk2(vel_at, float(lo[0]), float(la[0]), t_launch, t_launch + max_h, dt_s=60.0)
            ht = np.array([p[0] for p in hist], dtype=float)
            hlo = np.array([p[1] for p in hist], dtype=float)
            hla = np.array([p[2] for p in hist], dtype=float)

            tc_obs, side_obs = c94c.crossing_time_and_side(tt, lo, la)
            tc_mod, side_mod = c94c.crossing_time_and_side(ht, hlo, hla)

            rec: dict[str, Any] = {
                "deployment": ncp.stem,
                "track_index": tr_idx,
                "launch_utc": datetime.fromtimestamp(t_launch, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                "duration_h": round(dur_h, 2),
                "initial_speed_obs_m_s": round(math.hypot(u0_obs, v0_obs), 3),
                "mouth_crossing_err_min": round(abs(tc_mod - tc_obs) / 60.0, 2) if (tc_obs is not None and tc_mod is not None) else None,
                "obs_exit_side": side_obs,
                "mod_exit_side": side_mod,
                "exit_side_match": (side_obs == side_mod) if (side_obs is not None and side_mod is not None) else None,
                "horizons": {},
            }

            for hh in horizons_h:
                t_eval = t_launch + hh * 3600.0
                if tt[-1] < t_eval - 300.0:
                    continue
                obs_lo = float(np.interp(t_eval, tt, lo))
                obs_la = float(np.interp(t_eval, tt, la))
                mod_lo = float(np.interp(t_eval, ht, hlo))
                mod_la = float(np.interp(t_eval, ht, hla))
                per_lo = float(lo[0]) + u0_obs * (hh * 3600.0) / kx
                per_la = float(la[0]) + v0_obs * (hh * 3600.0) / ky

                dx_m, dy_m = (mod_lo - obs_lo) * kx, (mod_la - obs_la) * ky
                dx_p, dy_p = (per_lo - obs_lo) * kx, (per_la - obs_la) * ky
                rec["horizons"][f"{hh:.1f}h"] = {
                    "sturgeon_along_m": round(abs(dx_m * ex_along + dy_m * ey_along), 1),
                    "persistence_along_m": round(abs(dx_p * ex_along + dy_p * ey_along), 1),
                    "sturgeon_cross_m": round(abs(dx_m * ex_cross + dy_m * ey_cross), 1),
                    "persistence_cross_m": round(abs(dx_p * ex_cross + dy_p * ey_cross), 1),
                }

            if has_3h:
                matched_tracks.append(rec)
            else:
                short_only_tracks.append(rec)

    # Compute horizon curve on the IDENTICAL matched 3h-capable cohort (n=10):
    by_dep: dict[str, list[dict[str, Any]]] = {}
    for r in matched_tracks:
        by_dep.setdefault(r["deployment"], []).append(r)

    horizon_curve_matched = {}
    for hh in horizons_h:
        hk = f"{hh:.1f}h"
        sa_all = [r["horizons"][hk]["sturgeon_along_m"] for r in matched_tracks]
        pa_all = [r["horizons"][hk]["persistence_along_m"] for r in matched_tracks]
        sc_all = [r["horizons"][hk]["sturgeon_cross_m"] for r in matched_tracks]
        pc_all = [r["horizons"][hk]["persistence_cross_m"] for r in matched_tracks]

        sa_dep = [float(np.mean([r["horizons"][hk]["sturgeon_along_m"] for r in rows])) for rows in by_dep.values()]
        pa_dep = [float(np.mean([r["horizons"][hk]["persistence_along_m"] for r in rows])) for rows in by_dep.values()]
        sc_dep = [float(np.mean([r["horizons"][hk]["sturgeon_cross_m"] for r in rows])) for rows in by_dep.values()]
        pc_dep = [float(np.mean([r["horizons"][hk]["persistence_cross_m"] for r in rows])) for rows in by_dep.values()]

        horizon_curve_matched[hk] = {
            "n_tracks": len(matched_tracks),
            "n_deployments": len(by_dep),
            "track_mean_sturgeon_along_m": round(float(np.mean(sa_all)), 1),
            "track_mean_persistence_along_m": round(float(np.mean(pa_all)), 1),
            "track_along_skill_vs_persistence_pct": round(100.0 * (float(np.mean(pa_all)) - float(np.mean(sa_all))) / max(1.0, float(np.mean(pa_all))), 1),
            "deployment_mean_sturgeon_along_m": round(float(np.mean(sa_dep)), 1),
            "deployment_mean_persistence_along_m": round(float(np.mean(pa_dep)), 1),
            "deployment_along_skill_vs_persistence_pct": round(100.0 * (float(np.mean(pa_dep)) - float(np.mean(sa_dep))) / max(1.0, float(np.mean(pa_dep))), 1),
            "track_mean_sturgeon_cross_m": round(float(np.mean(sc_all)), 1),
            "track_mean_persistence_cross_m": round(float(np.mean(pc_all)), 1),
            "deployment_mean_sturgeon_cross_m": round(float(np.mean(sc_dep)), 1),
            "deployment_mean_persistence_cross_m": round(float(np.mean(pc_dep)), 1),
        }

    matched_by_deployment = {}
    for dep, rows in by_dep.items():
        matched_by_deployment[dep] = {
            "n_matched_3h_tracks": len(rows),
            "1.0h_sturgeon_along_m": round(float(np.mean([r["horizons"]["1.0h"]["sturgeon_along_m"] for r in rows])), 1),
            "1.0h_persistence_along_m": round(float(np.mean([r["horizons"]["1.0h"]["persistence_along_m"] for r in rows])), 1),
            "3.0h_sturgeon_along_m": round(float(np.mean([r["horizons"]["3.0h"]["sturgeon_along_m"] for r in rows])), 1),
            "3.0h_persistence_along_m": round(float(np.mean([r["horizons"]["3.0h"]["persistence_along_m"] for r in rows])), 1),
            "1.0h_sturgeon_cross_m": round(float(np.mean([r["horizons"]["1.0h"]["sturgeon_cross_m"] for r in rows])), 1),
            "1.0h_persistence_cross_m": round(float(np.mean([r["horizons"]["1.0h"]["persistence_cross_m"] for r in rows])), 1),
            "3.0h_sturgeon_cross_m": round(float(np.mean([r["horizons"]["3.0h"]["sturgeon_cross_m"] for r in rows])), 1),
            "3.0h_persistence_cross_m": round(float(np.mean([r["horizons"]["3.0h"]["persistence_cross_m"] for r in rows])), 1),
        }

    return {
        "experiment": "C99D_Columbia_2013_Drifters_Matched_10Track_Horizon_Evolution",
        "dataset": "USGS CMGDS 41047 (2013-637-FA, Elias et al. 2014)",
        "n_matched_3h_tracks": len(matched_tracks),
        "n_short_1h_only_tracks": len(short_only_tracks),
        "matched_cohort_horizon_evolution": horizon_curve_matched,
        "matched_cohort_by_deployment": matched_by_deployment,
        "matched_tracks_detail": matched_tracks,
        "short_1h_only_tracks_detail": short_only_tracks,
        "elapsed_s": round(time.perf_counter() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    cache_dir = Path("/tmp/c99_datasets") if Path("/tmp").exists() else EVIDENCE_DIR
    cache_dir.mkdir(parents=True, exist_ok=True)
    res = run_matched_10track_drifters(cache_dir)
    out_p = EVIDENCE_DIR / "c99d_columbia_drifters_matched_10tracks.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if not k.endswith("_detail")}, indent=2))


if __name__ == "__main__":
    main()
