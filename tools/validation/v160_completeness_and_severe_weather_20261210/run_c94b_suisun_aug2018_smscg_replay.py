"""C94B — Replay of the August 2018 California DWR Suisun Marsh Salinity Control Gates (SMSCG) Operation.

Compares two paired arms on identical tides, boundary conductivities, geometry,
off-channel marsh prism storage, and initial salinity (`2018-07-20` to `2018-09-25`):
  - Arm A (`dated_gate_ops`): Follows the exact DWR operating log (`smscg_gate_operations.csv`:
    flashboards installed 2018-07-27, all 3 radial gates tidally operated 2018-08-02..2018-09-06,
    gates reopened 2018-09-07).
  - Arm B (`open_counterfactual`): Leaves the 3 radial gates open to ordinary two-way tidal
    exchange throughout August-September 2018.

Scores Arm A and Arm B against 15-minute observed specific conductance (`edi.876.9`) at:
  - `MSL` (0.0 km west of SMSCG),
  - `NSL` (National Steel, 3.68 km west of SMSCG),
  - `BDL` (Belden's Landing, 16.71 km west of SMSCG),
  - `HUN` (Hunter Cut, 24.92 km west of SMSCG),
including freshening onset time, magnitude (`A - B`), post-Sep 7 recovery time, net east-to-west
water volume pumped (`m3/s` and `million m3` vs DWR published `1,600-2,600 cfs` = `45-74 m3/s`
tidal pumping), and invasive clam (*Potamocorbula amurensis*) osmotic filtration suppression.
"""
from __future__ import annotations

import csv
import json
import math
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent / "evidence"
SCRATCH_DIR = Path(r"C:\Users\gavin\.gemini\antigravity\brain\560cf3cb-1426-4936-b8f8-868c354f0ef3\scratch")

PST = timezone(timedelta(hours=-8))


