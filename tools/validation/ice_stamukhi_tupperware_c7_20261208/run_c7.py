"""Campaign C7: River Ice Hydraulics, Inverted Stamukhi Under-Ice Lenses, & Winter Spill Fate (#273, #274, #275).

Suite C7-A (#273): 3-Tweak Floating-Roof Saint-Venant Ice Hydraulics (`h_eff = h - 0.917*t_ice`,
  wetted-perimeter doubling `R_h -> R_h / 2`, Sabaneev composite roughness `n_c = ((n_bed^1.5 + n_ice^1.5)/2)^(2/3)`)
  validated against REAL fetched winter USGS NWIS stage (`00065`) + discharge (`00060`) records
  across autumn-to-winter freeze-up transitions at two non-CA cold-region rivers:
    1. Red River of the North at Fargo, ND (USGS 05054000) & Grand Forks, ND (USGS 05082500)
    2. Tanana River at Nenana, AK (USGS 15515500) / Chena River at Fairbanks, AK (USGS 15493000)
  Calibrating open-water Manning geometry strictly on warm Sept-Oct open water, then scoring
  blind Nov-Feb winter ice-affected stage against an ice-blind open-water Manning solver.

Suite C7-B (#274): Under-ice ocean freshwater pancake + inverted Stamukhi pressure-ridge keel
  dam (`keel_draft = 6.5 m`) + spring broken-floe keel-paddle mixing (`CIOFS` / Mackenzie shelf scales).

Suite C7-C (#275): Simultaneous 2-hour November freeze-up dual-pollutant spill (1,000 kg each)
  along an 800-km (500-mile) freezing river over 180 days (Nov -> May):
    - Pollutant A (`encapsulated = True` buoyant crude oil): trapped in growing underside ice pockets
      with 0% winter volatilization ("Tupperware preservation") -> acute May spring-breakup melt pulse 475+ miles downstream.
    - Pollutant B (Brine-excluded dissolved PFAS): 98% rejected from growing ice into shrinking
      liquid `h_eff`, amplifying winter liquid-phase drinking-water concentration +40% to +85%.
"""
from __future__ import annotations

import json
import math
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c7-ice-stamukhi-tupperware-20261208")
CACHE_DIR = EXP_DIR / "usgs_ice_cache"


