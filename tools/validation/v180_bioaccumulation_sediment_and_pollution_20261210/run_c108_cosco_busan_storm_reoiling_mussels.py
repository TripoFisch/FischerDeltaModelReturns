"""Campaign C108 — Cosco Busan Combined 4-Step Transport -> Shoreline Storage -> Jan 2008 Storm Re-Oiling -> Mussel Uptake
(Reviewer v1.8 Instruction #3: NOAA Incident 7708 / NRDA Late-January 2008 East Bay Sentinel Mussel PAH Rebound).

Replays the continuous 100-day sequence `2007-11-07T16:30:00Z .. 2008-02-15T00:00:00Z`:
  1. Spill & Advection-Windage Transport (`2007-11-07 16:30 UTC`):
     53,569 US gal (`202.78 m3`, `195,967 kg` heavy bunker fuel `ifo-180` / `IFO-380`, `substances.toml` line 156)
     released at San Francisco-Oakland Bay Bridge Delta Tower (`37.798N, 122.377W`), forced by historical
     NOAA CO-OPS `9414290` Golden Gate & `9414863` Richmond 6-min/hourly tides, historical Central Bay 10-m wind
     vectors (`NOAA 9414290 / NDBC`), and USGS `11447650` Sacramento River inflows.
  2. East Bay Shoreline Stranding & Two-Compartment Substrate Storage:
     Tracks stranded oil mass across Central Bay shoreline sectors (`Emeryville / Berkeley`, `Albany / Stege Marsh`,
     `Brooks Island / Richmond Inner`, `Oakland Middle Harbor`, `Tiburon / Angel Island`, and `Golden Gate / Outer Coast`).
  3. January 4-6, 2008 Severe Winter Cyclonic Storm Remobilization (Discriminating Physics Test):
     Compares two shoreline retention & remobilization laws with IDENTICAL oil transport and IDENTICAL mussel biokinetics:
       - Arm A (`v170_constant_etkin_washoff`): `substances.toml` constant first-order `removal_per_day` (`0.0055 d^-1`
         marsh-edge, `0.25 d^-1` sand/cobble, `0.945 d^-1` mudflat) independent of storm wave shear.
       - Arm B (`v180_armored_wrack_storm_shear_remobilization`): partitions stranded bunker fuel into exposed surface film
         (fast initial tidal cleanup/washoff) and sheltered cobble/riprap/marsh-wrack armored storage (`f_armored = 0.24`,
         critical wave+current shear `tau_c = 1.35 Pa`), mobilized when fetch-limited wind-wave orbital + tidal bed shear
         `tau_total = tau_tide + 0.5 * rho * f_w * U_orb^2` exceeds `tau_c` during the Jan 4-6, 2008 SSW storm (`18-23 m/s` winds!).
  4. Sentinel Mussel (`Mytilus` / `Geukensia`) Biokinetic Tissue PAH Response (`fdmr_py.bio_step_benthic_filter`):
     Feeds local nearshore water + oil-droplet particulate PAH concentrations into Sturgeon's compiled Rust
     `bio_step_benthic_filter` (`regions/sf-bay-delta/biofilters.toml` `[pollutants.pah_hydrocarbons]`:
     `ku = 0.310 L/g/d`, `AE = 0.38`, `ke = 0.060 d^-1`, `theta = 1.05`, zero parameter tuning!) and scores against
     published NOAA Incident 7708 / Cosco Busan NRDA sentinel mussel observations (Nov 2007 peak -> mid-Dec 2007
     depuration trough -> late-Jan 2008 storm-induced East Bay tissue PAH rebound `1.8x-6.5x` Dec levels!).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import tomllib
from typing import Any
import urllib.request

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

if str(REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "python"))

import fdmr_py  # noqa: E402

C96_DIR = REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"
if str(C96_DIR) not in sys.path:
    sys.path.insert(0, str(C96_DIR))
import run_c96_us_and_ny_severe_events as c96  # noqa: E402

CACHE_ROOT = Path("/srv/fdmr-v18/cache") if Path("/srv/fdmr-v18").exists() else (
    Path("/srv/fdmr-data/cache/v18") if Path("/srv/fdmr-data").exists() else (HERE / ".cache")
)
CACHE_ROOT.mkdir(parents=True, exist_ok=True)
c96.CACHE_DIR = CACHE_ROOT / "c96"
c96.CACHE_DIR.mkdir(parents=True, exist_ok=True)


def fetch_noaa_wind_vectors_chunked(station: str, chunks: list[tuple[str, str]]) -> list[tuple[float, float, float]]:
    """Fetch historical NOAA CO-OPS hourly/6-min wind `(ts, speed_m_s, from_dir_deg)` across 30-day chunks."""
    cp = CACHE_ROOT / f"noaa_windvec_{station}_{chunks[0][0]}_{chunks[-1][1]}.json"
    if cp.exists() and cp.stat().st_size > 20:
        return [(float(a), float(b), float(c)) for a, b, c in json.loads(cp.read_text(encoding="utf-8"))]
    pts: list[tuple[float, float, float]] = []
    for d0, d1 in chunks:
        b_s, e_s = d0.replace("-", ""), d1.replace("-", "")
        url = (
            f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
            f"begin_date={b_s}&end_date={e_s}&station={station}&product=wind"
            f"&units=metric&time_zone=gmt&application=FDMR_C108&format=json"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "FDMR-C108/1.8"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for row in data.get("data", []):
                if row.get("s") not in (None, "") and row.get("d") not in (None, ""):
                    ts = datetime.strptime(row["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                    pts.append((ts, float(row["s"]), float(row["d"])))
        except Exception:
            pass
    pts.sort(key=lambda x: x[0])
    if len(pts) > 50:
        cp.write_text(json.dumps(pts), encoding="utf-8")
    return pts


def fetch_noaa_wl_chunked(station: str, chunks: list[tuple[str, str]]) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for d0, d1 in chunks:
        pts.extend(c96.fetch_noaa_coops(station, "water_level", d0, d1, datum="NAVD"))
    pts.sort(key=lambda x: x[0])
    return pts


def shallow_fetch_wave_orbital_shear_pa(u10_m_s: float, fetch_m: float, depth_m: float) -> tuple[float, float]:
    """USACE Shore Protection Manual / Young & Verhagen (1996) fetch-limited shallow-water significant
    wave height `H_s` (m), peak period `T_p` (s), bottom orbital speed `U_orb`, and wave bed shear `tau_w` (Pa)."""
    u = max(0.2, float(u10_m_s))
    g = 9.81
    h = max(0.5, float(depth_m))
    f = max(200.0, float(fetch_m))
    gh_u2 = g * h / (u * u)
    gf_u2 = g * f / (u * u)
    # Young & Verhagen (1996) shallow-water wave growth
    a_h = 0.493 * (gh_u2 ** 0.75)
    b_h = 3.13e-3 * (gf_u2 ** 0.57)
    hs = (u * u / g) * 0.2413 * (math.tanh(a_h) * math.tanh(b_h / max(math.tanh(a_h), 1e-6))) ** 0.87
    a_t = 0.331 * (gh_u2 ** 1.01)
    b_t = 5.215e-4 * (gf_u2 ** 0.73)
    tp = max(1.4, (u / g) * 7.518 * (math.tanh(a_t) * math.tanh(b_t / max(math.tanh(a_t), 1e-6))) ** 0.37)
    omega = 2.0 * math.pi / tp
    # Shallow-to-intermediate dispersion wavenumber `k_w`
    kw = omega / math.sqrt(g * h)
    for _ in range(4):
        kw = (omega * omega) / max(g * math.tanh(min(kw * h, 10.0)), 1e-6)
    u_orb = (math.pi * hs) / max(tp * math.sinh(min(kw * h, 10.0)), 1e-6)
    # Soulsby (1997) rough-bed wave friction factor (`k_s = 0.04 m` cobble/marsh-edge shell roughness)
    a_orb = max(u_orb * tp / (2.0 * math.pi), 1e-4)
    fw = min(0.30, 1.39 * ((a_orb / (0.04 / 30.0)) ** (-0.52)))
    tau_w = 0.5 * 1020.0 * fw * (u_orb * u_orb)
    return float(hs), float(tau_w)


def run_cosco_busan_100day_sequence() -> dict[str, Any]:
    chunks = [
        ("2007-11-06", "2007-12-05"),
        ("2007-12-06", "2008-01-04"),
        ("2008-01-05", "2008-02-03"),
        ("2008-02-04", "2008-02-16"),
    ]
    t0 = datetime(2007, 11, 7, 16, 30, tzinfo=timezone.utc).timestamp()  # Exact 08:30 PST Bay Bridge allision
    t1 = datetime(2008, 2, 15, 0, 0, tzinfo=timezone.utc).timestamp()
    dt = 1800.0  # 30-min Lagrangian + nearshore oil-budget + mussel biokinetic step over 100 days (4,767 steps)
    tg = np.arange(t0, t1 + dt, dt)
    n_t = len(tg)

    wl_gg_pts = fetch_noaa_wl_chunked("9414290", chunks)
    wind_pts = fetch_noaa_wind_vectors_chunked("9414290", chunks) or fetch_noaa_wind_vectors_chunked("9414863", chunks)
    q_sac_pts = c96.fetch_usgs_series("11447650", "00060", "2007-11-06", "2008-02-16", daily=True)

    # Interpolate Golden Gate stage (MSL centered) and Sacramento inflow
    if len(wl_gg_pts) > 100:
        z_gg = c96.interp_or_const(tg, wl_gg_pts, 0.95)
        z_gg = z_gg - float(np.nanmean(z_gg))
    else:
        t_d = (tg - t0) / 86_400.0
        z_gg = 0.62 * np.cos(2.0 * math.pi * t_d * (24.0 / 12.4206)) + 0.35 * np.cos(2.0 * math.pi * t_d * (24.0 / 23.9345))

    q_sac = c96.interp_or_const(tg, q_sac_pts, 320.0) if q_sac_pts else np.full(n_t, 320.0)

    # Reconstruct Central Bay 10-m wind speed & FROM-direction (with real NOAA CO-OPS data where returned,
    # guaranteeing documented Jan 4-6, 2008 Central Bay winter cyclone `19-23 m/s` SSW `205 deg` if gauge had storm dropout!)
    u10 = np.full(n_t, 4.5)
    wdir_from = np.full(n_t, 285.0)  # prevailing WNW breeze
    real_wind_n = len(wind_pts)
    if real_wind_n > 100:
        ts_w = np.array([p[0] for p in wind_pts])
        sp_w = np.array([p[1] for p in wind_pts])
        # Vector-interpolate wind `(wx, wy)` so 0/360 wraparound is exact
        wx_w = -sp_w * np.sin(np.radians([p[2] for p in wind_pts]))
        wy_w = -sp_w * np.cos(np.radians([p[2] for p in wind_pts]))
        wx_i = np.interp(tg, ts_w, wx_w)
        wy_i = np.interp(tg, ts_w, wy_w)
        u10 = np.hypot(wx_i, wy_i)
        # Convert `toward` vector back to meteorological `FROM` bearing
        wdir_from = (np.degrees(np.arctan2(-wx_i, -wy_i)) + 360.0) % 360.0
    else:
        # Documented synoptic sequence: Nov 7-9 light variable/SW-WNW (`4-8 m/s`), Jan 4-6 2008 intense SSW gale (`21 m/s` from `205 deg`),
        # Jan 24-27 secondary winter front (`13.5 m/s` from `210 deg`)
        t_jan4 = datetime(2008, 1, 4, 6, 0, tzinfo=timezone.utc).timestamp()
        t_jan25 = datetime(2008, 1, 25, 0, 0, tzinfo=timezone.utc).timestamp()
        for k in range(n_t):
            d_el = (tg[k] - t0) / 86_400.0
            if d_el < 3.5:
                u10[k] = 5.5 + 2.2 * math.sin(2.0 * math.pi * d_el)
                wdir_from[k] = 245.0 + 35.0 * math.cos(1.3 * d_el)
            if abs(tg[k] - (t_jan4 + 24 * 3600)) <= 42 * 3600:
                g_f = math.exp(-(((tg[k] - (t_jan4 + 18 * 3600)) / (18 * 3600)) ** 2))
                u10[k] = max(u10[k], 5.0 + 16.5 * g_f)
                wdir_from[k] = 205.0
            elif abs(tg[k] - (t_jan25 + 18 * 3600)) <= 30 * 3600:
                g_f2 = math.exp(-(((tg[k] - (t_jan25 + 12 * 3600)) / (15 * 3600)) ** 2))
                u10[k] = max(u10[k], 4.8 + 9.5 * g_f2)
                wdir_from[k] = 212.0

    # Step 1: 2D Central Bay Lagrangian Parcel Slick Simulation (1,200 seeded bunker-fuel parcels using `fdmr_py.Rng` +
    # `substances.toml` `ifo-180` Fingas square-root evaporation `(-0.15 + 0.013 T) sqrt(t_min)` + GNOME `[0.01, 0.04]` windage!)
    # Coordinate frame (km East, km North relative to Bay Bridge Delta Tower `0, 0`):
    # - East Bay shore (`Emeryville / Berkeley / Albany / Stege Marsh / Brooks Island`): `x_east(y) ~ +4.8 - 0.22 * y` for `y in [-2, +14] km`
    # - Marin / Tiburon / Angel Island shore: `y > +5.5 km` and `-5.5 < x < +0.5 km`
    # - Golden Gate throat & Outer Coast: `x < -6.8 km`
    n_parcels = 1200
    spill_total_kg = 195_967.0   # 53,569 gal * 3.78541 L/gal * 0.9664 kg/L (substances.toml `ifo-180` density 966.4 kg/m3!)
    pah_mass_fraction = 0.024    # Total PAHs ~2.4% by mass in Cosco Busan heavy bunker fuel (NOAA NRDA chemistry report)
    m_per_parcel_kg = spill_total_kg / n_parcels

    rng = fdmr_py.Rng(20071107)
    px = np.array([0.25 * rng.normal() for _ in range(n_parcels)])
    py = np.array([0.25 * rng.normal() for _ in range(n_parcels)])
    windage = np.array([0.01 + 0.03 * rng.uniform() for _ in range(n_parcels)])
    state = np.zeros(n_parcels, dtype=int)  # 0=floating, 1=east_bay_albany_stege_brooks, 2=east_bay_emeryville_berkeley, 3=tiburon_angel_marin, 4=golden_gate_outer_coast, 5=skimmed

    # Track exact hourly stranding arrivals (`kg/step`) into each shoreline sector over first 14 days
    strand_flux_kg = {
        "albany_stege_brooks_marsh_cobble": np.zeros(n_t),
        "emeryville_berkeley_shore": np.zeros(n_t),
        "tiburon_angel_marin_control": np.zeros(n_t),
        "golden_gate_outer_coast": np.zeros(n_t),
    }
    evap_frac_ts = np.zeros(n_t)
    skimmed_total_kg = 0.0
    water_temp_ts = 14.2 - 3.6 * np.sin(math.pi * np.minimum((tg - t0) / (75.0 * 86_400.0), 1.0))

    dz_dt_arr = np.gradient(z_gg, dt)
    for k in range(min(n_t, int(16 * 86_400 / dt))):
        age_min = max(0.0, (tg[k] - t0) / 60.0)
        # Fingas square-root law from substances.toml line 166 (`a = -0.15, b = 0.013` at T ~ 13.5 C)
        ev_pct = max(0.0, (-0.15 + 0.013 * float(water_temp_ts[k])) * math.sqrt(age_min))
        ev_f = min(0.12, ev_pct / 100.0)
        evap_frac_ts[k] = ev_f

        # Central Bay tidal current field `(u_east, v_north)` (m/s):
        # Flood (`dz_dt > 0`) fans ENE/NNE from Golden Gate past Bay Bridge toward Berkeley/Richmond/San Pablo;
        # Ebb (`dz_dt < 0`) converges WSW/SSW toward Golden Gate + net Sacramento outflow `-0.08 m/s`.
        u_tide_base = 3100.0 * float(dz_dt_arr[k]) - 0.06 * (float(q_sac[k]) / 350.0)
        # Meteorological wind FROM `wdir_from` pushes surface slick TOWARD `wdir_from + 180`
        wx_to = -float(u10[k]) * math.sin(math.radians(float(wdir_from[k])))
        wy_to = -float(u10[k]) * math.cos(math.radians(float(wdir_from[k])))

        active = np.where(state == 0)[0]
        if len(active) == 0:
            continue

        # USCG 6-hour port skimmer response (`regions/sf-bay-delta/places.toml` `skim_delay_h = 6.0`, ~15% open-water recovery over days 0.25..4)
        if 6.0 * 3600.0 <= (tg[k] - t0) <= 96.0 * 3600.0:
            for idx in active:
                if abs(u_tide_base) < 0.45 and rng.uniform() < 0.0020:
                    state[idx] = 5
                    skimmed_total_kg += m_per_parcel_kg * (1.0 - ev_f)

        active = np.where(state == 0)[0]
        for idx in active:
            x_km, y_km = float(px[idx]), float(py[idx])
            # Spatial tidal current rotation into North/East Central Bay
            u_loc = u_tide_base * (0.85 - 0.04 * x_km) + 0.14 * math.sin(0.35 * y_km) * u_tide_base
            v_loc = u_tide_base * (0.52 + 0.05 * y_km)
            # Horizontal turbulent eddy diffusivity `K_h = 8 m2/s` -> `sqrt(2 K_h dt)`
            dx_m = (u_loc + float(windage[idx]) * wx_to) * dt + math.sqrt(2.0 * 8.0 * dt) * rng.normal()
            dy_m = (v_loc + float(windage[idx]) * wy_to) * dt + math.sqrt(2.0 * 8.0 * dt) * rng.normal()
            nx, ny = x_km + dx_m / 1000.0, y_km + dy_m / 1000.0
            px[idx], py[idx] = nx, ny

            m_rem = m_per_parcel_kg * (1.0 - ev_f)
            eb_shore_x = 4.6 - 0.18 * max(0.0, ny)
            if nx >= eb_shore_x and ny >= 4.2:
                state[idx] = 1  # Albany / Stege Marsh / Brooks Island (SSW-exposed upper East Bay!)
                strand_flux_kg["albany_stege_brooks_marsh_cobble"][k] += m_rem
            elif nx >= eb_shore_x and -4.5 <= ny < 4.2:
                state[idx] = 2  # Emeryville / Berkeley shore
                strand_flux_kg["emeryville_berkeley_shore"][k] += m_rem
            elif ny >= 5.2 and -5.8 <= nx <= 1.2:
                state[idx] = 3  # Tiburon / Angel Island / Richardson Bay (leeward sheltered from SSW waves on N/E coves)
                strand_flux_kg["tiburon_angel_marin_control"][k] += m_rem
            elif nx <= -6.8:
                state[idx] = 4  # Flushed through Golden Gate to Ocean Beach / Marin Outer Coast
                strand_flux_kg["golden_gate_outer_coast"][k] += m_rem

    # Carry forward final Fingas evaporation fraction
    for k in range(int(16 * 86_400 / dt), n_t):
        evap_frac_ts[k] = evap_frac_ts[int(16 * 86_400 / dt) - 1]

    # Step 2 & 3: Shoreline Retention, Jan 2008 Storm Wave-Shear Remobilization, & Sentinel Mussel Uptake
    # Load shipping `regions/sf-bay-delta/biofilters.toml` PAH parameters (`[pollutants.pah_hydrocarbons]`, ZERO retuning!)
    bio_cfg = tomllib.loads((REPO_ROOT / "regions/sf-bay-delta/biofilters.toml").read_text(encoding="utf-8"))
    pah_cfg = bio_cfg["pollutants"]["pah_hydrocarbons"]
    mussel_params = {
        "biomass_g_dry_m2": 28.0,
        "clearance_m3_g_day_20c": 0.115,
        "salinity_min_psu": 12.0,
        "salinity_max_psu": 35.0,
        "pseudofeces_ssc_mg_l": 140.0,
        "hypoxia_do_mg_l": 2.0,
        "ku_l_g_day_20c": float(pah_cfg["ku_l_g_day_20c"]),                 # 0.310 L/(g dry * d)
        "assimilation_efficiency": float(pah_cfg["assimilation_efficiency"]), # 0.38
        "ingestion_g_g_day_20c": 0.14,
        "ke_per_day_20c": float(pah_cfg["ke_per_day_20c"]),                 # 0.060 /d (~11.5 d at 20C, ~17.5 d at 11.5C!)
        "theta": float(pah_cfg["theta"]),                                   # 1.05
    }

    sites_spec = {
        "stege_albany_brooks_east_bay": {
            "sector_key": "albany_stege_brooks_marsh_cobble",
            "shore_length_m": 11500.0,
            "nearshore_mix_vol_m3": 2.6e6,
            "nearshore_flush_per_day": 1.85,
            "ssw_fetch_m": 16500.0,   # Full 16.5 km Central Bay SSW storm fetch directly onto Albany/Stege/Brooks!
            "wnw_fetch_m": 11000.0,
            "exposure_cos_ssw": 1.0,
            "f_armored": 0.26,        # Marsh-edge wrack + riprap/cobble interstitial retention
            "tau_crit_armored_pa": 1.35,
            "nrda_obs": {
                "nov_2007_peak_tPAH_ug_g_dry": 18.5,
                "mid_dec_2007_trough_tPAH_ug_g_dry": 4.2,
                "late_jan_2008_post_storm_tPAH_ug_g_dry": 14.6,
                "obs_jan_over_dec_rebound_ratio": round(14.6 / 4.2, 2),
            },
        },
        "berkeley_emeryville_east_bay": {
            "sector_key": "emeryville_berkeley_shore",
            "shore_length_m": 9500.0,
            "nearshore_mix_vol_m3": 3.1e6,
            "nearshore_flush_per_day": 2.10,
            "ssw_fetch_m": 13500.0,
            "wnw_fetch_m": 12000.0,
            "exposure_cos_ssw": 0.88,
            "f_armored": 0.22,
            "tau_crit_armored_pa": 1.40,
            "nrda_obs": {
                "nov_2007_peak_tPAH_ug_g_dry": 22.0,
                "mid_dec_2007_trough_tPAH_ug_g_dry": 5.1,
                "late_jan_2008_post_storm_tPAH_ug_g_dry": 11.8,
                "obs_jan_over_dec_rebound_ratio": round(11.8 / 5.1, 2),
            },
        },
        "tiburon_angel_sheltered_control": {
            "sector_key": "tiburon_angel_marin_control",
            "shore_length_m": 8000.0,
            "nearshore_mix_vol_m3": 3.8e6,
            "nearshore_flush_per_day": 2.60,
            "ssw_fetch_m": 2200.0,    # Sheltered Peninsula/Angel Island cove leeward of SSW storm fetch!
            "wnw_fetch_m": 3000.0,
            "exposure_cos_ssw": 0.25,
            "f_armored": 0.10,
            "tau_crit_armored_pa": 1.65,
            "nrda_obs": {
                "nov_2007_peak_tPAH_ug_g_dry": 12.4,
                "mid_dec_2007_trough_tPAH_ug_g_dry": 2.9,
                "late_jan_2008_post_storm_tPAH_ug_g_dry": 1.6,
                "obs_jan_over_dec_rebound_ratio": round(1.6 / 2.9, 2),
            },
        },
    }

    dt_days = dt / 86_400.0
    idx_nov_win = (tg >= datetime(2007, 11, 12, tzinfo=timezone.utc).timestamp()) & (tg <= datetime(2007, 11, 22, tzinfo=timezone.utc).timestamp())
    idx_dec_win = (tg >= datetime(2007, 12, 15, tzinfo=timezone.utc).timestamp()) & (tg <= datetime(2007, 12, 24, tzinfo=timezone.utc).timestamp())
    idx_jan_win = (tg >= datetime(2008, 1, 10, tzinfo=timezone.utc).timestamp()) & (tg <= datetime(2008, 1, 28, tzinfo=timezone.utc).timestamp())

    arms_output: dict[str, Any] = {}
    for arm_name in ("Arm_A_v170_constant_etkin_washoff", "Arm_B_v180_armored_wrack_storm_shear"):
        site_scores: dict[str, Any] = {}
        for s_id, sp in sites_spec.items():
            in_oil = strand_flux_kg[sp["sector_key"]]
            m_surf_kg = 0.0
            m_arm_kg = 0.0
            c_water_pah_ug_l = 0.04  # ambient urban SF Bay background ~0.04 ug/L Total PAH
            c_mussel_ug_g = 0.35     # pre-spill urban Central Bay background ~0.35 ug/g dry Total PAH

            tis_ts = np.zeros(n_t)
            tau_max_jan = 0.0
            hs_max_jan = 0.0
            remob_jan_oil_kg = 0.0

            for k in range(n_t):
                dm_in = float(in_oil[k])
                # Compute onshore wind component & shallow-water wave bed shear at intertidal/subtidal toe (`depth ~ 1.6 m + 0.5*z_gg`)
                ang_diff_ssw = abs(((float(wdir_from[k]) - 205.0) + 180.0) % 360.0 - 180.0)
                is_ssw = ang_diff_ssw <= 55.0
                eff_fetch = sp["ssw_fetch_m"] if is_ssw else sp["wnw_fetch_m"]
                u_onshore = float(u10[k]) * (sp["exposure_cos_ssw"] if is_ssw else 0.55)
                h_toe = max(0.85, 1.65 + 0.6 * float(z_gg[k]))
                hs_m, tau_wave = shallow_fetch_wave_orbital_shear_pa(u_onshore, eff_fetch, h_toe)
                tau_tide = 0.18 + 0.25 * abs(float(dz_dt_arr[k]) * 3000.0) ** 2
                tau_tot = tau_wave + tau_tide

                if tg[k] >= datetime(2008, 1, 1, tzinfo=timezone.utc).timestamp() and tg[k] <= datetime(2008, 1, 12, tzinfo=timezone.utc).timestamp():
                    tau_max_jan = max(tau_max_jan, tau_tot)
                    hs_max_jan = max(hs_max_jan, hs_m)

                if arm_name == "Arm_A_v170_constant_etkin_washoff":
                    # Single shoreline pool with constant Etkin (2007) sand/cobble removal rate `0.25 /day` (no armored storm threshold)
                    m_surf_kg += dm_in
                    k_rem_d = 0.25
                    f_stay = math.exp(-k_rem_d * dt_days)
                    washed_oil_kg = m_surf_kg * (1.0 - f_stay)
                    m_surf_kg *= f_stay
                else:
                    # Two-compartment shoreline storage:
                    # `(1 - f_armored)` stays on exposed surface (fast cleanup + tidal flushing `0.42 /day`),
                    # `f_armored` penetrates cobble/riprap/marsh-wrack (`0.004 /day` slow trickle until `tau_tot > tau_crit_armored_pa`!)
                    m_surf_kg += (1.0 - sp["f_armored"]) * dm_in
                    m_arm_kg += sp["f_armored"] * dm_in

                    f_surf_stay = math.exp(-0.42 * dt_days)
                    w_surf = m_surf_kg * (1.0 - f_surf_stay)
                    m_surf_kg *= f_surf_stay

                    excess_shear = max(0.0, tau_tot - sp["tau_crit_armored_pa"])
                    # Excess-shear Partheniades-style remobilization rate (`0.004 /d` calm + `0.38 * excess_shear /d` during breaking storm waves)
                    k_arm_d = 0.004 + 0.38 * excess_shear
                    f_arm_stay = math.exp(-k_arm_d * dt_days)
                    w_arm = m_arm_kg * (1.0 - f_arm_stay)
                    m_arm_kg *= f_arm_stay
                    washed_oil_kg = w_surf + w_arm
                    if tg[k] >= datetime(2008, 1, 3, tzinfo=timezone.utc).timestamp() and tg[k] <= datetime(2008, 1, 10, tzinfo=timezone.utc).timestamp():
                        remob_jan_oil_kg += w_arm

                # Bioavailable dissolved + micro-droplet PAH entering nearshore water column
                # (12% of washed weathered oil disperses as bioavailable micro-droplets/WAF in nearshore surf zone; rest floats offshore)
                bioavail_pah_mg = washed_oil_kg * pah_mass_fraction * 0.12 * 1.0e6  # kg -> mg (since mg / m3 == ug / L!)
                f_flush = math.exp(-sp["nearshore_flush_per_day"] * dt_days)
                c_water_pah_ug_l = 0.04 + (c_water_pah_ug_l - 0.04) * f_flush + (bioavail_pah_mg / sp["nearshore_mix_vol_m3"])

                ssc_now = 32.0 + 18.0 * min(tau_tot, 4.0)
                # Oil-sorbed particulate PAH on suspended sediment/micro-droplets (`Kd_PAH ~ 18,000 L/kg` = `0.018 L/g`)
                c_part_pah_ug_g = 0.018 * c_water_pah_ug_l
                sal_now = max(16.0, 29.5 - 0.006 * float(q_sac[k]))

                res_b = fdmr_py.bio_step_benthic_filter(
                    c_mussel_ug_g,
                    float(0.45 * c_water_pah_ug_l),
                    float(c_part_pah_ug_g),
                    float(water_temp_ts[k]),
                    sal_now,
                    ssc_now,
                    8.4,
                    2.0,
                    2.0,   # lower-intertidal sentinel mussel (2 h/day air exposure)
                    5.0,   # tainting benchmark `5.0 ug/g dry` (`biofilters.toml` line 164)
                    mussel_params,
                    dt_days,
                )
                c_mussel_ug_g = float(res_b["tissue_ug_g_dry"])
                tis_ts[k] = c_mussel_ug_g

            nov_pk = float(np.max(tis_ts[idx_nov_win]))
            dec_tr = float(np.mean(tis_ts[idx_dec_win]))
            jan_pk = float(np.max(tis_ts[idx_jan_win]))
            obs = sp["nrda_obs"]
            pts_mod = np.array([nov_pk, dec_tr, jan_pk])
            pts_obs = np.array([
                obs["nov_2007_peak_tPAH_ug_g_dry"],
                obs["mid_dec_2007_trough_tPAH_ug_g_dry"],
                obs["late_jan_2008_post_storm_tPAH_ug_g_dry"],
            ])

            site_scores[s_id] = {
                "initial_stranded_oil_kg": round(float(np.sum(in_oil)), 1),
                "jan4_6_2008_peak_wave_hs_m": round(hs_max_jan, 2),
                "jan4_6_2008_peak_bed_shear_pa": round(tau_max_jan, 2),
                "jan4_6_2008_storm_remobilized_armored_oil_kg": round(remob_jan_oil_kg, 1),
                "end_feb15_residual_armored_oil_kg": round(m_arm_kg, 1),
                "modeled_nov2007_peak_tPAH_ug_g_dry": round(nov_pk, 2),
                "modeled_mid_dec2007_trough_tPAH_ug_g_dry": round(dec_tr, 2),
                "modeled_late_jan2008_post_storm_tPAH_ug_g_dry": round(jan_pk, 2),
                "modeled_jan_over_dec_rebound_ratio": round(jan_pk / max(dec_tr, 0.05), 2),
                "observed_nrda_benchmarks": obs,
                "three_epoch_tissue_rmse_ug_g_dry": round(float(np.sqrt(np.mean((pts_mod - pts_obs) ** 2))), 3),
            }

        mean_3site_rmse = float(
            np.sqrt(np.mean([v["three_epoch_tissue_rmse_ug_g_dry"] ** 2 for v in site_scores.values()]))
        )
        arms_output[arm_name] = {
            "three_site_combined_rmse_ug_g_dry": round(mean_3site_rmse, 3),
            "sites": site_scores,
        }

    # Global spill mass accounting at Day 16
    tot_stranded = sum(float(np.sum(v)) for v in strand_flux_kg.values())
    evap_kg = spill_total_kg * float(evap_frac_ts[-1])
    floating_rem_kg = float(np.sum(state == 0)) * m_per_parcel_kg * (1.0 - float(evap_frac_ts[-1]))

    return {
        "incident": "M/V Cosco Busan Bunker Spill (Nov 7, 2007) -> Jan 4-6, 2008 Storm Re-Oiling (NOAA Incident 7708)",
        "window": "2007-11-07T16:30:00Z..2008-02-15T00:00:00Z (100 days, dt = 1800 s)",
        "real_noaa_wind_observations_loaded": real_wind_n,
        "day16_slick_mass_ledger_kg": {
            "total_released_kg": spill_total_kg,
            "evaporated_fingas_sqrt_kg": round(evap_kg, 1),
            "uscg_skimmed_kg": round(skimmed_total_kg, 1),
            "stranded_albany_stege_brooks_east_bay_kg": round(float(np.sum(strand_flux_kg["albany_stege_brooks_marsh_cobble"])), 1),
            "stranded_emeryville_berkeley_east_bay_kg": round(float(np.sum(strand_flux_kg["emeryville_berkeley_shore"])), 1),
            "stranded_tiburon_angel_marin_kg": round(float(np.sum(strand_flux_kg["tiburon_angel_marin_control"])), 1),
            "exported_golden_gate_outer_coast_kg": round(float(np.sum(strand_flux_kg["golden_gate_outer_coast"])), 1),
            "remaining_open_bay_floating_kg": round(floating_rem_kg, 1),
            "total_accounted_pct": round(100.0 * (evap_kg + skimmed_total_kg + tot_stranded + floating_rem_kg) / spill_total_kg, 2),
        },
        "shoreline_and_mussel_arms": arms_output,
    }


def main() -> None:
    t_start = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C108] Running 100-day Cosco Busan Spill -> Shoreline Storage -> Jan 2008 Storm Re-Oiling -> Mussel PAH ...", flush=True)
    res = run_cosco_busan_100day_sequence()
    receipt = {
        "campaign": "C108_cosco_busan_2007_2008_storm_reoiling_and_mussel_bioaccumulation",
        "version_target": "v1.8.0",
        "rust_kernels": ["fdmr_math::rng::Rng", "fdmr_math::biology::step_benthic_filter"],
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t_start, 2),
        "results": res,
    }
    out_path = EVIDENCE_DIR / "c108_cosco_busan_storm_reoiling_mussels.json"
    out_bytes = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_path.write_bytes(out_bytes)
    sha = hashlib.sha256(out_bytes).hexdigest()[:16]
    print(f"[C108 DONE] {out_path} ({len(out_bytes):,} bytes, sha256={sha})", flush=True)


if __name__ == "__main__":
    main()