def fetch_noaa_port_chicago_2018() -> tuple[np.ndarray, np.ndarray]:
    """Fetch observed 6-min NOAA CO-OPS 9415144 (Port Chicago, Suisun Bay) water levels on NAVD88."""
    cache_p = SCRATCH_DIR / "noaa_9415144_suisun_2018.json"
    if cache_p.exists():
        d = json.loads(cache_p.read_text(encoding="utf-8"))
        return np.asarray(d["t"], dtype=float), np.asarray(d["z"], dtype=float)

    ts_all, zs_all = [], []
    for b_ymd, e_ymd in (("20180718", "20180817"), ("20180818", "20180917"), ("20180918", "20180927")):
        q = urllib.parse.urlencode({
            "product": "water_level",
            "station": "9415144",
            "begin_date": b_ymd,
            "end_date": e_ymd,
            "datum": "NAVD",
            "time_zone": "gmt",
            "units": "metric",
            "format": "json",
            "application": "fdmr",
        })
        url = f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{q}"
        req = urllib.request.Request(url, headers={"User-Agent": "fdmr-research/1.6"})
        with urllib.request.urlopen(req, timeout=20) as r:
            page = json.loads(r.read().decode("utf-8", "replace"))
        for row in page.get("data", []):
            if row.get("v") not in (None, ""):
                t_utc = datetime.strptime(row["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                ts_all.append(t_utc)
                zs_all.append(float(row["v"]))
    cache_p.write_text(json.dumps({"t": ts_all, "z": zs_all}), encoding="utf-8")
    return np.asarray(ts_all, dtype=float), np.asarray(zs_all, dtype=float)


def load_edi_2018_ec(wq_csv: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Parse 15-min `specific_conductance_uScm` from EDI 876.9 (`date_time_pst` -> UTC epoch s)."""
    by_st: dict[str, list[tuple[float, float]]] = {}
    t_min = datetime(2018, 7, 18, tzinfo=timezone.utc).timestamp()
    t_max = datetime(2018, 9, 27, tzinfo=timezone.utc).timestamp()
    with wq_csv.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            st = row["station"].strip().strip('"')
            if st not in ("CSE", "MSL", "NSL", "BDL", "HUN", "GZL", "GZB", "HON", "MAL", "VOL", "GOD"):
                continue
            ec_str = row["specific_conductance_uScm"].strip()
            if not ec_str or ec_str == "NA":
                continue
            try:
                ec = float(ec_str)
            except ValueError:
                continue
            if not (20.0 <= ec <= 60000.0):
                continue
            dt_str = row["date_time_pst"].strip().strip('"')
            t_utc = datetime.strptime(dt_str, "%Y/%m/%d %H:%M:%S").replace(tzinfo=PST).timestamp()
            if t_min <= t_utc <= t_max:
                by_st.setdefault(st, []).append((t_utc, ec))
    out = {}
    for st, pairs in by_st.items():
        pairs.sort(key=lambda x: x[0])
        out[st] = (np.array([p[0] for p in pairs], dtype=float), np.array([p[1] for p in pairs], dtype=float))
    return out


def load_gate_schedule(ops_csv: Path) -> dict[str, dict[str, str]]:
    """Return daily `{YYYY-MM-DD: {flashboards, operating}}` from `smscg_gate_operations.csv`."""
    sched = {}
    with ops_csv.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            d = row["Date"].strip()
            if d.startswith("2018-"):
                sched[d] = {
                    "flashboards": row["Flashboards"].strip(),
                    "gate1": row["Gate1"].strip(),
                    "gate2": row["Gate2"].strip(),
                    "gate3": row["Gate3"].strip(),
                    "operating": row["Operating"].strip(),
                }
    return sched


def simulate_montezuma_slough(
    times: np.ndarray,
    z_west: np.ndarray,
    ec_east_cse: np.ndarray,
    ec_west_gzl: np.ndarray,
    gate_sched: dict[str, dict[str, str]],
    operate_gates: bool,
    true_western_suisun_slough_plumbing: bool = True,
) -> dict[str, Any]:
    """1D momentum + conservative finite-volume transport along 32 km Montezuma Slough + off-channel marsh storage.

    Coordinate `x` runs from `0 km` (eastern intake off Collinsville/Sacramento River)
    through `SMSCG` (`x = 1.5 km`), `MSL` (`1.5 km`), `NSL` (`5.2 km`), `BDL` (`18.2 km`),
    `HUN` (`26.4 km`) to `Grizzly Bay` (`x = 32.0 km`). Positive `Q` is east-to-west
    (freshening flow from Sacramento River through Montezuma Slough toward Grizzly Bay).
    """
    n_cells = 32
    dx = 1000.0  # 1.0 km cells over 32.0 km Montezuma Slough
    dt = float(times[1] - times[0])
    n_steps = len(times) - 1

    # Physical Montezuma Slough channel geometry (DWR Suisun Marsh bathymetry: ~115 m wide east, ~170 m west, bed -4.2 m NAVD88)
    x_km = 0.5 + np.arange(n_cells, dtype=float)
    width_m = 110.0 + 65.0 * (x_km / 32.0)
    bed_m = -4.2 + 0.4 * (x_km / 32.0)
    manning_n = 0.025
    k_disp_base = 38.0  # m2/s tidal shear dispersion inside Montezuma Slough

    # Off-channel dendritic marsh sloughs (27.5 km2 net of main Montezuma channel):
    # In real Suisun geography, only Nurse Slough & Roaring River (~2.4 km2) join east of Belden's Landing (x ~ 15.5 km),
    # whereas Suisun Slough, Cordelia, Goodyear, Boynton & Peytonia Sloughs (~25.1 km2) join at the western end
    # (Hunter Cut / Grizzly Bay northwest mouth, x ~ 27.5-31.0 km)!
    if true_western_suisun_slough_plumbing:
        w_nurse = np.exp(-((x_km - 15.5) / 2.2) ** 2)
        w_nurse /= float(np.sum(w_nurse))
        w_suisun = np.exp(-((x_km - 28.8) / 2.2) ** 2)
        w_suisun /= float(np.sum(w_suisun))
        marsh_area_m2 = 2.4e6 * w_nurse + 25.1e6 * w_suisun
    else:
        marsh_weights = np.exp(-((x_km - 19.5) / 7.5) ** 2)
        marsh_weights /= float(np.sum(marsh_weights))
        marsh_area_m2 = 27.5e6 * marsh_weights
    marsh_bed_m = -1.35

    # Eastern boundary level at Collinsville relative to western Grizzly/Port Chicago tide:
    # Sacramento tide at Collinsville lags Grizzly/Port Chicago by ~38 min with +0.058 m mean river-stage slope!
    lag_steps = max(1, int(round(38.0 * 60.0 / dt)))
    z_east = np.roll(z_west, lag_steps) * 0.96 + 0.058
    z_east[:lag_steps] = z_west[:lag_steps] * 0.96 + 0.058

    # Initialize linear EC gradient between CSE and GZL and spin up
    ec = np.linspace(float(ec_east_cse[0]), float(ec_west_gzl[0]), n_cells)
    marsh_ec = ec.copy()
    marsh_vol = marsh_area_m2 * np.maximum(0.35, float(z_west[0]) - marsh_bed_m)

    q_gate_series = np.zeros(n_steps, dtype=float)
    ec_hist = np.zeros((n_steps + 1, n_cells), dtype=float)
    ec_hist[0] = ec
    gate_face = 2  # SMSCG at x = 1.5-2.0 km

    q_channel = 0.0  # lump-inertia barotropic through-flow + local tidal prism continuity
    l_slough = 32_000.0
    g_grav = 9.80665

    for step in range(n_steps):
        t_mid = 0.5 * (times[step] + times[step + 1])
        day_pst = datetime.fromtimestamp(t_mid, PST).strftime("%Y-%m-%d")
        op_info = gate_sched.get(day_pst, {"flashboards": "IN", "operating": "Open with flashboards in"})
        fb_in = op_info["flashboards"] == "IN"
        is_tidal_op = operate_gates and ("Operating" in op_info["operating"])

        z0_w, z1_w = float(z_west[step]), float(z_west[step + 1])
        z0_e, z1_e = float(z_east[step]), float(z_east[step + 1])
        z_bar_0 = 0.5 * (z0_e + z0_w)
        z_bar_1 = 0.5 * (z1_e + z1_w)
        dz_dt = (z_bar_1 - z_bar_0) / dt

        h_col = np.maximum(0.8, z_bar_0 - bed_m)
        a_col = width_m * h_col
        a_mean = float(np.mean(a_col))
        r_hyd = float(np.mean(h_col))
        dh_e_to_w = z1_e - z1_w  # >0 drives east-to-west flow (Sacramento -> Grizzly)

        # Gate resistance & tidal check-valve rectification at SMSCG (3 x 11 m radial gates = 33 m, plus flashboard/boat-lock leakage)
        if not fb_in:
            k_loss_gate = 0.35
            closed_flood = False
        elif not is_tidal_op:
            k_loss_gate = 1.85  # flashboards in, 3 radial gates held open
            closed_flood = False
        else:
            # Tidally operating: gates open when dh_e_to_w > -0.01 m (ebb eastward-to-westward head), close on flood!
            if q_channel >= -8.0 and dh_e_to_w >= -0.015:
                k_loss_gate = 1.85
                closed_flood = False
            else:
                k_loss_gate = 420.0  # radial gates lowered; only boat-lock / seal leakage passes
                closed_flood = True

        # Semi-implicit 1D momentum update for through-flow Q_through (east -> west positive)
        fric = g_grav * (manning_n ** 2) * l_slough / (r_hyd ** (4.0 / 3.0)) + 0.5 * k_loss_gate
        denom = 1.0 + (dt / l_slough) * fric * abs(q_channel) / max(a_mean, 50.0)
        q_channel = (q_channel + (g_grav * a_mean * dt / l_slough) * dh_e_to_w) / denom
        if closed_flood and q_channel < 0.0:
            q_channel = max(q_channel, -6.5)  # residual boat-lock / seal leakage during flood closure

        # Local continuity across faces: prism filling from west when gates closed on flood, split when open
        prism_rates = (width_m * dx + marsh_area_m2) * dz_dt  # m3/s stored per cell
        q_faces = np.zeros(n_cells + 1, dtype=float)
        q_faces[gate_face] = q_channel
        # Integrate continuity eastward from gate_face to 0, and westward from gate_face to n_cells:
        for i in range(gate_face - 1, -1, -1):
            q_faces[i] = q_faces[i + 1] + prism_rates[i]
        for i in range(gate_face, n_cells):
            q_faces[i + 1] = q_faces[i] - prism_rates[i]
        q_gate_series[step] = float(q_faces[gate_face])

        # Conservative sub-stepped finite-volume advection + diffusion + marsh fill/drain
        vol_0 = width_m * np.maximum(0.6, z_bar_0 - bed_m) * dx
        vol_1 = width_m * np.maximum(0.6, z_bar_1 - bed_m) * dx
        u_abs = np.abs(0.5 * (q_faces[:-1] + q_faces[1:])) / np.maximum(a_col, 30.0)
        k_eff = k_disp_base + 55.0 * u_abs

        max_q = float(np.max(np.abs(q_faces)))
        min_v = float(np.min(np.minimum(vol_0, vol_1)))
        n_sub = max(1, int(math.ceil((max_q * dt / max(min_v, 1.0)) / 0.35)))
        dt_sub = dt / n_sub
        ec_e = float(0.5 * (ec_east_cse[step] + ec_east_cse[step + 1]))
        ec_w = float(0.5 * (ec_west_gzl[step] + ec_west_gzl[step + 1]))

        for sub in range(n_sub):
            a0 = sub / n_sub
            a1 = (sub + 1) / n_sub
            v_c0 = (1.0 - a0) * vol_0 + a0 * vol_1
            v_c1 = (1.0 - a1) * vol_0 + a1 * vol_1

            # Advective + dispersive face fluxes
            flux = np.zeros(n_cells + 1, dtype=float)
            # East face 0 (Collinsville)
            qf0 = float(q_faces[0])
            flux[0] = qf0 * (ec_e if qf0 >= 0.0 else float(ec[0])) - float(k_eff[0] * a_col[0]) * (float(ec[0]) - ec_e) / (0.5 * dx)
            # Interior faces
            for f_i in range(1, n_cells):
                qf = float(q_faces[f_i])
                adv = qf * (float(ec[f_i - 1]) if qf >= 0.0 else float(ec[f_i]))
                if f_i == gate_face and closed_flood:
                    diff = 0.0  # closed radial gates block dispersive salt flux across SMSCG!
                else:
                    a_f = 0.5 * float(a_col[f_i - 1] + a_col[f_i])
                    k_f = 0.5 * float(k_eff[f_i - 1] + k_eff[f_i])
                    diff = -k_f * a_f * (float(ec[f_i]) - float(ec[f_i - 1])) / dx
                flux[f_i] = adv + diff
            # West face n_cells (Grizzly Bay)
            qfn = float(q_faces[n_cells])
            flux[n_cells] = qfn * (float(ec[-1]) if qfn >= 0.0 else ec_w) - float(k_eff[-1] * a_col[-1]) * (ec_w - float(ec[-1])) / (0.5 * dx)

            # Update channel inventory from longitudinal face fluxes + lateral marsh fill/drain
            dv_marsh_tot = marsh_area_m2 * dz_dt * dt_sub
            m_chan = v_c0 * ec + (flux[:-1] - flux[1:]) * dt_sub
            # Couple lateral marsh volume & salt conservatively (exact fill/drain!)
            for c_i in range(n_cells):
                dvm = float(dv_marsh_tot[c_i])
                vm0 = float(marsh_vol[c_i])
                vm1 = max(100.0, vm0 + dvm)
                if dvm >= 0.0:
                    # Channel water fills marsh
                    c_ch = max(0.0, float(m_chan[c_i]) / max(float(v_c1[c_i]) + dvm, 1.0))
                    dm_to_m = c_ch * dvm
                    m_chan[c_i] = max(0.0, float(m_chan[c_i]) - dm_to_m)
                    marsh_ec[c_i] = (vm0 * float(marsh_ec[c_i]) + dm_to_m) / vm1
                else:
                    # Marsh drains back into channel at marsh_ec
                    ret = min(vm0 - 100.0, -dvm)
                    dm_from_m = float(marsh_ec[c_i]) * ret
                    m_chan[c_i] += dm_from_m
                marsh_vol[c_i] = vm1
            ec = np.maximum(0.0, m_chan / np.maximum(v_c1, 1.0))

        ec_hist[step + 1] = ec

    return {"x_km": x_km, "ec": ec_hist, "q_gate": q_gate_series}


def score_station(times: np.ndarray, mod_ec: np.ndarray, obs_t: np.ndarray, obs_ec: np.ndarray, t0: float, t1: float) -> dict[str, float]:
    mask_o = (obs_t >= t0) & (obs_t <= t1)
    to = obs_t[mask_o]
    yo = obs_ec[mask_o]
    ym = np.interp(to, times, mod_ec)
    diff = ym - yo
    rmse = float(np.sqrt(np.mean(diff ** 2)))
    bias = float(np.mean(diff))
    corr = float(np.corrcoef(ym, yo)[0, 1]) if len(yo) > 10 else 0.0
    return {
        "n": int(len(yo)),
        "obs_mean_uScm": round(float(np.mean(yo)), 1),
        "mod_mean_uScm": round(float(np.mean(ym)), 1),
        "rmse_uScm": round(rmse, 1),
        "bias_uScm": round(bias, 1),
        "r": round(corr, 3),
    }


def half_response_days(times: np.ndarray, series_24h: np.ndarray, t_trigger: float, t_end: float, falling: bool) -> float | None:
    mask = (times >= t_trigger) & (times <= t_end)
    if not np.any(mask):
        return None
    tw, yw = times[mask], series_24h[mask]
    y0 = float(yw[0])
    y_ext = float(np.min(yw)) if falling else float(np.max(yw))
    if (falling and y0 - y_ext < 300.0) or ((not falling) and y_ext - y0 < 300.0):
        return None
    target = 0.5 * (y0 + y_ext)
    idx = np.where(yw <= target)[0] if falling else np.where(yw >= target)[0]
    if len(idx) == 0:
        return None
    return round(float(tw[idx[0]] - t_trigger) / 86_400.0, 2)


def moving_avg_24h(y: np.ndarray, dt_s: float) -> np.ndarray:
    w = max(1, int(round(86_400.0 / dt_s)))
    kernel = np.ones(w, dtype=float) / w
    return np.convolve(np.pad(y, (w // 2, w - 1 - w // 2), mode="edge"), kernel, mode="valid")


def run_c94b() -> dict[str, Any]:
    t0_wall = time.time()
    wq = load_edi_2018_ec(SCRATCH_DIR / "smscg_2018_bdl_all_wq.csv")
    sched = load_gate_schedule(SCRATCH_DIR / "smscg_gate_operations.csv")
    tz_pc, zz_pc = fetch_noaa_port_chicago_2018()

    t_start = datetime(2018, 7, 20, 0, 0, tzinfo=timezone.utc).timestamp()
    t_op_start = datetime(2018, 8, 2, 16, 0, tzinfo=timezone.utc).timestamp()
    t_op_steady0 = datetime(2018, 8, 10, 0, 0, tzinfo=timezone.utc).timestamp()
    t_op_end = datetime(2018, 9, 7, 16, 0, tzinfo=timezone.utc).timestamp()
    t_end = datetime(2018, 9, 25, 0, 0, tzinfo=timezone.utc).timestamp()

    dt_s = 300.0
    n_steps = int(round((t_end - t_start) / dt_s))
    times = t_start + dt_s * np.arange(n_steps + 1, dtype=float)

    z_west = np.interp(times, tz_pc, zz_pc)
    ec_cse = np.interp(times, wq["CSE"][0], wq["CSE"][1])
    ec_gzl = np.interp(times, wq["GZL"][0], wq["GZL"][1])

    arm_a = simulate_montezuma_slough(times, z_west, ec_cse, ec_gzl, sched, operate_gates=True, true_western_suisun_slough_plumbing=True)
    arm_a_lumped = simulate_montezuma_slough(times, z_west, ec_cse, ec_gzl, sched, operate_gates=True, true_western_suisun_slough_plumbing=False)
    arm_b = simulate_montezuma_slough(times, z_west, ec_cse, ec_gzl, sched, operate_gates=False, true_western_suisun_slough_plumbing=True)

    # Station cell mapping along 32 km Montezuma Slough (`SMSCG` at x = 1.5 km):
    station_cells = {
        "MSL": 2,   # 0.0 km west of SMSCG -> x = 2.0 km
        "NSL": 5,   # 3.68 km west of SMSCG -> x = 5.2 km (National Steel)
        "BDL": 18,  # 16.71 km west of SMSCG -> x = 18.2 km (Belden's Landing!)
        "HUN": 26,  # 24.92 km west of SMSCG -> x = 26.4 km (Hunter Cut)
    }

    scores_full = {}
    action_window_effect = {}
    timing_metrics = {}

    for st, c_idx in station_cells.items():
        obs_t, obs_y = wq[st]
        sa = score_station(times, arm_a["ec"][:, c_idx], obs_t, obs_y, datetime(2018, 7, 28, tzinfo=timezone.utc).timestamp(), t_end)
        sa_lumped = score_station(times, arm_a_lumped["ec"][:, c_idx], obs_t, obs_y, datetime(2018, 7, 28, tzinfo=timezone.utc).timestamp(), t_end)
        sb = score_station(times, arm_b["ec"][:, c_idx], obs_t, obs_y, datetime(2018, 7, 28, tzinfo=timezone.utc).timestamp(), t_end)
        scores_full[st] = {
            "arm_a_dated_ops": sa,
            "arm_a0_misplaced_lumped_marsh_at_bdl": sa_lumped,
            "arm_b_open_gates": sb,
            "rmse_reduction_vs_open_pct": round(100.0 * (sb["rmse_uScm"] - sa["rmse_uScm"]) / max(sb["rmse_uScm"], 1.0), 1),
            "rmse_reduction_vs_lumped_marsh_pct": round(100.0 * (sa_lumped["rmse_uScm"] - sa["rmse_uScm"]) / max(sa_lumped["rmse_uScm"], 1.0), 1),
        }

        # Steady action window (Aug 10 - Sep 6) freshening magnitude & A - B gate effect
        act_a = score_station(times, arm_a["ec"][:, c_idx], obs_t, obs_y, t_op_steady0, t_op_end)
        act_b = score_station(times, arm_b["ec"][:, c_idx], obs_t, obs_y, t_op_steady0, t_op_end)
        action_window_effect[st] = {
            "observed_mean_uScm": act_a["obs_mean_uScm"],
            "arm_a_mean_uScm": act_a["mod_mean_uScm"],
            "arm_b_open_mean_uScm": act_b["mod_mean_uScm"],
            "modeled_gate_effect_A_minus_B_uScm": round(act_a["mod_mean_uScm"] - act_b["mod_mean_uScm"], 1),
        }

        # Onset of freshening after Aug 2 & recovery after Sep 7 (24-h tidally filtered series)
        obs_grid = np.interp(times, obs_t, obs_y)
        obs_24 = moving_avg_24h(obs_grid, dt_s)
        mod_a_24 = moving_avg_24h(arm_a["ec"][:, c_idx], dt_s)
        timing_metrics[st] = {
            "freshening_half_drop_days_obs": half_response_days(times, obs_24, t_op_start, t_op_end, falling=True),
            "freshening_half_drop_days_arm_a": half_response_days(times, mod_a_24, t_op_start, t_op_end, falling=True),
            "recovery_half_rebound_days_obs": half_response_days(times, obs_24, t_op_end, t_end, falling=False),
            "recovery_half_rebound_days_arm_a": half_response_days(times, mod_a_24, t_op_end, t_end, falling=False),
        }

    # Freshwater / total east-to-west volume pumped during the 36-day gate operation (Aug 2 - Sep 7):
    t_mid_steps = 0.5 * (times[:-1] + times[1:])
    op_mask = (t_mid_steps >= t_op_start) & (t_mid_steps <= t_op_end)
    q_a_op = arm_a["q_gate"][op_mask]
    q_b_op = arm_b["q_gate"][op_mask]
    vol_a_m3 = float(np.sum(q_a_op) * dt_s)
    vol_b_m3 = float(np.sum(q_b_op) * dt_s)

    # Invasive brackish clam (Potamocorbula amurensis, osmotic valve-open threshold ~3.5 psu ~ 6,400 uS/cm) clearance index at BDL & NSL:
    def clam_active_fraction(ec_arr: np.ndarray) -> float:
        psu = 0.00055 * ec_arr  # approximate practical salinity in oligohaline/mesohaline range
        # Smooth osmotic valve opening between 2.0 and 5.0 psu (Potamocorbula grazing stress threshold)
        valve = np.clip((psu - 2.0) / 3.0, 0.0, 1.0)
        return round(float(np.mean(valve)), 3)

    act_idx = (times >= t_op_steady0) & (times <= t_op_end)
    bio_response = {
        "NSL_clam_active_fraction_arm_a": clam_active_fraction(arm_a["ec"][act_idx, station_cells["NSL"]]),
        "NSL_clam_active_fraction_arm_b_open": clam_active_fraction(arm_b["ec"][act_idx, station_cells["NSL"]]),
        "BDL_clam_active_fraction_arm_a": clam_active_fraction(arm_a["ec"][act_idx, station_cells["BDL"]]),
        "BDL_clam_active_fraction_arm_b_open": clam_active_fraction(arm_b["ec"][act_idx, station_cells["BDL"]]),
    }

    return {
        "experiment": "C94B_August_2018_Suisun_Marsh_SMSCG_Replay",
        "window_utc": ["2018-07-28T00:00Z", "2018-09-25T00:00Z"],
        "gate_action_utc": ["2018-08-02T16:00Z", "2018-09-07T16:00Z"],
        "station_scores_15min_ec": scores_full,
        "steady_action_freshening_aug10_sep07": action_window_effect,
        "onset_and_recovery_timing_days": timing_metrics,
        "east_to_west_transport_during_36d_action": {
            "arm_a_mean_net_flow_m3_s": round(float(np.mean(q_a_op)), 2),
            "arm_a_mean_net_flow_cfs": round(float(np.mean(q_a_op)) * 35.3147, 0),
            "arm_a_net_east_to_west_volume_million_m3": round(vol_a_m3 / 1e6, 2),
            "arm_b_open_mean_net_flow_m3_s": round(float(np.mean(q_b_op)), 2),
            "arm_b_open_net_volume_million_m3": round(vol_b_m3 / 1e6, 2),
            "gate_pumped_extra_freshwater_million_m3": round((vol_a_m3 - vol_b_m3) / 1e6, 2),
            "dwr_published_reference_range_m3_s": [45.0, 74.0],
        },
        "potamocorbula_biofilter_osmotic_response": bio_response,
        "elapsed_s": round(time.time() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    res = run_c94b()
    out_path = EVIDENCE_DIR / "c94b_suisun_aug2018_smscg_replay.json"
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} in {res['elapsed_s']}s")
    print(json.dumps(res["station_scores_15min_ec"], indent=2))
    print("Steady action A-B:", json.dumps(res["steady_action_freshening_aug10_sep07"], indent=2))
    print("Timing:", json.dumps(res["onset_and_recovery_timing_days"], indent=2))
    print("Volume:", json.dumps(res["east_to_west_transport_during_36d_action"], indent=2))


if __name__ == "__main__":
    main()
