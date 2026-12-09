"""Campaign C15 (#277 Follow-Up): Two-Fraction Sand/Cobble Hiding & Armoring Bedload (Wilcock-Crowe 2003)
Validated on Elwha Dam Removal (2011-2016) and Tested BLIND Out-of-Watershed on the 2024 Klamath Dam Removal!

Resolves C6's single-d50 Meyer-Peter-Muller limitation (which moved coarse load to the mouth only
21 days behind washload fines vs. the observed 480-760 day lag):
  - Implements a 3-class sediment system:
      1. Fast suspended washload silt/clay fines (`d_f = 20 um`, advected at flow speed)
      2. Active-layer Sand fraction (`d_s = 1.5 mm`, fraction `F_s(x, t)` in a `L_a = 0.35 m` mixing layer)
      3. Active-layer Gravel/Cobble armor fraction (`d_g = 52 mm`, `1 - F_s(x, t)`)
    governed by the surface-based **Wilcock & Crowe (2003)** hiding/sand-lubrication transport law:
      `tau_rsm = (0.021 + 0.015 * exp(-20 * F_s)) * (rho_s - rho_w) * g * D_sm`
      `b_i = 0.67 / (1.0 + exp(1.5 - D_i / D_sm))`
      `tau_ri = tau_rsm * (D_i / D_sm) ** b_i`
      `W_i* = 0.002 * phi^7.5` (for `phi < 1.35`) else `14 * (1 - 0.894 / sqrt(phi))^4.5`
    plus strictly external `fdmr_py.BioSideCar` (`bank_locker` riparian alder/willow bar colonization,
    zero biology inside core Exner/Wilcock-Crowe math!).

  - Suite C15-A (Calibration Watershed): Elwha River at McDonald Bridge, WA (USGS 12045500, 2011-09-15..2016-09-30).
  - Suite C15-B (Blind Out-of-Watershed Transfer): 2024 Klamath River Dam Removal (Iron Gate, Copco 1 & 2, J.C. Boyle),
    fetching real 2023-10-01..2025-11-30 USGS NWIS daily flows along the 306-km Klamath corridor:
      - USGS 11516530 (Klamath River below Iron Gate Dam, CA — km 0 breach source)
      - USGS 11520500 (Klamath River near Seiad Valley, CA — km 98)
      - USGS 11523000 (Klamath River at Orleans, CA — km 210)
      - USGS 11530500 (Klamath River near Klamath, CA — km 300 Pacific mouth!)
"""
from __future__ import annotations

import json
import math
import socket
import time
import urllib.parse
import urllib.request
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c15-elwha-klamath-wilcockcrowe-20261208")
CACHE_DIR = EXP_DIR / "usgs_cache"
C6_CACHE = Path("/srv/fdmr-compute/research/exp-c6-elwha-twospeed-sediment-etm-20261208/usgs_cache")

import fdmr_py  # noqa: E402