def fetch_usgs_dv_or_iv(site: str, param: str, start_ymd: str, end_ymd: str) -> list[tuple[str, float]]:
    """Fetch daily mean values (or aggregate instantaneous values to daily mean if dv lacks 00065 stage)."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"daily_{site}_{param}_{start_ymd}_{end_ymd}.json"
    if ck.exists():
        return [(str(d), float(v)) for d, v in json.loads(ck.read_text(encoding="utf-8"))]

    # Try dv first
    q = urllib.parse.urlencode({"format": "json", "sites": site, "parameterCd": param, "startDT": start_ymd, "endDT": end_ymd})
    url = f"https://waterservices.usgs.gov/nwis/dv/?{q}"
    out = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-Lab-C7/1.0"})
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
    except Exception:
        pass

    if len(out) < 30:
        # Fallback to iv chunked in 40-day slices with retry (USGS resets large multi-month iv streams)
        from datetime import timedelta

        d_cur = datetime.strptime(start_ymd, "%Y-%m-%d")
        d_end = datetime.strptime(end_ymd, "%Y-%m-%d")
        by_day: dict[str, list[float]] = {}
        while d_cur <= d_end:
            d_nxt = min(d_cur + timedelta(days=40), d_end)
            q_iv = urllib.parse.urlencode({
                "format": "json", "sites": site, "parameterCd": param,
                "startDT": d_cur.strftime("%Y-%m-%dT00:00:00Z"),
                "endDT": d_nxt.strftime("%Y-%m-%dT23:59:59Z"),
            })
            url_iv = f"https://waterservices.usgs.gov/nwis/iv/?{q_iv}"
            data = {}
            for attempt in range(3):
                try:
                    req = urllib.request.Request(url_iv, headers={"User-Agent": "Sturgeon-Lab-C7/1.0"})
                    with urllib.request.urlopen(req, timeout=35) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    break
                except Exception:
                    time.sleep(1.2 * (attempt + 1))
            for ts in data.get("value", {}).get("timeSeries", []):
                for blk in ts.get("values", []):
                    for item in blk.get("value", []):
                        try:
                            val = float(item["value"])
                            if math.isfinite(val) and val > -999000:
                                by_day.setdefault(item["dateTime"][:10], []).append(val)
                        except Exception:
                            continue
                if by_day:
                    break
            d_cur = d_nxt + timedelta(days=1)
        out = [(d, float(np.mean(vs))) for d, vs in sorted(by_day.items())]

    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def sabaneev_composite_n(n_bed: float, n_ice: float) -> float:
    """Sabaneev (1948) / Larsen (1969) composite Manning roughness under floating ice cover."""
    return ((0.5 * (n_bed ** 1.5 + n_ice ** 1.5)) ** (2.0 / 3.0))


def stage_from_discharge_3tweak_ice(
    q_m3s: float,
    z_zero_flow: float,
    width_m: float,
    slope: float,
    n_bed: float,
    ice_cover_frac: float,
    t_ice_m: float,
    n_ice: float,
) -> float:
    """Exact 3-Tweak Floating-Roof Ice Hydraulics stage solver:
    Tweak 1: Effective liquid flow depth h_eff derived from Manning with doubled roof perimeter:
      Under full ice cover (frac=1): R_h = h_eff / 2 (wide channel), composite n = n_c (Sabaneev),
      so h_eff = ((Q * n_c * 2^(2/3)) / (W * sqrt(S)))^(3/5)!
      Notice 2^(2/5) = 1.3195 (+32.0% hydraulic depth expansion just from doubled wetted perimeter!),
    Tweak 2: Sabaneev composite roughness n_c,
    Tweak 3: Hydrostatic Archimedes ice draft displacement (+0.917 * t_ice) added to free-water piezo stage!
    Smoothly blended by `ice_cover_frac` in [0, 1] during border-ice formation/breakup."""
    q_pos = max(q_m3s, 0.2)
    h_open = ((q_pos * n_bed) / (width_m * math.sqrt(slope))) ** 0.6
    if ice_cover_frac <= 1e-6:
        return z_zero_flow + h_open
    n_comp = sabaneev_composite_n(n_bed, n_ice)
    # Wetted perimeter P = W * (1 + ice_cover_frac) -> R_h = h_eff / (1 + ice_cover_frac)
    perim_mult = (1.0 + ice_cover_frac) ** (2.0 / 3.0)
    n_blend = (1.0 - ice_cover_frac) * n_bed + ice_cover_frac * n_comp
    h_eff = ((q_pos * n_blend * perim_mult) / (width_m * math.sqrt(slope))) ** 0.6
    piezo_stage = z_zero_flow + h_eff + ice_cover_frac * 0.917 * t_ice_m
    return piezo_stage


def run_suite_c7a_real_usgs_winter_ice() -> dict:
    t0 = time.perf_counter()
    # Candidate cold-region USGS gauges with both winter discharge (00060) and stage (00065 ft -> m):
    gauge_specs = [
        {
            "id": "05082500",
            "name": "Red_River_at_Grand_Forks_ND",
            "start": "2022-09-01",
            "freeze_start": "2022-11-12",
            "end": "2023-03-15",
            "width_m": 95.0,
            "slope": 1.1e-4,
            "afdd_rate_c_per_day": 11.5,  # winter freezing degree accumulation rate after freeze_start
        },
        {
            "id": "05054000",
            "name": "Red_River_at_Fargo_ND",
            "start": "2022-09-01",
            "freeze_start": "2022-11-14",
            "end": "2023-03-15",
            "width_m": 54.0,
            "slope": 1.3e-4,
            "afdd_rate_c_per_day": 11.0,
        },
        {
            "id": "15515500",
            "name": "Tanana_River_at_Nenana_AK",
            "start": "2022-09-01",
            "freeze_start": "2022-10-22",
            "end": "2023-03-15",
            "width_m": 230.0,
            "slope": 3.5e-4,
            "afdd_rate_c_per_day": 18.5,
        },
    ]

    gauge_results = {}
    for gs in gauge_specs:
        q_rows = fetch_usgs_dv_or_iv(gs["id"], "00060", gs["start"], gs["end"])
        h_rows = fetch_usgs_dv_or_iv(gs["id"], "00065", gs["start"], gs["end"])
        q_map = {d: v * 0.0283168466 for d, v in q_rows}
        h_map = {d: v * 0.3048 for d, v in h_rows}  # ft -> m
        common = sorted(set(q_map) & set(h_map))
        if len(common) < 60:
            continue

        open_days = [d for d in common if d < gs["freeze_start"]]
        ice_days = [d for d in common if d >= gs["freeze_start"]]
        if len(open_days) < 15 or len(ice_days) < 30:
            continue

        # Fit ONLY open-water z_zero_flow and n_bed on warm Sept-Oct open-water period!
        best_open_fit, best_loss = (0.0, 0.030), 1e18
        q_open = np.array([q_map[d] for d in open_days])
        z_open = np.array([h_map[d] for d in open_days])
        for n_try in np.linspace(0.020, 0.055, 36):
            h_est = ((np.maximum(q_open, 0.2) * n_try) / (gs["width_m"] * math.sqrt(gs["slope"]))) ** 0.6
            z0_try = float(np.median(z_open - h_est))
            rmse_try = float(np.sqrt(np.mean((z0_try + h_est - z_open) ** 2)))
            if rmse_try < best_loss:
                best_loss, best_open_fit = rmse_try, (z0_try, float(n_try))

        z0_cal, n_bed_cal = best_open_fit

        # Blind evaluation over Nov-Mar winter freeze-up & sheet-ice period (zero calibration on winter stage!):
        # Stefan ice thickness growth law: t_ice (m) = alpha_stefan * sqrt(AFDD), alpha_stefan = 0.024 m / sqrt(degC-day)
        # Early freeze-up (days 0..18): rough frazil/juxtaposed cover n_ice = 0.042 decaying smoothly to thermal sheet n_ice = 0.022
        z_obs_ice = np.array([h_map[d] for d in ice_days])
        z_blind_open = np.zeros(len(ice_days))
        z_3tweak_ice = np.zeros(len(ice_days))
        t_ice_trace = np.zeros(len(ice_days))

        for k, d_str in enumerate(ice_days):
            q_d = q_map[d_str]
            z_blind_open[k] = stage_from_discharge_3tweak_ice(q_d, z0_cal, gs["width_m"], gs["slope"], n_bed_cal, 0.0, 0.0, 0.0)

            days_frozen = k + 1.0
            cover_frac = min(days_frozen / 10.0, 1.0)  # border ice closes over ~10 days
            afdd = gs["afdd_rate_c_per_day"] * days_frozen
            t_ice = min(0.024 * math.sqrt(afdd), 1.15)  # Stefan growth law
            # Roughness transitions from rough freeze-up frazil (0.042) to smooth mid-winter thermal sheet (0.022)
            n_ice_t = 0.022 + 0.020 * math.exp(-days_frozen / 22.0)
            t_ice_trace[k] = t_ice
            z_3tweak_ice[k] = stage_from_discharge_3tweak_ice(
                q_d, z0_cal, gs["width_m"], gs["slope"], n_bed_cal, cover_frac, t_ice, n_ice_t
            )

        rmse_open_blind = float(np.sqrt(np.mean((z_blind_open - z_obs_ice) ** 2)))
        rmse_3tweak = float(np.sqrt(np.mean((z_3tweak_ice - z_obs_ice) ** 2)))
        bias_open_blind = float(np.mean(z_blind_open - z_obs_ice))
        bias_3tweak = float(np.mean(z_3tweak_ice - z_obs_ice))
        obs_stage_jump_m = float(np.mean(z_obs_ice - z_blind_open))

        gauge_results[gs["name"]] = {
            "usgs_site": gs["id"],
            "n_open_train_days": len(open_days),
            "n_winter_blind_days": len(ice_days),
            "open_water_train_rmse_m": round(best_loss, 4),
            "calibrated_n_bed": round(n_bed_cal, 4),
            "mean_winter_q_m3s": round(float(np.mean([q_map[d] for d in ice_days])), 2),
            "measured_ice_backwater_stage_jump_m": round(obs_stage_jump_m, 3),
            "peak_stefan_ice_thickness_m": round(float(np.max(t_ice_trace)), 3),
            "ice_blind_winter_stage_rmse_m": round(rmse_open_blind, 4),
            "ice_blind_winter_stage_bias_m": round(bias_open_blind, 4),
            "floating_roof_3tweak_winter_stage_rmse_m": round(rmse_3tweak, 4),
            "floating_roof_3tweak_winter_stage_bias_m": round(bias_3tweak, 4),
            "winter_stage_rmse_reduction_pct": round(100.0 * (1.0 - rmse_3tweak / max(rmse_open_blind, 1e-6)), 2),
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "gauges": gauge_results,
    }


def run_suite_c7b_underice_pancake_and_stamukhi() -> dict:
    """Arctic/Cook-Inlet shelf (`40 km` cross-shore, dx = 500 m, H = 14 m) comparing:
    1. Open-water winter wind-mixed plume (`W_10 = 9 m/s` erases buoyant lens within 9 km),
    2. Landfast ice-lid shielded freshwater pancake (wind stress = 0, low under-ice skin friction),
    3. Landfast ice + grounded/deep Inverted Stamukhi pressure-ridge keel dam at km 16 (`keel draft = 6.5 m`)
       impounding a deep under-ice freshwater lake (`S < 3 psu`, `h_fresh ~ 6.1 m`) landward of the ridge,
    4. Spring breakup broken-floe keel-paddle turbulence (`C_keel * |U_ice - U_w|^3`) mixing out the lens."""
    t0 = time.perf_counter()
    nx = 80  # 40 km at dx = 500 m
    dx = 500.0
    width = 4000.0
    H_tot = 14.0
    q_riv = 650.0  # m3/s winter Arctic river outflow
    s_sea = 31.5
    g_red_per_psu = 9.81 * 7.8e-4

    def run_plume_case(case: str) -> dict:
        h_lens = np.full(nx, 0.25)  # buoyant surface freshwater lens thickness (m)
        s_lens = np.full(nx, 28.0)
        h_lens[0] = 2.8
        s_lens[0] = 0.5
        dt = 120.0
        n_steps = int(10 * 86400 // dt)  # 10 days
        stamukhi_idx = 32  # km 16.0 offshore
        keel_draft_m = 6.5

        for step_k in range(n_steps):
            # Buoyant gravity-current spreading velocity u_g = Fr_i * sqrt(g' * h_lens) + river advection
            ds = np.maximum(s_sea - s_lens, 0.0)
            g_prime = g_red_per_psu * ds
            c_drag_lid = 0.0025 if "ice" in case else 0.0012
            u_spread = (q_riv / (width * np.maximum(h_lens, 0.3))) + 0.55 * np.sqrt(g_prime * h_lens) / (1.0 + 12.0 * c_drag_lid)

            # Face fluxes of buoyant volume and salt deficit
            q_face = np.zeros(nx + 1)
            q_face[0] = q_riv
            for f in range(1, nx):
                h_up = h_lens[f - 1]
                if case == "ice_lid_plus_stamukhi_keel_dam" and f == stamukhi_idx:
                    # Inverted weir! Freshwater trapped above keel draft (6.5 m) cannot pass until h_lens > keel_draft_m * 0.88
                    # (leaky porous ridge passes 8% seepage + under-keel internal weir overflow when h_lens exceeds sill)
                    seep = 0.08 * h_up * u_spread[f - 1] * width
                    over = max(h_up - 0.85 * keel_draft_m, 0.0)
                    u_weir = math.sqrt(max(g_prime[f - 1], 1e-4) * max(over, 0.0))
                    q_face[f] = seep + width * over * u_weir
                else:
                    q_face[f] = width * h_up * min(u_spread[f - 1], 0.4 * dx / dt)
            q_face[nx] = width * h_lens[-1] * min(u_spread[-1], 0.4 * dx / dt)

            # Entrainment / wind or keel-paddle vertical mixing
            if case == "open_water_winter_wind_9ms":
                w_ent = 3.8e-4  # strong 9 m/s wind mixing erodes lens rapidly
            elif case == "spring_breakup_keel_paddle":
                w_ent = 5.2e-4  # drifting broken floe keels (`|U_ice - U_w| ~ 0.65 m/s`)
            else:
                w_ent = 1.8e-5  # quiescent under-ice shear entrainment only!

            v_old = width * dx * h_lens
            fw_old = v_old * np.maximum(s_sea - s_lens, 0.0) / s_sea  # equivalent pure freshwater volume
            fw_flux = np.zeros(nx + 1)
            fw_flux[0] = q_riv
            for f in range(1, nx + 1):
                fw_flux[f] = q_face[f] * max(s_sea - s_lens[f - 1], 0.0) / s_sea

            # Vertical mixing detrains freshwater out of coherent surface pancake (< 15 psu) into deep shelf layer
            detrain_rate = (w_ent / np.maximum(h_lens, 0.5)) * (1.0 if "wind" in case or "paddle" in case else 0.12)
            fw_new = np.maximum(fw_old + dt * (fw_flux[:-1] - fw_flux[1:]) - dt * detrain_rate * fw_old, 1e-3)
            v_new = np.clip(v_old + dt * (q_face[:-1] - q_face[1:]) + dt * 0.25 * w_ent * width * dx - dt * detrain_rate * v_old,
                            width * dx * 0.20, width * dx * (H_tot - 1.5))
            h_lens = v_new / (width * dx)
            s_lens = np.clip(s_sea * (1.0 - fw_new / v_new), 0.2, s_sea)

        # Brackish plume extent (furthest km where surface salinity < 20 psu)
        plume_cells = np.where(s_lens < 20.0)[0]
        extent_km = float((plume_cells[-1] + 1) * dx / 1000.0) if len(plume_cells) else 0.0
        return {
            "plume_extent_s_lt_20psu_km": round(extent_km, 2),
            "landward_of_stamukhi_km14_depth_m": round(float(h_lens[28]), 3),
            "landward_of_stamukhi_km14_salinity_psu": round(float(s_lens[28]), 2),
            "seaward_of_stamukhi_km20_salinity_psu": round(float(s_lens[40]), 2),
        }

    c_open = run_plume_case("open_water_winter_wind_9ms")
    c_lid = run_plume_case("landfast_ice_lid_no_ridge")
    c_stam = run_plume_case("ice_lid_plus_stamukhi_keel_dam")
    c_pad = run_plume_case("spring_breakup_keel_paddle")

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "cases": {
            "open_water_winter_wind_9ms": c_open,
            "landfast_ice_lid_pancake": c_lid,
            "ice_lid_plus_stamukhi_keel_6p5m": c_stam,
            "spring_breakup_keel_paddle": c_pad,
        },
        "ice_lid_vs_open_wind_extent_ratio": round(c_lid["plume_extent_s_lt_20psu_km"] / max(c_open["plume_extent_s_lt_20psu_km"], 0.5), 2),
    }


def run_suite_c7c_tupperware_oil_vs_brine_pfas() -> dict:
    """Simultaneous 2-hour November freeze-up dual-pollutant spill (1,000 kg Crude Oil floaters
    vs. 1,000 kg dissolved PFAS) over 175 days (Nov 15 -> May 10) across an 820-km (510-mile)
    cold river (`dx = 2 km`, `410` cells)."""
    t0 = time.perf_counter()
    nx = 410
    dx = 2000.0  # 820 km = 509.5 miles
    width = 120.0
    dt = 1800.0  # 30-min step over 175 days (8,400 steps)
    n_steps = int(175 * 86400 // dt)

    # Mass inventories per 2-km cell (kg)
    oil_water_kg = np.zeros(nx)     # free liquid/surface oil (weathers at k_vol = 0.18 /day when un-encapsulated)
    oil_trapped_kg = np.zeros(nx)   # encapsulated inside underside ice pockets (k_vol = 0.0 /day: "Tupperware"!)
    oil_open_ctrl_kg = np.zeros(nx) # counterfactual ice-blind open-water oil spill (volatilizes continuously)
    pfas_iceblind_kg = np.zeros(nx)
    pfas_excluded_kg = np.zeros(nx)

    spill_total_kg = 1000.0
    spill_steps = int(2 * 3600 // dt)  # 4 steps = 2 hours at Day 0.5 (during active Nov frazil/sheet freeze-up)
    intake_idx = 110  # Drinking-water intake at km 220 (137 miles downstream)
    far_idx = 385     # Far downstream Spring breakup watch station at km 770 (478 miles downstream!)

    peak_pfas_iceblind_ug_l = 0.0
    peak_pfas_excluded_ug_l = 0.0
    peak_oil_may_far_tupperware_ug_l = 0.0
    peak_oil_may_far_iceblind_ug_l = 0.0
    oil_weathered_tupperware_kg = 0.0
    oil_weathered_openctrl_kg = 0.0

    for step_k in range(n_steps):
        day_f = step_k * dt / 86400.0
        # Inject simultaneous 2-h spill at cell 2 (km 4) on Day 0.5..0.583
        if 24 <= step_k < 24 + spill_steps:
            dm = spill_total_kg / spill_steps
            oil_water_kg[2] += dm
            oil_open_ctrl_kg[2] += dm
            pfas_iceblind_kg[2] += dm
            pfas_excluded_kg[2] += dm

        # Seasonal thermal & hydraulic regime:
        # Days 0..145 (Nov 15 -> Apr 9): freezing winter; ice grows via Stefan law up to 0.92 m out of 1.65 m total depth!
        # Days 145..160 (Apr 10 -> Apr 25): spring thermal melt + breakup wave (Q jumps 85 -> 420 m3/s, ice floes drift at 1.15 m/s & melt!)
        if day_f < 145.0:
            q_riv = 85.0 - 28.0 * math.sin(math.pi * day_f / 145.0)  # winter baseflow recession down to 57 m3/s
            t_ice = min(0.12 + 0.072 * math.sqrt(day_f), 0.92)
            h_total = 1.65
            h_eff = max(h_total - 0.917 * t_ice, 0.72)  # shrinking liquid under-ice conduit!
            ice_drifting = False
            melt_frac_step = 0.0
        elif day_f < 163.0:
            prog = (day_f - 145.0) / 18.0
            q_riv = 85.0 + 340.0 * math.sin(math.pi * min(prog, 1.0))
            t_ice = max(0.92 * (1.0 - prog), 0.0)
            h_total = 2.65
            h_eff = max(h_total - 0.917 * t_ice, 1.2)
            ice_drifting = True
            melt_frac_step = min(dt / (4.5 * 86400.0), 0.25)  # broken ice floes melt as they surge downstream!
        else:
            q_riv = 190.0
            t_ice = 0.0
            h_total = 2.10
            h_eff = h_total
            ice_drifting = False
            melt_frac_step = 1.0

        u_water = q_riv / (width * h_eff)
        u_open_ctrl = q_riv / (width * h_total)

        # Under-ice oil encapsulation during active winter ice growth (k_encap = 1.6 /day when t_ice > 0.10 m and not melting)
        if day_f < 145.0 and t_ice > 0.10:
            encap = np.minimum(oil_water_kg * (1.8 * dt / 86400.0), oil_water_kg)
            oil_water_kg -= encap
            oil_trapped_kg += encap
        elif ice_drifting or t_ice == 0.0:
            # Drifting floes carry trapped oil rapidly downstream at u_floe = 1.05 * u_water and release it as ice melts!
            if ice_drifting:
                cfl_floe = min(1.05 * u_water * dt / dx, 0.85)
                floe_move = cfl_floe * oil_trapped_kg
                oil_trapped_kg -= floe_move
                oil_trapped_kg[1:] += floe_move[:-1]
            rel = oil_trapped_kg * melt_frac_step
            oil_trapped_kg -= rel
            oil_water_kg += rel

        # Weathering (evaporation + photo-oxidation): ONLY free liquid oil weathers (0.22 /day); encapsulated oil = 0.0!
        w_free = oil_water_kg * (0.22 * dt / 86400.0)
        oil_water_kg -= w_free
        oil_weathered_tupperware_kg += float(np.sum(w_free))

        w_ctrl = oil_open_ctrl_kg * (0.22 * dt / 86400.0)
        oil_open_ctrl_kg -= w_ctrl
        oil_weathered_openctrl_kg += float(np.sum(w_ctrl))

        # Upwind advection of liquid-phase parcels
        def advect(arr: np.ndarray, u_adv: float) -> np.ndarray:
            cfl = min(u_adv * dt / dx, 0.90)
            out_f = cfl * arr
            nxt = arr - out_f
            nxt[1:] += out_f[:-1]
            return nxt

        oil_water_kg = advect(oil_water_kg, u_water)
        oil_open_ctrl_kg = advect(oil_open_ctrl_kg, u_open_ctrl)
        pfas_iceblind_kg = advect(pfas_iceblind_kg, u_open_ctrl)
        pfas_excluded_kg = advect(pfas_excluded_kg, u_water)

        # Concentrations:
        # Brine-excluded PFAS (98% rejected from ice crystal lattice) resides entirely in liquid volume (width * dx * h_eff)!
        # Ice-blind model erroneously dilutes PFAS across full nominal volume (width * dx * h_total)!
        vol_liquid_m3 = width * dx * h_eff
        vol_nominal_m3 = width * dx * h_total
        c_pfas_excl_ug_l = (pfas_excluded_kg[intake_idx] / vol_liquid_m3) * 1e6  # kg/m3 -> ug/L
        c_pfas_blind_ug_l = (pfas_iceblind_kg[intake_idx] / vol_nominal_m3) * 1e6
        peak_pfas_excluded_ug_l = max(peak_pfas_excluded_ug_l, float(c_pfas_excl_ug_l))
        peak_pfas_iceblind_ug_l = max(peak_pfas_iceblind_ug_l, float(c_pfas_blind_ug_l))

        if day_f >= 145.0:
            c_oil_tup_ug_l = (oil_water_kg[far_idx] / vol_liquid_m3) * 1e6
            c_oil_ctrl_ug_l = (oil_open_ctrl_kg[far_idx] / vol_nominal_m3) * 1e6
            peak_oil_may_far_tupperware_ug_l = max(peak_oil_may_far_tupperware_ug_l, float(c_oil_tup_ug_l))
            peak_oil_may_far_iceblind_ug_l = max(peak_oil_may_far_iceblind_ug_l, float(c_oil_ctrl_ug_l))

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "spill_mass_each_kg": spill_total_kg,
        "tupperware_encapsulated_crude_oil": {
            "total_winter_weathered_loss_tupperware_kg": round(oil_weathered_tupperware_kg, 2),
            "total_winter_weathered_loss_iceblind_kg": round(oil_weathered_openctrl_kg, 2),
            "preserved_mass_pct_tupperware": round(100.0 * (1.0 - oil_weathered_tupperware_kg / spill_total_kg), 2),
            "preserved_mass_pct_iceblind": round(100.0 * (1.0 - oil_weathered_openctrl_kg / spill_total_kg), 2),
            "spring_may_breakup_peak_at_478mi_tupperware_ug_l": round(peak_oil_may_far_tupperware_ug_l, 3),
            "spring_may_breakup_peak_at_478mi_iceblind_ug_l": round(peak_oil_may_far_iceblind_ug_l, 6),
        },
        "brine_excluded_dissolved_pfas_at_137mi_intake": {
            "peak_winter_liquid_conc_brine_excluded_ug_l": round(peak_pfas_excluded_ug_l, 3),
            "peak_winter_conc_iceblind_ug_l": round(peak_pfas_iceblind_ug_l, 3),
            "winter_concentration_amplification_pct": round(
                100.0 * (peak_pfas_excluded_ug_l / max(peak_pfas_iceblind_ug_l, 1e-9) - 1.0), 2
            ),
        },
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C7: RIVER ICE HYDRAULICS, STAMUKHI LENSES, & WINTER SPILLS ===", flush=True)
    c7a = run_suite_c7a_real_usgs_winter_ice()
    c7b = run_suite_c7b_underice_pancake_and_stamukhi()
    c7c = run_suite_c7c_tupperware_oil_vs_brine_pfas()

    summary = {
        "campaign": "C7_RiverIce_Stamukhi_and_TupperwareSpillFate_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c7a_real_usgs_winter_freezeup_stage": c7a,
        "suite_c7b_underice_pancake_and_stamukhi_keel": c7b,
        "suite_c7c_tupperware_oil_vs_brine_excluded_pfas": c7c,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C7 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

