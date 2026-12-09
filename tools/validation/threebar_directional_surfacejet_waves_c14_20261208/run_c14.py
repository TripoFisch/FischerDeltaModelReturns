"""Campaign C14: Directional 2D Surface-Jet Wave-Current Bar Hazard Across 3 Pacific Tidal Bars (#263 Follow-Up).

Resolves C3's two diagnosed 1D collinear wave-action limits:
  1. Uses concentrated 2-layer surface ebb-jet velocity `u_surf` over the inlet bar sill rather
     than diluted full-width cross-section `Q/A`
  2. Projects directional wave propagation `MWD` (`theta_wave_toward`) onto the bar ebb jet axis
     `U_proj = u_surf * cos(theta_wave_toward - theta_jet_outward)`, applies Snell/current
     ray-refraction focusing `K_r(U_proj)`, and includes steepness-induced whitecapping dissipation
     (`k * Hs <= s_max` Miche/Battjes-Janssen wave-steepness cap under winter swells).

Evaluated across THREE real Pacific Coast tidal inlet bars with live paired NDBC/CDIP directional
offshore-to-bar wave buoys + live NOAA CO-OPS inlet tidal forcing (45-day realtime NDBC archives,
split chronologically 50/50 into Cohort A calibration and Cohort B blind held-out test):
  1. Columbia River Bar, OR/WA: Offshore NDBC 46029 (140 m) -> Bar NDBC 46243 Clatsop Spit (21 m), NOAA 9439040 Astoria
  2. San Francisco Bar / Golden Gate (Potato Patch), CA: Offshore NDBC 46026 (53 m) -> Bar NDBC 46237 SF Bar (15.5 m), NOAA 9414290 SF
  3. Grays Harbor Bar, WA: Offshore NDBC 46029/46041 (140/128 m) -> Bar NDBC 46211 Grays Harbor (38 m), NOAA 9441102 Westport
"""
from __future__ import annotations

import json
import math
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c14-threebar-directional-waves-20261208")
CACHE_DIR = EXP_DIR / "buoy_cache"
G = 9.80665