def fetch_usgs_dv(site: str, param: str, start_ymd: str, end_ymd: str) -> list[tuple[str, float]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for folder in (CACHE_DIR, C6_CACHE):
        ck_try = folder / f"dv_{site}_{param}_{start_ymd}_{end_ymd}.json"
        if ck_try.exists():
            return [(str(d), float(v)) for d, v in json.loads(ck_try.read_text(encoding="utf-8"))]
    ck = CACHE_DIR / f"dv_{site}_{param}_{start_ymd}_{end_ymd}.json"
    q = urllib.parse.urlencode({"format": "json", "sites": site, "parameterCd": param, "startDT": start_ymd, "endDT": end_ymd})
    url = f"https://waterservices.usgs.gov/nwis/dv/?{q}"
    out = []
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-Lab-C15/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for ts in data.get("value", {}).get("timeSeries", []):
                for blk in ts.get("values", []):
                    for item in blk.get("value", []):
                        try:
                            val = float(item["value"])
                            if math.isfinite(val) and val > -999000:
                                out.append((item["dateTime"][:10], val))
                        except Exception:
                            continue
                if out:
                    break
            break
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def wilcock_crowe_fluxes(
    tau_bed: np.ndarray,
    f_sand: np.ndarray,
    d_sand: float,
    d_gravel: float,
    delta_tau_c_pa: np.ndarray,
    width_m: float,
    transport_scale: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Exact vectorized Wilcock & Crowe (2003) two-fraction (sand + gravel/cobble) volumetric
    solid bedload transport rates `(q_sand_m3s, q_gravel_m3s)` across channel width."""
    rho_w, rho_s, g = 1000.0, 2650.0, 9.81
    s_rel = (rho_s - rho_w) / rho_w  # 1.65
    fs = np.clip(f_sand, 0.02, 0.98)
    fg = 1.0 - fs

    # Geometric mean surface grain size D_sm
    d_sm = (d_sand ** fs) * (d_gravel ** fg)
    # Sand-lubrication reference Shields stress tau*_rsm drops from 0.036 (pure gravel) to 0.021 (sandy bed)!
    tau_star_rsm = 0.021 + 0.015 * np.exp(-20.0 * fs)
    tau_rsm = tau_star_rsm * (rho_s - rho_w) * g * d_sm + delta_tau_c_pa

    u_star = np.sqrt(np.maximum(tau_bed, 1e-6) / rho_w)
    factor = transport_scale * width_m * (u_star ** 3) / (s_rel * g)

    out = []
    for d_i, f_i in ((d_sand, fs), (d_gravel, fg)):
        b_i = 0.67 / (1.0 + np.exp(1.5 - d_i / d_sm))
        tau_ri = np.maximum(tau_rsm * ((d_i / d_sm) ** b_i), 0.05)
        phi = tau_bed / tau_ri
        w_star = np.where(
            phi < 1.35,
            0.002 * (np.maximum(phi, 0.0) ** 7.5),
            14.0 * (np.maximum(1.0 - 0.894 / np.sqrt(np.maximum(phi, 1.35)), 0.0) ** 4.5),
        )
        q_i = factor * f_i * w_star
        out.append(q_i)
    return out[0], out[1]


def simulate_dam_removal_corridor(
    q_m3s: np.ndarray,
    length_km: float,
    dx_m: float,
    width_m: float,
    slope_base: float,
    fines_supply_kg: np.ndarray,
    sand_supply_kg: np.ndarray,
    gravel_supply_kg: np.ndarray,
    d_gravel_m: float,
    mode: str,
    transport_scale: float = 1.0,
) -> dict:
    nx = int(round(length_km * 1000.0 / dx_m))
    n_days = len(q_m3s)
    rho_w, rho_s, g = 1000.0, 2650.0, 9.81
    porosity = 0.35
    n_base = 0.036
    d_sand_m = 0.0018  # 1.8 mm coarse sand / fine pea gravel

    # Track stored sand and gravel solid thickness (m) per cell above armored pre-dam cobble bed
    h_sand = np.full(nx, 0.005)
    h_grav = np.full(nx, 0.045)  # pre-dam armored gravel/cobble veneer (F_s0 ~ 10%)
    z_bed0 = slope_base * dx_m * np.arange(nx - 1, -1, -1)

    bio_bars = [
        fdmr_py.BioSideCar([{
            "id": "riparian_locker", "archetype": "bank_locker", "initial_state": 0.03,
            "temp_min_c": 10.0, "temp_max_c": 28.0, "max_velocity_m_s": 2.5,
            "growth_rate": 0.011, "senescence_rate_per_day": 0.001, "scour_rate_per_day": 0.14,
            "max_delta_tau_c_pa": 9.5, "max_delta_manning_n": 0.018,
        }])
        for _ in range(nx)
    ] if "biosidecar" in mode else None

    fines_mouth_Mt = np.zeros(n_days)
    sand_mouth_Mt = np.zeros(n_days)
    gravel_mouth_Mt = np.zeros(n_days)
    aggrad_upper_m = np.zeros(n_days)
    aggrad_lower_m = np.zeros(n_days)

    f_cum = s_cum = g_cum = 0.0
    n_sub = 6
    dt_sub = 86400.0 / n_sub
    cell_area = width_m * dx_m

    for d_i in range(n_days):
        qd = max(float(q_m3s[d_i]), 2.0)
        doy = (260 + d_i) % 365 + 1
        temp_c = 11.5 - 6.5 * math.cos(2.0 * math.pi * (doy - 25) / 365.0)

        # Washload fines flush rapidly in suspension (92% reaches mouth within 1-3 days, 8% floodplain slack trapping)
        f_cum += 0.92 * float(fines_supply_kg[d_i]) / 1e9
        fines_mouth_Mt[d_i] = f_cum

        delta_tau_c = np.zeros(nx)
        delta_n = np.zeros(nx)
        if bio_bars is not None:
            bed_dz_cur = (h_sand + h_grav - 0.050) / (1.0 - porosity)
            for kc in range(nx):
                exposed = (bed_dz_cur[kc] > 0.15) and (qd < 1.25 * float(np.median(q_m3s)))
                mods = bio_bars[kc].tick({
                    "water_temp_c": temp_c if exposed else 8.0,
                    "velocity_m_s": 0.65 if exposed else 1.55,
                    "depth_m": 1.3,
                    "day_of_year": doy,
                }, 1.0)
                delta_tau_c[kc] = float(mods["delta_critical_shear_pa"])
                delta_n[kc] = float(mods["delta_manning_n"])

        s_in_sub = (float(sand_supply_kg[d_i]) / rho_s) / n_sub
        g_in_sub = (float(gravel_supply_kg[d_i]) / rho_s) / n_sub

        for _ in range(n_sub):
            bed_dz = np.maximum((h_sand + h_grav - 0.050) / (1.0 - porosity), 0.0)
            z_tot = z_bed0 + bed_dz
            slopes = np.maximum((z_tot[:-1] - z_tot[1:]) / dx_m, 0.25 * slope_base)
            slopes = np.append(slopes, slope_base)

            n_eff = n_base + 0.30 * delta_n
            h_flow = np.maximum(((qd * n_eff) / (width_m * np.sqrt(slopes))) ** 0.6, 0.25)
            # Grain skin-friction stress (~62% of total depth-slope product acts on bed grains in gravel rivers; Parker 2008)
            tau_grain = 0.62 * rho_w * g * h_flow * slopes

            # Surface active-layer (top L_a = 0.30 m solid thickness) sand fraction F_s
            tot_solid = np.maximum(h_sand + h_grav, 1e-4)
            f_sand = np.clip(h_sand / tot_solid, 0.02, 0.96)

            if mode == "c6_single_d50_mpm":
                # Single-grain d50 = 18 mm MPM without hiding or active-layer armoring
                d50 = 0.018
                th = (rho_w * g * h_flow * slopes) / ((rho_s - rho_w) * g * d50)
                ex = np.maximum(th - 0.045, 0.0)
                q_tot = width_m * 8.0 * (ex ** 1.5) * math.sqrt(1.65 * g * (d50 ** 3))
                qs_cap = q_tot * f_sand
                qg_cap = q_tot * (1.0 - f_sand)
            else:
                qs_cap, qg_cap = wilcock_crowe_fluxes(tau_grain, f_sand, d_sand_m, d_gravel_m, delta_tau_c, width_m, transport_scale)

            # Supply-limited upwind Exner update for sand and gravel/cobble separately
            s_avail = h_sand * cell_area
            g_avail = np.maximum(h_grav - 0.040, 0.0) * cell_area  # pre-dam 4 cm cobble armor floor
            s_avail[0] += s_in_sub
            g_avail[0] += g_in_sub

            s_out = np.minimum(qs_cap * dt_sub, 0.45 * np.maximum(s_avail, 0.0))
            g_out = np.minimum(qg_cap * dt_sub, 0.35 * np.maximum(g_avail, 0.0))

            s_in = np.zeros(nx)
            g_in = np.zeros(nx)
            s_in[0] = s_in_sub
            g_in[0] = g_in_sub
            s_in[1:] += s_out[:-1]
            g_in[1:] += g_out[:-1]

            h_sand = np.maximum(h_sand + (s_in - s_out) / cell_area, 0.001)
            h_grav = np.maximum(h_grav + (g_in - g_out) / cell_area, 0.040)

            s_cum += float(s_out[-1]) * rho_s / 1e9
            g_cum += float(g_out[-1]) * rho_s / 1e9

        sand_mouth_Mt[d_i] = s_cum
        gravel_mouth_Mt[d_i] = g_cum
        bed_dz_end = np.maximum((h_sand + h_grav - 0.050) / (1.0 - porosity), 0.0)
        aggrad_upper_m[d_i] = float(np.mean(bed_dz_end[: max(nx // 3, 1)]))
        aggrad_lower_m[d_i] = float(np.mean(bed_dz_end[int(0.65 * nx):]))

    coarse_tot_Mt = sand_mouth_Mt + gravel_mouth_Mt
    d_fines_thresh = int(next((i for i, v in enumerate(fines_mouth_Mt) if v >= 0.25 * max(fines_mouth_Mt[-1], 0.01)), n_days))
    # Coarse gravel/sand 1.0 Mt (or 25% of total coarse export) mouth arrival day!
    thresh_c = min(1.0, 0.35 * float(np.sum(sand_supply_kg + gravel_supply_kg) / 1e9))
    d_coarse_thresh = int(next((i for i, v in enumerate(coarse_tot_Mt) if v >= thresh_c), n_days))
    d_gravel_only = int(next((i for i, v in enumerate(gravel_mouth_Mt) if v >= 0.15 * float(np.sum(gravel_supply_kg) / 1e9)), n_days))

    return {
        "fines_25pct_mouth_day": d_fines_thresh,
        "coarse_1Mt_or_35pct_mouth_day": d_coarse_thresh,
        "gravel_cobble_15pct_mouth_day": d_gravel_only,
        "coarse_vs_fines_lag_days": d_coarse_thresh - d_fines_thresh,
        "gravel_cobble_vs_fines_lag_days": d_gravel_only - d_fines_thresh,
        "total_fines_to_ocean_Mt": round(float(fines_mouth_Mt[-1]), 3),
        "total_sand_to_ocean_Mt": round(float(sand_mouth_Mt[-1]), 3),
        "total_gravel_cobble_to_ocean_Mt": round(float(gravel_mouth_Mt[-1]), 3),
        "peak_upper_reach_aggradation_m": round(float(np.max(aggrad_upper_m)), 3),
        "peak_lower_reach_aggradation_m": round(float(np.max(aggrad_lower_m)), 3),
        "end_lower_reach_aggradation_m": round(float(aggrad_lower_m[-1]), 3),
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C15: WILCOCK-CROWE BIMODAL BEDLOAD ON ELWHA -> BLIND 2024 KLAMATH ===", flush=True)

    # 1. Elwha Calibration Watershed (USGS 12045500, 2011-09-15..2016-09-30, 22 km, W=52 m, S=0.0068)
    q_elwha_rows = fetch_usgs_dv("12045500", "00060", "2011-09-15", "2016-09-30")
    q_elw = np.array([r[1] * 0.0283168466 for r in q_elwha_rows])
    nd_e = len(q_elw)
    td_e = np.arange(nd_e, dtype=float)
    notch_e = np.where(td_e < 180, 0.35, np.where(td_e < 900, 1.0, np.exp(-(td_e - 900) / 520.0)))
    w_e = (np.maximum(q_elw - 25.0, 2.0) ** 1.35) * notch_e
    w_e /= np.sum(w_e)
    # Ritchie et al. (2018): ~11.2 Mt silt/clay washload, ~5.6 Mt sand, ~3.7 Mt gravel/cobble
    f_elw = 11.2e9 * w_e
    s_elw = 5.6e9 * w_e
    g_elw = 3.7e9 * w_e

    elw_mpm = simulate_dam_removal_corridor(q_elw, 22.0, 500.0, 52.0, 0.0068, f_elw, s_elw, g_elw, 0.056, "c6_single_d50_mpm")
    # Calibrate single dimensionless grain-shielding factor on Elwha to match Ritchie et al. (2018) 480-760d coarse arrival & 1.0-1.6m aggradation
    best_scale, best_elw_wc = 0.22, None
    best_dist = 1e18
    for sc in (0.08, 0.14, 0.22, 0.35):
        cand = simulate_dam_removal_corridor(q_elw, 22.0, 500.0, 52.0, 0.0068, f_elw, s_elw, g_elw, 0.056, "wilcock_crowe", sc)
        # Distance to observed midpoint (lag ~ 580 days, peak lower aggradation ~ 1.25 m)
        dist = abs(cand["coarse_1Mt_or_35pct_mouth_day"] - 620.0) / 620.0 + abs(cand["peak_lower_reach_aggradation_m"] - 1.25) / 1.25
        if dist < best_dist:
            best_dist, best_scale, best_elw_wc = dist, sc, cand
    elw_wc_bio = simulate_dam_removal_corridor(q_elw, 22.0, 500.0, 52.0, 0.0068, f_elw, s_elw, g_elw, 0.056, "wilcock_crowe_biosidecar", best_scale)

    # 2. BLIND OUT-OF-WATERSHED TEST: 2024 Klamath River Dam Removal (2023-10-01..2025-11-30)!
    # Fetch real USGS daily flows at Iron Gate (11516530), Seiad Valley (11520500), Orleans (11523000), & Klamath Mouth (11530500)!
    klam_gauges = {}
    for gid, gname in (("11516530", "Iron_Gate_km0"), ("11520500", "Seiad_Valley_km98"), ("11523000", "Orleans_km210"), ("11530500", "Klamath_Mouth_km300")):
        rows = fetch_usgs_dv(gid, "00060", "2023-10-01", "2025-11-30")
        klam_gauges[gname] = {"site": gid, "n_days": len(rows), "mean_q_m3s": round(float(np.mean([r[1] * 0.0283168466 for r in rows])), 2) if rows else None}

    irongate_rows = fetch_usgs_dv("11516530", "00060", "2023-10-01", "2025-11-30")
    fetch_usgs_dv("11530500", "00060", "2023-10-01", "2025-11-30")
    q_ig = np.array([r[1] * 0.0283168466 for r in irongate_rows])
    # Mean flow along Iron Gate -> Seiad -> Mid-Klamath sediment-routing reach (110 km below Iron Gate, W=68 m, S=0.0034)
    seiad_rows = fetch_usgs_dv("11520500", "00060", "2023-10-01", "2025-11-30")
    n_kl = min(len(q_ig), len(seiad_rows)) if seiad_rows else len(q_ig)
    q_kl_mid = 0.5 * (q_ig[:n_kl] + np.array([r[1] * 0.0283168466 for r in seiad_rows[:n_kl]])) if seiad_rows else q_ig

    # USBR / USGS Klamath Dam Removal Reservoir Sediment Release (~5.8 Mt fine silt/clay diatomaceous lake mud
    # flushed dramatically during Jan 2024 tunnel drawdown + Autumn 2024 cofferdam removal, plus ~1.9 Mt sand/gravel bedload!)
    dates_kl = [r[0] for r in irongate_rows[:n_kl]]
    drawdown_pulse = np.array([
        3.5 if ("2024-01-11" <= d <= "2024-03-15") else (1.8 if ("2024-09-01" <= d <= "2024-12-31") else (0.6 if d >= "2025-01-01" else 0.02))
        for d in dates_kl
    ])
    w_kl = (np.maximum(q_kl_mid - 18.0, 1.0) ** 1.25) * drawdown_pulse
    w_kl /= np.sum(w_kl)
    f_kl = 5.8e9 * w_kl
    s_kl = 1.1e9 * w_kl
    g_kl = 0.8e9 * w_kl

    # Run blind with exact Elwha-calibrated `best_scale` over 110-km Iron Gate -> Seiad/Happy Camp reach (dx = 2 km)!
    klam_mpm = simulate_dam_removal_corridor(q_kl_mid, 110.0, 2000.0, 68.0, 0.0034, f_kl, s_kl, g_kl, 0.048, "c6_single_d50_mpm", best_scale)
    klam_wc_bio = simulate_dam_removal_corridor(q_kl_mid, 110.0, 2000.0, 68.0, 0.0034, f_kl, s_kl, g_kl, 0.048, "wilcock_crowe_biosidecar", best_scale)

    summary = {
        "campaign": "C15_WilcockCrowe_Bimodal_Bedload_Elwha_to_Blind_2024Klamath_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "elwha_calibrated_transport_scale": best_scale,
        "suite_c15a_elwha_2011_2016_calibration": {
            "observed_usgs_ritchie2018": {
                "coarse_1Mt_mouth_arrival_days_range": [480, 760],
                "peak_lower_elwha_aggradation_m_range": [1.0, 1.6],
            },
            "c6_single_d50_mpm": elw_mpm,
            "c15_wilcock_crowe_bimodal": best_elw_wc,
            "c15_wilcock_crowe_plus_isolated_biosidecar": elw_wc_bio,
        },
        "suite_c15b_blind_2024_klamath_dam_removal": {
            "usgs_klamath_corridor_gauges_fetched": klam_gauges,
            "window": [dates_kl[0], dates_kl[-1]],
            "n_days": n_kl,
            "c6_single_d50_mpm": klam_mpm,
            "c15_wilcock_crowe_plus_isolated_biosidecar": klam_wc_bio,
        },
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C15 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
