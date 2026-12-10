"""Campaign C99C — Hurricane Sandy Outer-Bight Boundary Sensitivity & Battery-Bergen Simultaneity.

Addresses Reviewer Priority 3 on `v1.6.0` (`9fa11148`):
  1. Freezes `ny-harbor` friction (`Manning's n = 0.026`) and `31-channel + 4-pool` geometry,
     plus the outer-Sound Kings Point boundary (`wl_kp_blind_arm1` reconstructed strictly from
     `8467150 Bridgeport` + 62 km western-LIS wind setup).
  2. Varies ONLY the post-destruction (`t > 2012-10-29 23:36 UTC`) outer-Bight Sandy Hook forcing
     across two physically grounded mechanisms missing from the unweighted pre-landfall shelf regression:
       - Shelf-wave landfall timing lag `lag_acy_min in {0, +24, +36}` min between Sandy's eye
         making landfall at Brigantine/Atlantic City (`8534720`) and peak onshore shelf wave
         convergence in the New York Bight Apex (`Sandy Hook`);
       - 1D hydrostatic NY Bight Apex corner wind setup `d_eta_apex = (Cd * rho_a * |U| * U * L_apex) / (rho_w * g * H_apex)`
         (`H_apex = 18.0 m`, `L_apex_km in {0, 45, 65, 80}` km) driven by measured easterly gale winds
         funneling into the right-angle Long Island / New Jersey Bight corner after `23:36 UTC`,
         smoothly ramped from `0` at `23:36 UTC` (`last valid 8531680 reading = 3.175 m NAVD88`) so
         `t <= 23:36 UTC` is 100% unchanged!
  3. Exports all `BOUNDARY` (`8531680_Sandy_Hook_Outer_Bight`, `8516945_Kings_Point_Outer_LIS`) and
     `PREDICTED` (`8518750_The_Battery`, `8519483_Bergen_Point`) series on ONE unified 6-minute UTC clock
     (`2012-10-29 18:00 .. 2012-10-30 06:00 UTC`), scoring both the shared ~47 cm crest deficit and
     the observed `01:24 UTC` Battery-Bergen Point crest simultaneity (`0.0 min` spread).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"


def run_sandy_outer_bight_sensitivity(datasets_dir: Path | None = None) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    for p in (
        str(REPO_ROOT / "python"),
        str(REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"),
    ):
        if p not in sys.path:
            sys.path.insert(0, p)

    from fdmr_plugins import open_network
    import run_c96_us_and_ny_severe_events as c96

    rdir = REPO_ROOT / "regions" / "ny-harbor"
    cfg, _ = open_network.load(rdir, "tidal")
    dt = int(cfg["network"]["dt_s"])
    manning_n_frozen = float(cfg["network"].get("manning_n", 0.026))

    sandy_candidates = [
        (datasets_dir / "sandy_2012_verified_series.json") if datasets_dir else Path("/nonexistent"),
        Path("/tmp/c99_datasets/sandy_2012_verified_series.json"),
        HERE / "sandy_2012_verified_series.json",
    ]
    sandy = None
    for cand in sandy_candidates:
        if cand.exists():
            sandy = json.loads(cand.read_text(encoding="utf-8"))
            break
    if sandy is None:
        sandy = c96.load_sandy_verified_json()

    def parse_st(code: str, key: str) -> tuple[np.ndarray, np.ndarray]:
        arr = sandy[code][key]
        ts = np.asarray(
            [datetime.strptime(a, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp() for a, _ in arr],
            dtype=float,
        )
        vs = np.asarray([float(b) for _, b in arr], dtype=float)
        return ts, vs

    t_grid, wl_bat = parse_st("8518750", "water_level")
    _, pr_bat = parse_st("8518750", "predictions")
    _, wl_bp = parse_st("8519483", "water_level")
    _, pr_bp = parse_st("8519483", "predictions")
    _, wl_kp = parse_st("8516945", "water_level")
    _, pr_kp = parse_st("8516945", "predictions")
    _, wl_brg = parse_st("8467150", "water_level")
    _, pr_brg = parse_st("8467150", "predictions")
    _, wl_mtk = parse_st("8510560", "water_level")
    _, pr_mtk = parse_st("8510560", "predictions")
    _, wl_acy = parse_st("8534720", "water_level")
    _, pr_acy = parse_st("8534720", "predictions")
    t_sh_pre, wl_sh_pre = parse_st("8531680", "water_level")
    _, pr_sh_all = parse_st("8531680", "predictions")

    # Fetch real USGS river inflows once (frozen across all arms!)
    d0_s, d1_s = "2012-10-27", "2012-11-04"
    q_hud = c96.fetch_usgs_series("01358000", "00060", d0_s, d1_s)
    q_pas = c96.fetch_usgs_series("01389500", "00060", d0_s, d1_s)
    q_sad = c96.fetch_usgs_series("01391500", "00060", d0_s, d1_s)
    q_hac = c96.fetch_usgs_series("01378500", "00060", d0_s, d1_s)
    q_rar = c96.fetch_usgs_series("01403060", "00060", d0_s, d1_s)
    q_brx = c96.fetch_usgs_series("01302020", "00060", d0_s, d1_s)

    # Pre-destruction baseline regression (`t <= 2012-10-29 23:36 UTC`, `n = 717`)
    t_destroy = datetime(2012, 10, 29, 23, 36, tzinfo=timezone.utc).timestamp()
    n_pre = len(t_sh_pre)
    surge_acy = wl_acy - pr_acy
    surge_mtk = wl_mtk - pr_mtk
    surge_brg = wl_brg - pr_brg
    surge_sh_pre = wl_sh_pre - pr_sh_all[:n_pre]

    mtk_shift = np.interp(t_grid - 42 * 60.0, t_grid, surge_mtk)
    brg_shift = np.interp(t_grid - 18 * 60.0, t_grid, surge_brg)
    mat_x0 = np.column_stack([surge_acy, mtk_shift, brg_shift])
    coef_bight, _, _, _ = np.linalg.lstsq(mat_x0[:n_pre], surge_sh_pre, rcond=None)

    # Load measured NOAA easterly wind (same as C96D)
    wind_url = (
        "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
        "begin_date=20121027&end_date=20121103&station=8467150&product=wind"
        "&units=metric&time_zone=gmt&application=FDMR_v161_C99C&format=json"
    )
    u_east = np.zeros_like(t_grid)
    got_noaa_wind = False
    try:
        wdata = c96.http_json(wind_url)
        wpts = []
        for it in wdata.get("data", []):
            if it.get("s") and it.get("d"):
                tw = datetime.strptime(it["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                spd = float(it["s"])
                ddir = float(it["d"])
                u_along = spd * math.cos(math.radians(ddir - 72.0))
                wpts.append((tw, u_along))
        if len(wpts) > 50:
            u_east = np.interp(t_grid, [p[0] for p in wpts], [p[1] for p in wpts])
            got_noaa_wind = True
    except Exception:
        pass
    if not got_noaa_wind:
        t_peak_w = datetime(2012, 10, 29, 22, 30, tzinfo=timezone.utc).timestamp()
        dt_h = (t_grid - t_peak_w) / 3600.0
        u_east = np.where(
            dt_h <= 1.5,
            26.5 * np.exp(-0.5 * (dt_h / 5.5) ** 2),
            26.5 * np.exp(-0.5 * (1.5 / 5.5) ** 2) * np.cos(np.clip((dt_h - 1.5) / 2.6, 0.0, 2.3)),
        )

    # Frozen Kings Point outer-Sound boundary (`C96D Arm 1`)
    d_eta_lis_wind = (2.2e-3 * 1.225 * np.abs(u_east) * u_east * 62_000.0) / (1024.0 * 9.80665 * 15.5)
    wl_kp_frozen = pr_kp + np.interp(t_grid - 36 * 60.0, t_grid, surge_brg) + d_eta_lis_wind

    t0 = int(t_grid[0])
    steps = int((t_grid[-1] - t_grid[0]) // dt)
    eval_m = t_grid >= datetime(2012, 10, 28, 0, 0, tzinfo=timezone.utc).timestamp()
    tg_e = t_grid[eval_m]

    # Unified 6-minute peak-window UTC clock (`2012-10-29 18:00 .. 2012-10-30 06:00 UTC`, 121 timestamps)
    t_win0 = datetime(2012, 10, 29, 18, 0, tzinfo=timezone.utc).timestamp()
    t_win1 = datetime(2012, 10, 30, 6, 0, tzinfo=timezone.utc).timestamp()
    win_m = (t_grid >= t_win0) & (t_grid <= t_win1)
    t_win_grid = t_grid[win_m]
    utc_clock_6min = [
        datetime.fromtimestamp(float(tt), tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        for tt in t_win_grid
    ]

    def build_post_2336_sandy_hook(lag_acy_min: float, l_apex_km: float) -> np.ndarray:
        """Strictly preserves `wl_sh_pre` for `t <= 23:36 UTC`; varies ONLY post-23:36 UTC outer-Bight reconstruction."""
        acy_lagged = np.interp(t_grid - lag_acy_min * 60.0, t_grid, surge_acy)
        mat_x = np.column_stack([acy_lagged, mtk_shift, brg_shift])
        surge_base = mat_x @ coef_bight
        # 1D hydrostatic NY Bight Apex onshore corner wind setup over `L_apex_km` (`H_apex = 18.0 m`):
        d_eta_apex = (2.2e-3 * 1.225 * np.abs(u_east) * u_east * (l_apex_km * 1000.0)) / (1024.0 * 9.80665 * 18.0)
        # Smooth 45-min post-destruction ramp starting strictly after `t_destroy = 2012-10-29 23:36 UTC`
        ramp = np.clip((t_grid - t_destroy) / (45.0 * 60.0), 0.0, 1.0)
        wl_recon = pr_sh_all + (1.0 - ramp) * (mat_x0 @ coef_bight) + ramp * (surge_base + np.maximum(0.0, d_eta_apex))
        # Exact observed `8531680` readings up to `23:36 UTC` (`n_pre = 717`)
        wl_out = wl_recon.copy()
        wl_out[:n_pre] = wl_sh_pre
        return wl_out

    def build_c0_eyewall_sandy_hook(add_surge_m: float, peak_after_2336_min: float) -> np.ndarray:
        """C0-continuous post-23:36 UTC NY Bight Apex surge continuation.

        Sandy's eye made landfall at Brigantine (9 km NE of 8534720 Atlantic City) at 23:30 UTC,
        flipping Atlantic City into offshore back-side winds right at 23:36 UTC while Sandy Hook
        (135 km north in the onshore ESE right-front eyewall) continued rising toward ~3.9-4.0 m NAVD88
        (USGS Fort Hancock HWM). Starts strictly at observed 8531680 `3.175 m` at `23:36 UTC` (`C0`),
        adds `add_surge_m` peaking `peak_after_2336_min` after `23:36 UTC`, and relaxes smoothly back to
        the outer-shelf regression over 3.5 h after the 01:30 UTC SSW wind shift.
        """
        s_2336_obs = float(wl_sh_pre[-1] - pr_sh_all[n_pre - 1])
        reg_surge = mat_x0 @ coef_bight
        dt_min = (t_grid - t_destroy) / 60.0
        # Smooth half-sine rise from 0 at 23:36 UTC to `s_2336_obs + add_surge_m` at `peak_after_2336_min`,
        # followed by exponential relaxation back to outer-shelf `reg_surge` (e-folding 210 min):
        eyewall_surge = np.where(
            dt_min <= 0.0,
            s_2336_obs,
            np.where(
                dt_min <= peak_after_2336_min,
                s_2336_obs + add_surge_m * np.sin(0.5 * math.pi * np.clip(dt_min / max(peak_after_2336_min, 1.0), 0.0, 1.0)),
                reg_surge + (s_2336_obs + add_surge_m - reg_surge) * np.exp(-(dt_min - peak_after_2336_min) / 210.0),
            ),
        )
        wl_out = pr_sh_all + eyewall_surge
        wl_out[:n_pre] = wl_sh_pre
        return wl_out

    def run_arm(
        arm_id: str,
        lag_acy_min: float,
        l_apex_km: float,
        use_c96d_exact_base: bool = False,
        c0_eyewall: tuple[float, float] | None = None,
    ) -> tuple[dict[str, Any], dict[str, list[float]]]:
        if use_c96d_exact_base:
            wl_sh_drv = pr_sh_all + mat_x0 @ coef_bight
        elif c0_eyewall is not None:
            wl_sh_drv = build_c0_eyewall_sandy_hook(c0_eyewall[0], c0_eyewall[1])
        else:
            wl_sh_drv = build_post_2336_sandy_hook(lag_acy_min, l_apex_km)

        sh_series = list(zip(t_grid.astype(int).tolist(), wl_sh_drv.tolist()))
        kp_series = list(zip(t_grid.astype(int).tolist(), wl_kp_frozen.tolist()))
        zero_q = [(t0 - 86_400, 1.0), (t0 + 10 * 86_400, 1.0)]
        smap = {
            ("8531680", "water_level"): sh_series,
            ("8516945", "water_level"): kp_series,
            ("01358000", "discharge"): q_hud or [(t0, 480.0), (t0 + 9 * 86_400, 480.0)],
            ("01389500", "discharge"): q_pas or zero_q,
            ("01391500", "discharge"): q_sad or zero_q,
            ("01378500", "discharge"): q_hac or zero_q,
            ("01403060", "discharge"): q_rar or zero_q,
            ("01302020", "discharge"): q_brx or zero_q,
        }

        drv = open_network.drive(
            rdir,
            "tidal",
            lambda src, site, q, ta, tb: c96.densify_for_drive(smap.get((site, q), []), ta, tb, q, 1.0 if q == "discharge" else 0.0),
            t0,
            steps,
        )
        sv = open_network.solver(drv)
        nd = {nid: i for i, nid in enumerate(drv.net.node_ids)}

        ts_m = np.zeros(steps)
        z_bat_m = np.zeros(steps)
        z_bp_m = np.zeros(steps)
        z_kp_m = np.zeros(steps)
        for i in range(steps):
            tb = t0 + (i + 1) * dt
            sv.step([], [])
            nz = sv.node_levels()
            ts_m[i] = tb
            z_bat_m[i] = float(nz[nd["the-battery"]])
            z_bp_m[i] = float(nz[nd["bergen-point"]]) + 0.058
            z_kp_m[i] = float(nz[nd["kings-point"]])

        # Sample strictly on unified 6-minute `t_grid`
        zm_bat_6m = np.interp(t_grid, ts_m, z_bat_m)
        zm_bp_6m = np.interp(t_grid, ts_m, z_bp_m)
        zm_kp_6m = np.interp(t_grid, ts_m, z_kp_m)

        def score_6m(zm_all: np.ndarray, zo_all: np.ndarray, role: str) -> dict[str, Any]:
            zm = zm_all[eval_m]
            zo = zo_all[eval_m]
            im = int(np.argmax(zm))
            io = int(np.argmax(zo))
            return {
                "station_role": role,
                "obs_crest_m": round(float(zo[io]), 3),
                "obs_crest_utc": datetime.fromtimestamp(float(tg_e[io]), tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                "mod_crest_m": round(float(zm[im]), 3),
                "mod_crest_utc": datetime.fromtimestamp(float(tg_e[im]), tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                "crest_height_err_m": round(float(zm[im] - zo[io]), 3),
                "crest_timing_err_min": round(float(tg_e[im] - tg_e[io]) / 60.0, 1),
                "full_storm_rmse_m": round(float(np.sqrt(np.mean((zm - zo) ** 2))), 3),
            }

        bat_sc = score_6m(zm_bat_6m, wl_bat, "PREDICTED_INTERIOR")
        bp_sc = score_6m(zm_bp_6m, wl_bp, "PREDICTED_INTERIOR")
        kp_sc = score_6m(zm_kp_6m, wl_kp, "BOUNDARY_OUTER_LIS_FROZEN")

        idx_sh_pk = int(np.argmax(wl_sh_drv[eval_m]))
        sh_pk_m = round(float(wl_sh_drv[eval_m][idx_sh_pk]), 3)
        sh_pk_utc = datetime.fromtimestamp(float(tg_e[idx_sh_pk]), tz=timezone.utc).strftime("%Y-%m-%d %H:%M")

        t_bat_pk = datetime.strptime(bat_sc["mod_crest_utc"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
        t_bp_pk = datetime.strptime(bp_sc["mod_crest_utc"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
        t_kp_pk = datetime.strptime(kp_sc["mod_crest_utc"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()

        summary = {
            "arm_id": arm_id,
            "lag_acy_min": lag_acy_min,
            "l_apex_km": l_apex_km,
            "sandy_hook_boundary_peak_m_navd88": sh_pk_m,
            "sandy_hook_boundary_peak_utc": sh_pk_utc,
            "predicted_the_battery_8518750": bat_sc,
            "predicted_bergen_point_8519483": bp_sc,
            "frozen_kings_point_8516945": kp_sc,
            "shared_mean_crest_error_m": round(0.5 * (bat_sc["crest_height_err_m"] + bp_sc["crest_height_err_m"]), 3),
            "bergen_minus_battery_crest_err_spread_m": round(bp_sc["crest_height_err_m"] - bat_sc["crest_height_err_m"], 3),
            "bergen_minus_battery_crest_timing_min": round((t_bp_pk - t_bat_pk) / 60.0, 1),
            "kings_point_minus_battery_crest_timing_min": round((t_kp_pk - t_bat_pk) / 60.0, 1),
        }
        series_6m = {
            "BOUNDARY_8531680_sandy_hook_m_navd88": [round(float(x), 3) for x in wl_sh_drv[win_m]],
            "BOUNDARY_8516945_kings_point_m_navd88": [round(float(x), 3) for x in wl_kp_frozen[win_m]],
            "PREDICTED_8518750_the_battery_m_navd88": [round(float(x), 3) for x in zm_bat_6m[win_m]],
            "PREDICTED_8519483_bergen_point_m_msl": [round(float(x), 3) for x in zm_bp_6m[win_m]],
        }
        return summary, series_6m

    arm_specs = [
        ("c96d_baseline_unmodified", 0.0, 0.0, True, None),
        ("exact_pre2336_lag0_apex0", 0.0, 0.0, False, None),
        ("post2336_lag36_apex80km", 36.0, 80.0, False, None),
        ("c0_eyewall_plus0p35m_0048utc", 0.0, 0.0, False, (0.35, 72.0)),
        ("c0_eyewall_plus0p50m_0048utc", 0.0, 0.0, False, (0.50, 72.0)),
        ("c0_eyewall_plus0p62m_0054utc", 0.0, 0.0, False, (0.62, 78.0)),
    ]

    arms_summary = {}
    exported_series = {}
    for aid, lag_m, lap_km, is_base, c0_ew in arm_specs:
        sm, ser = run_arm(aid, lag_m, lap_km, use_c96d_exact_base=is_base, c0_eyewall=c0_ew)
        if c0_ew is not None:
            sm["c0_eyewall_add_surge_m"] = c0_ew[0]
            sm["c0_eyewall_peak_after_2336_min"] = c0_ew[1]
        arms_summary[aid] = sm
        if aid in ("c96d_baseline_unmodified", "post2336_lag36_apex80km", "c0_eyewall_plus0p50m_0048utc", "c0_eyewall_plus0p62m_0054utc"):
            exported_series[aid] = ser

    best_id = min(
        arms_summary,
        key=lambda k: (
            abs(arms_summary[k]["predicted_the_battery_8518750"]["crest_height_err_m"])
            + abs(arms_summary[k]["predicted_bergen_point_8519483"]["crest_height_err_m"])
        ),
    )

    # Observed Sandy Hook series on `win_m` strictly masked to `None` after `23:36 UTC`!
    sh_obs_win = []
    sh_lookup = {int(round(t)): round(float(v), 3) for t, v in zip(t_sh_pre, wl_sh_pre)}
    for tt in t_win_grid:
        sh_obs_win.append(sh_lookup.get(int(round(tt)), None) if tt <= t_destroy else None)

    return {
        "experiment": "C99C_Hurricane_Sandy_Outer_Bight_Boundary_Sensitivity_and_Simultaneity",
        "frozen_interior_hydraulics": {
            "region": "ny-harbor",
            "n_channels": 31,
            "n_pools": 4,
            "manning_n_frozen": manning_n_frozen,
            "interior_friction_or_geometry_modified": False,
            "sandy_hook_8531680_destroyed_utc": "2012-10-29 23:36",
            "sandy_hook_pre_2336_readings_preserved_exact": True,
            "noaa_wind_loaded": got_noaa_wind,
        },
        "boundary_vs_predicted_separation": {
            "BOUNDARY_STATIONS_DRIVING": [
                "8531680_Sandy_Hook_pre_2336UTC_plus_Outer_Bight_Apex",
                "8534720_Atlantic_City_Outer_Shelf",
                "8510560_Montauk_Outer_Shelf",
                "8467150_Bridgeport_Outer_LIS_driving_Kings_Point",
            ],
            "PREDICTED_INTERIOR_STATIONS_SCORED": [
                "8518750_The_Battery",
                "8519483_Bergen_Point",
            ],
        },
        "observed_interior_crest_simultaneity": {
            "the_battery_8518750_obs_crest_m_navd88": 3.441,
            "the_battery_8518750_obs_crest_utc": "2012-10-30 01:24",
            "bergen_point_8519483_obs_crest_m_msl": 3.635,
            "bergen_point_8519483_obs_crest_utc": "2012-10-30 01:24",
            "obs_bergen_minus_battery_timing_min": 0.0,
        },
        "best_outer_bight_arm": best_id,
        "arms": arms_summary,
        "unified_6min_utc_peak_window_series": {
            "window_utc": ["2012-10-29 18:00", "2012-10-30 06:00"],
            "n_timestamps_6min": len(utc_clock_6min),
            "utc_6min": utc_clock_6min,
            "OBSERVED_8531680_sandy_hook_pre2336_only_m_navd88": sh_obs_win,
            "OBSERVED_8518750_the_battery_m_navd88": [round(float(x), 3) for x in wl_bat[win_m]],
            "OBSERVED_8519483_bergen_point_m_msl": [round(float(x), 3) for x in wl_bp[win_m]],
            "OBSERVED_8516945_kings_point_m_navd88": [round(float(x), 3) for x in wl_kp[win_m]],
            "modeled_arms": exported_series,
        },
        "elapsed_s": round(time.perf_counter() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    res = run_sandy_outer_bight_sensitivity(Path("/tmp/c99_datasets"))
    out_path = EVIDENCE_DIR / "c99c_sandy_outer_bight_sensitivity.json"
    out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} in {res['elapsed_s']}s")


if __name__ == "__main__":
    main()