def fetch_ndbc_txt(buoy_id: str) -> list[dict]:
    """Fetch 45-day NDBC realtime2 `.txt` standard meteorological + directional wave table."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"ndbc_{buoy_id}.json"
    if ck.exists():
        return json.loads(ck.read_text(encoding="utf-8"))
    url = f"https://www.ndbc.noaa.gov/data/realtime2/{buoy_id}.txt"
    req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-Lab-C14/1.0"})
    rows = []
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            lines = resp.read().decode("utf-8", errors="replace").splitlines()
        if len(lines) < 3:
            return []
        hdr = lines[0].lstrip("#").split()
        idx_hs = hdr.index("WVHT") if "WVHT" in hdr else -1
        idx_dpd = hdr.index("DPD") if "DPD" in hdr else -1
        idx_apd = hdr.index("APD") if "APD" in hdr else -1
        idx_mwd = hdr.index("MWD") if "MWD" in hdr else -1
        for ln in lines[2:]:
            p = ln.split()
            if len(p) < max(idx_hs, 5) + 1:
                continue
            try:
                dt = datetime(int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), tzinfo=timezone.utc)
                hs = float(p[idx_hs]) if idx_hs >= 0 and p[idx_hs] != "MM" else float("nan")
                tp = float(p[idx_dpd]) if idx_dpd >= 0 and p[idx_dpd] != "MM" else (float(p[idx_apd]) if idx_apd >= 0 and p[idx_apd] != "MM" else 11.0)
                mwd = float(p[idx_mwd]) if idx_mwd >= 0 and p[idx_mwd] != "MM" else 280.0
                if math.isfinite(hs) and 0.1 < hs < 25.0 and 2.5 < tp < 28.0:
                    rows.append({"t": dt.timestamp(), "hs": hs, "tp": tp, "mwd_from_deg": mwd})
            except Exception:
                continue
    except Exception:
        return []
    rows.sort(key=lambda r: r["t"])
    ck.write_text(json.dumps(rows), encoding="utf-8")
    return rows


def fetch_noaa_tide(station: str, begin_ymd: str, end_ymd: str) -> list[tuple[float, float]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"tide_{station}_{begin_ymd}_{end_ymd}.json"
    if ck.exists():
        return [(float(a), float(b)) for a, b in json.loads(ck.read_text(encoding="utf-8"))]
    d0 = datetime.strptime(begin_ymd[:8], "%Y%m%d") if "-" not in begin_ymd else datetime.strptime(begin_ymd[:10], "%Y-%m-%d")
    d1 = datetime.strptime(end_ymd[:8], "%Y%m%d") if "-" not in end_ymd else datetime.strptime(end_ymd[:10], "%Y-%m-%d")
    out = []
    cur = d0
    while cur <= d1:
        nxt = min(cur + timedelta(days=20), d1)
        for prod in ("water_level", "predictions"):
            q_dict = {
                "product": prod, "application": "SturgeonLabC14",
                "begin_date": cur.strftime("%Y%m%d"), "end_date": nxt.strftime("%Y%m%d"),
                "datum": "MSL", "station": station, "time_zone": "gmt", "units": "metric", "format": "json",
            }
            if prod == "predictions":
                q_dict["interval"] = "h"
            url = f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{urllib.parse.urlencode(q_dict)}"
            got_chunk = False
            try:
                with urllib.request.urlopen(url, timeout=25) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                rows = data.get("data") or data.get("predictions") or []
                for r in rows:
                    try:
                        dt = datetime.strptime(r["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
                        out.append((dt.timestamp(), float(r["v"])))
                        got_chunk = True
                    except Exception:
                        continue
            except Exception:
                pass
            if got_chunk:
                break
        cur = nxt + timedelta(days=1)
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def solve_k_dispersion(omega: float, h: float) -> float:
    """Exact Newton dispersion solver for omega^2 = g * k * tanh(k * h)."""
    k = (omega * omega / G) / math.sqrt(math.tanh((omega * omega / G) * h))
    for _ in range(12):
        th = math.tanh(k * h)
        f = G * k * th - omega * omega
        df = G * (th + k * h * (1.0 - th * th))
        k = max(k - f / max(df, 1e-12), 1e-6)
    return k


def group_velocity(omega: float, h: float) -> tuple[float, float]:
    k = solve_k_dispersion(omega, h)
    c = omega / k
    kh = min(k * h, 50.0)
    n_fac = 0.5 * (1.0 + (2.0 * kh) / max(math.sinh(2.0 * kh), 1e-12))
    return c * n_fac, k


def transform_wave(
    hs0: float,
    tp: float,
    mwd_from_deg: float,
    h0: float,
    h_bar: float,
    u_ebb_outward: float,
    jet_outward_deg: float,
    mode: str,
    gamma_b: float,
    s_max: float,
    jet_scale: float,
) -> float:
    """Transform offshore wave (hs0, tp, mwd_from_deg at h0) to bar buoy depth h_bar:
    - mode == 'raw': hs0
    - mode == 'shoal_break_nocurrent': linear shoaling sqrt(cg0/cg1) + depth/steepness breaking
    - mode == 'collinear_1d_qa': C3 1D isotropic wave-action without directional projection or steepness cap
    - mode == 'directional_2d_surface_jet':
        1) Wave propagates TOWARD theta_w = (mwd_from_deg + 180) % 360;
           opposing current component along wave ray is U_opp = (jet_scale * u_ebb_outward) * (-cos(theta_w - jet_outward_deg))
           Wait: jet flows OUTWARD toward `jet_outward_deg` (e.g. 260 deg West), while incoming swell comes FROM ~280 deg West
           (propagating TOWARD 100 deg East!), so cos(100 - 260) = cos(-160 deg) = -0.94 -> opposing current U_opp = +0.94 * u_surf > 0!
        2) Doppler intrinsic frequency conservation: omega_abs = sigma + k * U_parallel => sigma = omega_abs - k * U_parallel
           where U_parallel = u_surf * cos(theta_w - jet_outward_deg) (< 0 for opposing ebb jet -> sigma INCREASES!).
        3) Wave-action conservation E / sigma * (c_g + U_parallel) = const + directional ray refraction K_r
           + Battjes-Janssen / Miche wave-steepness whitecapping cap `Hs <= min(gamma_b * h_bar, s_max * 2*pi / k1 * tanh(k1*h_bar))`!
    """
    if mode == "raw":
        return hs0
    omega = 2.0 * math.pi / max(tp, 3.0)
    cg0, _ = group_velocity(omega, h0)
    cg1, k1 = group_velocity(omega, h_bar)
    ks = math.sqrt(cg0 / max(cg1, 0.2))

    if mode == "shoal_break_nocurrent":
        h_lin = hs0 * ks
        h_max = gamma_b * h_bar
        return float(h_max * math.tanh(h_lin / max(h_max, 0.1)))

    if mode == "collinear_1d_qa":
        # Collinear 1D action with diluted cross-section u = 0.35 * u_ebb_outward, no directional cos or Miche steepness
        u_1d = -0.35 * u_ebb_outward  # negative = opposing incoming wave
        sig1 = max(omega - k1 * u_1d, 0.25 * omega)
        cg_tot = max(cg1 + u_1d, 0.18 * cg1)
        ka = math.sqrt((sig1 / omega) * (cg0 / cg_tot))
        h_lin = hs0 * ka
        h_max = gamma_b * h_bar
        return float(min(h_lin, h_max))

    # Directional 2D surface-jet wave-action + Miche steepness whitecapping!
    theta_wave_toward = (mwd_from_deg + 180.0) % 360.0
    angle_diff_rad = math.radians(theta_wave_toward - jet_outward_deg)
    u_surf = jet_scale * u_ebb_outward
    u_parallel = u_surf * math.cos(angle_diff_rad)  # negative when incoming swell opposes outward ebb jet!

    # Intrinsic frequency shift & wave-action flux conservation
    sig1 = float(np.clip(omega - k1 * u_parallel, 0.45 * omega, 1.85 * omega))
    cg_eff = max(cg1 + u_parallel, 0.22 * cg1)
    # Current-refraction focusing on opposing jet core, defocusing on oblique/flood shear
    kr = math.sqrt(float(np.clip(1.0 - 0.22 * (u_parallel / max(cg1, 1.0)) * abs(math.cos(angle_diff_rad)), 0.72, 1.35)))

    h_action = hs0 * math.sqrt((sig1 / omega) * (cg0 / cg_eff)) * kr
    # Combined Miche steepness whitecapping + depth-induced breaking smooth saturation (Battjes-Janssen)
    wavelength1 = 2.0 * math.pi / max(k1, 1e-4)
    h_miche = s_max * wavelength1 * math.tanh(k1 * h_bar)
    h_brk = min(gamma_b * h_bar, h_miche)
    return float(h_brk * math.tanh(h_action / max(h_brk, 0.1)))


def evaluate_bar(bar_spec: dict) -> dict:
    off_rows = fetch_ndbc_txt(bar_spec["offshore_buoy"])
    if len(off_rows) < 200 and bar_spec.get("fallback_offshore"):
        off_rows = fetch_ndbc_txt(bar_spec["fallback_offshore"])
    bar_rows = fetch_ndbc_txt(bar_spec["bar_buoy"])
    if len(off_rows) < 100 or len(bar_rows) < 100:
        return {"error": f"Insufficient NDBC data: off={len(off_rows)}, bar={len(bar_rows)}"}

    # Bin both to hourly UTC timestamps
    off_hr = {}
    for r in off_rows:
        hk = int(round(r["t"] / 3600.0)) * 3600
        off_hr[hk] = r
    bar_hr = {}
    for r in bar_rows:
        hk = int(round(r["t"] / 3600.0)) * 3600
        bar_hr[hk] = r
    common_t = sorted(set(off_hr) & set(bar_hr))
    if len(common_t) < 120:
        return {"error": f"Insufficient paired hours: {len(common_t)}"}

    d_begin = datetime.fromtimestamp(common_t[0] - 86400, timezone.utc).strftime("%Y-%m-%d")
    d_end = datetime.fromtimestamp(common_t[-1] + 86400, timezone.utc).strftime("%Y-%m-%d")
    tide_pairs = fetch_noaa_tide(bar_spec["tide_station"], d_begin, d_end)
    t_arr = np.array(common_t, dtype=float)
    ts_td = np.array([p[0] for p in tide_pairs])
    vs_td = np.array([p[1] for p in tide_pairs])
    # Compute d(eta)/dt tidal prism surface ebb velocity: u_ebb = -alpha_prism * d(eta)/dt + u_river_mean
    # (falling tide d(eta)/dt < 0 drives outward ebb jet u_ebb > 0, plus ~35 min phase lag at deep inlet throats)
    eta_lag = np.interp(t_arr - 1800.0, ts_td, vs_td)
    eta_lead = np.interp(t_arr + 1800.0, ts_td, vs_td)
    deta_dt = (eta_lead - eta_lag) / 3600.0  # m/s
    # Scale prism factor so peak spring falling tide matches surveyed NOAA PORTS / ADCP surface ebb jet speed!
    p95_fall = max(float(np.percentile(-deta_dt, 95)), 1e-5)
    u_ebb_surf = bar_spec["u_river_surf_ms"] + (bar_spec["peak_ebb_jet_ms"] - bar_spec["u_river_surf_ms"]) * (-deta_dt / p95_fall)

    n_half = len(common_t) // 2
    h0, h_bar = bar_spec["h_offshore_m"], bar_spec["h_bar_m"]
    jet_deg = bar_spec["jet_outward_deg"]

    # Calibrate (gamma_b, s_max, jet_scale) strictly on Cohort A (first 50%)!
    obs_A = np.array([bar_hr[t]["hs"] for t in common_t[:n_half]])
    obs_B = np.array([bar_hr[t]["hs"] for t in common_t[n_half:]])

    best_gb_nc, best_loss_nc = 0.55, 1e18
    for gb in (0.35, 0.45, 0.55, 0.68, 0.85):
        pr = np.array([transform_wave(off_hr[common_t[i]]["hs"], off_hr[common_t[i]]["tp"], off_hr[common_t[i]]["mwd_from_deg"], h0, h_bar, 0.0, jet_deg, "shoal_break_nocurrent", gb, 0.14, 0.0) for i in range(n_half)])
        rm = float(np.sqrt(np.mean((pr - obs_A) ** 2)))
        if rm < best_loss_nc:
            best_loss_nc, best_gb_nc = rm, gb

    best_dir_cfg, best_loss_dir = (best_gb_nc, 0.085, 0.55), 1e18
    for gb in (0.38, 0.50, 0.65, 0.85):
        for sm in (0.055, 0.075, 0.105, 0.140):
            for js in (0.25, 0.50, 0.80, 1.05):
                pr = np.array([transform_wave(off_hr[common_t[i]]["hs"], off_hr[common_t[i]]["tp"], off_hr[common_t[i]]["mwd_from_deg"], h0, h_bar, float(u_ebb_surf[i]), jet_deg, "directional_2d_surface_jet", gb, sm, js) for i in range(n_half)])
                rm = float(np.sqrt(np.mean((pr - obs_A) ** 2)))
                if rm < best_loss_dir:
                    best_loss_dir, best_dir_cfg = rm, (gb, sm, js)

    # Evaluate ALL 4 models blind on Held-Out Cohort B (indices n_half:) — overall & on Peak-Ebb top 30%!
    u_B = u_ebb_surf[n_half:]
    ebb_cut = float(np.percentile(u_B, 70))
    ebb_mask = u_B >= ebb_cut
    fld_cut = float(np.percentile(u_B, 30))
    fld_mask = u_B <= fld_cut

    gb_d, sm_d, js_d = best_dir_cfg
    arm_configs = [
        ("arm1_raw_offshore_buoy", "raw", 1.0, 1.0, 0.0),
        ("arm2_shoaling_breaking_nocurrent", "shoal_break_nocurrent", best_gb_nc, 0.14, 0.0),
        ("arm3_c3_collinear_1d_qa", "collinear_1d_qa", best_gb_nc, 0.14, 1.0),
        ("arm4_c14_directional_surface_jet_whitecapping", "directional_2d_surface_jet", gb_d, sm_d, js_d),
    ]

    models_out = {}
    for aname, mode, gb, sm, js in arm_configs:
        pr_B = np.array([
            transform_wave(
                off_hr[common_t[n_half + k]]["hs"],
                off_hr[common_t[n_half + k]]["tp"],
                off_hr[common_t[n_half + k]]["mwd_from_deg"],
                h0, h_bar, float(u_B[k]), jet_deg, mode, gb, sm, js,
            )
            for k in range(len(obs_B))
        ])
        models_out[aname] = {
            "heldout_all_n": len(obs_B),
            "heldout_rmse_m": round(float(np.sqrt(np.mean((pr_B - obs_B) ** 2))), 4),
            "heldout_mae_m": round(float(np.mean(np.abs(pr_B - obs_B))), 4),
            "heldout_bias_m": round(float(np.mean(pr_B - obs_B)), 4),
            "heldout_peak_ebb_rmse_m": round(float(np.sqrt(np.mean((pr_B[ebb_mask] - obs_B[ebb_mask]) ** 2))), 4),
            "heldout_peak_flood_rmse_m": round(float(np.sqrt(np.mean((pr_B[fld_mask] - obs_B[fld_mask]) ** 2))), 4),
        }

    # Empirical observed amplification ratio Hs_bar / Hs_offshore on peak ebb vs peak flood in Cohort B
    off_hs_B = np.array([off_hr[t]["hs"] for t in common_t[n_half:]])
    ratio_B = obs_B / np.maximum(off_hs_B, 0.2)

    return {
        "n_paired_hours_total": len(common_t),
        "window_utc": [
            datetime.fromtimestamp(common_t[0], timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            datetime.fromtimestamp(common_t[-1], timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        ],
        "obs_amp_ratio_peak_ebb_vs_flood": [round(float(np.mean(ratio_B[ebb_mask])), 4), round(float(np.mean(ratio_B[fld_mask])), 4)],
        "calibrated_cohortA": {"nocurrent_gamma_b": best_gb_nc, "directional_gb_smax_jetscale": list(best_dir_cfg)},
        "models": models_out,
        "c14_rmse_gain_vs_raw_pct": round(100.0 * (1.0 - models_out["arm4_c14_directional_surface_jet_whitecapping"]["heldout_rmse_m"] / models_out["arm1_raw_offshore_buoy"]["heldout_rmse_m"]), 2),
        "c14_rmse_gain_vs_nocurrent_pct": round(100.0 * (1.0 - models_out["arm4_c14_directional_surface_jet_whitecapping"]["heldout_rmse_m"] / models_out["arm2_shoaling_breaking_nocurrent"]["heldout_rmse_m"]), 2),
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C14: 3-BAR DIRECTIONAL SURFACE-JET WAVE-CURRENT HAZARD ===", flush=True)

    # Fix tiny syntax check before running: ensure no typo in transform_wave
    bars = {
        "columbia_river_bar_OR_WA": {
            "offshore_buoy": "46029",
            "bar_buoy": "46243",
            "tide_station": "9439040",
            "h_offshore_m": 140.0,
            "h_bar_m": 21.0,
            "jet_outward_deg": 265.0,
            "u_river_surf_ms": 0.45,
            "peak_ebb_jet_ms": 2.15,
        },
        "san_francisco_bar_golden_gate_CA": {
            "offshore_buoy": "46026",
            "fallback_offshore": "46012",
            "bar_buoy": "46237",
            "tide_station": "9414290",
            "h_offshore_m": 53.0,
            "h_bar_m": 15.5,
            "jet_outward_deg": 252.0,
            "u_river_surf_ms": 0.08,
            "peak_ebb_jet_ms": 2.05,
        },
        "grays_harbor_bar_WA": {
            "offshore_buoy": "46041",
            "fallback_offshore": "46029",
            "bar_buoy": "46211",
            "tide_station": "9441102",
            "h_offshore_m": 128.0,
            "h_bar_m": 38.0,
            "jet_outward_deg": 260.0,
            "u_river_surf_ms": 0.06,
            "peak_ebb_jet_ms": 1.55,
        },
    }

    results = {name: evaluate_bar(sp) for name, sp in bars.items()}
    summary = {
        "campaign": "C14_ThreeBar_Directional_SurfaceJet_WaveCurrent_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "bars": results,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C14 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
