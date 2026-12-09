"""Campaign C3: Columbia River Bar Wave-Current Interaction (#263) & Mouth Plume Return (#215/#216).

Driven by real overlapping observations (2026-11-01 to 2026-12-07 UTC, last 45 days NDBC archive):
  - Offshore Pacific Incoming Wave Boundary: NDBC 46029 (Columbia River Bar, 20 NM West, depth ~134 m)
  - Bar / Entrance Validation Buoy: NDBC 46243 / CDIP 162 (Clatsop Spit, depth ~21 m, mouth entrance jet zone)
  - Columbia Estuary Hydraulics: Sturgeon `fdmr_math::saint_venant` on surveyed CUDEM `regions/columbia/tidal.json`
    (`manning = 0.022` from C1/#201), driven by NOAA 9440581 Cape Disappointment (NAVD88), USACE CWMS Bonneville Dam,
    and 8 USGS tributaries, producing time-varying bar-entrance current `U_jet(t)` (positive = flood into estuary,
    negative = opposing ebb jet out over the bar!).

Wave Physics Tested (Conservation of Wave Action Density N = E / sigma along opposing/following current U(x,t)):
  1. `raw_offshore_46029`: Unmodified offshore NDBC 46029 significant wave height `Hs`.
  2. `shoaling_breaking_no_current`: Linear dispersion + bathymetric shoaling (`cg_0 * E_0 = cg_bar * E_bar`)
     + Battjes-Janssen / Miche depth- & steepness-limited breaking (`U(x,t) = 0` everywhere).
  3. `coupled_wave_action_current`: Full Doppler wave-action conservation `(cg + U_proj) * (E / sigma) = const`
     from 134 m offshore (`U = 0`) to the mouth bar (`h_bar`, `U_proj(t) = -U_ebb * cos(theta_wave - theta_jet)`),
     including current-blocking cutoff (`cg -> |U_opp|`), wave-steepness breaking (`k * H_max`), and tidal water-depth
     modulation `h(t) = h_0 + eta(t)`!
  - Strict Temporal Holdout: Calibrate effective jet-core projection factor `alpha_jet` ONLY on Cohort A
    (`2026-11-05` to `2026-11-21`, 16 days) and evaluate 100% BLIND on Cohort B (`2026-11-21` to `2026-12-07`, 16 days),
    reporting overall RMSE, bias, Willmott skill, tidal-modulation correlation (`r` between `Hs_46243 / Hs_46029`
    and ebb speed), and separate scores on **Peak Ebb**, **Peak Flood**, and **Slack** phases!

Also runs Sub-Suite C3-B: Columbia Mouth Plume Return & Alongshore Shelf Transport (`v3` Wells-van Heijst Dipole
+ Wind/Shelf Crossflow across 16 river-discharge x shelf-wind combinations).
"""
from __future__ import annotations

import socket

_orig_getaddrinfo = socket.getaddrinfo


def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_getaddrinfo

import json
import math
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c3-columbia-barwaves-plume-20261208")
REPO_ROOT = Path("/srv/fdmr-compute/fdmr")
WHEEL_C1 = Path("/srv/fdmr-compute/research/exp-c1-multiregion-mixing-speed-20261208/wheel_c1")

sys.path.insert(0, str(WHEEL_C1))
sys.path.insert(1, str(REPO_ROOT / "python"))

from fdmr_adapters import cwms, ndbc, noaa_tides  # noqa: E402
from fdmr_plugins import open_network  # noqa: E402
from fdmr_store import Store, Value  # noqa: E402

G = 9.81
CFS = 0.028316846592
# Columbia mouth jet axis points roughly West-Southwest (outward ebb azimuth ~ 260 deg true; incoming swell MWD 270 deg directly opposes ebb!)
EBB_OUTWARD_DEG = 260.0


def solve_wavenumber(omega: float, h: float, u_proj: float = 0.0) -> tuple[float, float, float, bool]:
    """Solve Doppler-shifted linear dispersion `omega = sigma + k * u_proj`, `sigma = sqrt(g k tanh(k h))`
    for `k > 0`. `u_proj` is current component in wave propagation direction (negative = opposing ebb jet!).
    Returns `(k, sigma, cg, blocked)`."""
    if omega <= 1e-6 or h <= 0.2:
        return 1e-4, omega, math.sqrt(G * max(h, 0.2)), False

    # Check wave-blocking threshold when u_proj < 0: max possible omega(k) = max_k [sqrt(g k tanh(k h)) - k |u_proj|]
    if u_proj < -1e-4:
        # Deep-water blocking limit: cg = g / (2 sigma) = |u_proj| -> sigma_block = g / (2 |u_proj|), omega_max = g / (4 |u_proj|)
        ks = np.geomspace(1e-4, 2.5, 160)
        sigs = np.sqrt(G * ks * np.tanh(ks * h))
        om_grid = sigs + ks * u_proj
        idx_max = int(np.argmax(om_grid))
        if om_grid[idx_max] <= omega:
            # Wave is at/near group-velocity blocking! Clamp at blocking wavenumber where cg + u_proj -> floor
            k_b = float(ks[idx_max])
            sig_b = float(sigs[idx_max])
            kh = min(k_b * h, 50.0)
            n_fac = 0.5 * (1.0 + (2.0 * kh) / max(math.sinh(2.0 * kh), 1e-12))
            cg_b = n_fac * (sig_b / k_b)
            return k_b, sig_b, cg_b, True
        # Bracket in [0, ks[idx_max]]
        k_hi = float(ks[idx_max])
        k_lo = 1e-6
    else:
        k_lo = 1e-6
        k_hi = max((omega * omega / G) * 4.0, 2.0 / h)

    # 30 bisection + Newton steps on monotone branch [k_lo, k_hi]
    for _ in range(32):
        k_mid = 0.5 * (k_lo + k_hi)
        sig = math.sqrt(G * k_mid * math.tanh(min(k_mid * h, 50.0)))
        f_val = sig + k_mid * u_proj - omega
        if f_val < 0.0:
            k_lo = k_mid
        else:
            k_hi = k_mid
    k = 0.5 * (k_lo + k_hi)
    kh = min(k * h, 50.0)
    sig = math.sqrt(G * k * math.tanh(kh))
    n_fac = 0.5 * (1.0 + (2.0 * kh) / max(math.sinh(2.0 * kh), 1e-12))
    cg = n_fac * (sig / k)
    return k, sig, cg, False


def transform_wave_to_bar(
    hs_0: float,
    tp_0: float,
    mwd_from_deg: float,
    h_off: float,
    h_bar: float,
    u_ebb_out_ms: float,
    alpha_jet: float,
    gamma_break: float = 0.60,
) -> tuple[float, float, bool]:
    """Transform offshore wave `(hs_0, tp_0, mwd_from_deg)` at `h_off` (U=0) to Clatsop Spit bar `h_bar`
    with ebb-positive outward river-mouth velocity `u_ebb_out_ms` (positive on ebb, negative on flood).
    Wave propagates toward `(mwd_from_deg + 180) % 360`; outward ebb flows toward `EBB_OUTWARD_DEG` (260 deg).
    Returns `(hs_bar, wavelength_m, blocked)`."""
    t_eff = max(tp_0, 3.5)
    omega = 2.0 * math.pi / t_eff
    k0, sig0, cg0, _ = solve_wavenumber(omega, h_off, 0.0)

    # Projection of mouth current onto wave propagation direction:
    # Wave travels TOWARD wave_to_deg = mwd_from_deg + 180.
    # Outward ebb current travels TOWARD EBB_OUTWARD_DEG (260).
    wave_to_rad = math.radians(mwd_from_deg + 180.0)
    ebb_to_rad = math.radians(EBB_OUTWARD_DEG)
    # If mwd_from = 260 (from WSW), wave_to = 80 (ENE into mouth), cos(80 - 260) = cos(-180) = -1 -> OPPOSING on ebb!
    u_proj = alpha_jet * u_ebb_out_ms * math.cos(wave_to_rad - ebb_to_rad)

    k1, sig1, cg1, blocked = solve_wavenumber(omega, h_bar, u_proj)

    # Conservation of wave action flux: (cg0 + 0) * (E0 / sig0) = max(cg1 + u_proj, cg_floor) * (E1 / sig1)
    # Prevent singular infinity at blocking caustic using physically bounded caustic floor (0.18 * cg0, Akan et al. 2017)
    cg_abs_1 = max(cg1 + u_proj, 0.18 * cg0)
    e_ratio = (cg0 / cg_abs_1) * (sig1 / max(sig0, 1e-6))
    hs_unbroken = hs_0 * math.sqrt(max(e_ratio, 0.05))

    # Miche / Battjes-Janssen combined steepness + depth-induced wave breaking limit on the bar:
    # H_max = (0.142 * 2*pi / k1) * tanh(gamma_break * k1 * h_bar / 0.88)
    wavelength_1 = 2.0 * math.pi / max(k1, 1e-5)
    h_miche = 0.142 * wavelength_1 * math.tanh((gamma_break / 0.88) * k1 * h_bar)
    # Smooth Battjes-Janssen saturation roll-off
    hs_bar = hs_unbroken / math.sqrt(1.0 + (hs_unbroken / max(h_miche, 0.25)) ** 4) ** 0.5
    # Wait: (1 + (H/Hmax)^4)^(-1/4) smoothly saturates at Hmax! Let's use exact L4 norm saturation:
    hs_bar = hs_unbroken / ((1.0 + (hs_unbroken / max(h_miche, 0.25)) ** 4) ** 0.25)
    return hs_bar, wavelength_1, blocked


def _fetch_usgs_batch(sites: list[str], t0: int, t1: int) -> dict[str, list[tuple[int, float]]]:
    s_iso = datetime.fromtimestamp(t0 - 7200, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    e_iso = datetime.fromtimestamp(t1 + 7200, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    q = urllib.parse.urlencode({"format": "json", "sites": ",".join(sites), "parameterCd": "00060", "startDT": s_iso, "endDT": e_iso})
    req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/iv/?{q}", headers={"User-Agent": "SturgeonResearch/1.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        data = json.loads(r.read().decode("utf-8"))
    out: dict[str, list[tuple[int, float]]] = {s: [] for s in sites}
    for ts in data.get("value", {}).get("timeSeries", []):
        code = ts["sourceInfo"]["siteCode"][0]["value"]
        pts = {}
        for blk in ts.get("values", []):
            for v in blk.get("value", []):
                vs = v.get("value")
                if vs in (None, "", "-999999"):
                    continue
                val = float(vs)
                if val >= 0:
                    epoch = int(datetime.fromisoformat(v["dateTime"]).astimezone(timezone.utc).timestamp())
                    pts[epoch] = val * CFS
        if pts:
            out[code] = sorted(pts.items())
    return out


def run_suite_c3a_bar_waves() -> dict:
    t0_wall = time.perf_counter()
    store_path = EXP_DIR / "c3_columbia_waves.sqlite"
    if store_path.exists():
        store_path.unlink()
    store = Store(store_path)

    # 1. Fetch last 45 days of real NDBC buoy met/wave data for Offshore 46029, Bar 46243 (Clatsop Spit), and Canyon 46248
    nd = ndbc.NdbcAdapter(store)
    buoy_counts = {}
    for b_id in ("46029", "46243", "46248"):
        try:
            n_m = nd.fetch_met(b_id)
            buoy_counts[b_id] = n_m
        except Exception as exc:
            buoy_counts[b_id] = f"err: {exc}"

    # Determine overlapping time span of 46029 (offshore) and 46243 (Clatsop Spit bar)
    w_off = store.values("ndbc", "46029", "wave_height", 0, 2**62, present=True)
    w_bar = store.values("ndbc", "46243", "wave_height", 0, 2**62, present=True)
    if len(w_off) < 100 and store.values("ndbc", "46248", "wave_height", 0, 2**62, present=True):
        off_id = "46248"
        w_off = store.values("ndbc", "46248", "wave_height", 0, 2**62, present=True)
    else:
        off_id = "46029"

    t_min = max(w_off[0].t, w_bar[0].t)
    t_max = min(w_off[-1].t, w_bar[-1].t)
    # Run Columbia Saint-Venant network over [t_min - 2d spinup, t_max] (up to 34 days = 32d eval + 2d spinup)
    eval_end = t_max - (t_max % 3600)
    eval_start = max(t_min + 2 * 86_400, eval_end - 30 * 86_400)
    sim_start = eval_start - 2 * 86_400

    # 2. Fetch Columbia hydrodynamic forcing over [sim_start, eval_end]
    nt = noaa_tides.NoaaTidesAdapter(store)
    for st in ("9440581", "9439040"):
        nt.fetch_observed(st, "water_level", sim_start - 7200, eval_end + 7200, datum="NAVD")
        nt.fetch_predictions(st, sim_start - 7200, eval_end + 7200, datum="NAVD")

    cw = cwms.CwmsAdapter(store)
    bon_site = "NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV"
    cw.fetch(bon_site, "discharge", sim_start - 14_400, eval_end + 14_400)
    usgs_sites = ["14243000", "14220500", "14222500", "14142500", "14197900", "14200000", "14202000", "14207500", "14211010"]
    for us, rows in _fetch_usgs_batch(usgs_sites, sim_start, eval_end).items():
        if rows:
            store.put_values("usgs", us, "discharge", "m3/s", [Value(t, v, None) for t, v in rows])

    def series_fn(source, site, quantity, t0_q, t1_q):
        return [(v.t, v.value) for v in store.values(source, site, quantity, int(t0_q), int(t1_q) + 1, present=True)]

    col_dir = REPO_ROOT / "regions/columbia"
    cfg, _ = open_network.load(col_dir, "tidal")
    dt_s = int(cfg["network"]["dt_s"])
    steps = (eval_end - sim_start) // dt_s
    # Use verified physical Columbia roughness n = 0.022 from Campaign C1 (#201)
    drv = open_network.drive(col_dir, "tidal", series_fn, sim_start, steps, manning=0.022)
    sim = open_network.simulate(drv, every=1, channels=True)

    # Extract mouth discharge Q_sea(t) and water level eta_sea(t) at channel 0 ("estuary", sea -> cowlitz)
    # Note: in regions/columbia/tidal.toml, channel "estuary" runs `from = "sea"` `to = "cowlitz"`:
    # positive end_q[:, ch_est, 0] is FLOOD (into estuary from sea), negative is EBB (outward river+tide jet to sea)!
    ch_est = drv.net.channel_ids.index("estuary")
    t_hyd = sim["times"].astype(float)
    q_mouth_flood_pos = sim["end_q"][:, ch_est, 0]
    q_ebb_out = -q_mouth_flood_pos  # positive m3/s during EBB jet!
    # Mouth cross-sectional area between jetties / Clatsop Spit bar (~ 3,200 m width x ~16.5 m mean depth = 52,800 m2;
    # or use surveyed CUDEM first cross-section area!)
    sec0 = drv.net.channels[ch_est][4][0]  # (z_tab, w_tab, p_tab) at mouth!
    cape_series = dict(drv.run.stage)[0]
    z_mouth = np.asarray(cape_series, float)

    def _area_at_z(sec, z_val):
        zt, wt, _ = sec
        if z_val <= zt[0]:
            return 1000.0
        a = 0.0
        for j in range(1, len(zt)):
            if z_val <= zt[j]:
                w_interp = wt[j - 1] + (wt[j] - wt[j - 1]) * (z_val - zt[j - 1]) / (zt[j] - zt[j - 1])
                return a + 0.5 * (wt[j - 1] + w_interp) * (z_val - zt[j - 1])
            a += 0.5 * (wt[j - 1] + wt[j]) * (zt[j] - zt[j - 1])
        return a + wt[-1] * (z_val - zt[-1])

    a_mouth = np.array([max(_area_at_z(sec0, z), 5000.0) for z in z_mouth])
    u_ebb_ms = q_ebb_out / a_mouth  # physical cross-section-mean outward ebb velocity (m/s)!

    # 3. Align hourly/30-min paired observations between Offshore Buoy (off_id) and Bar Buoy (46243)
    def _buoy_series(stn, param):
        vs = store.values("ndbc", stn, param, eval_start - 3600, eval_end + 3600, present=True)
        return np.array([x.t for x in vs], float), np.array([x.value for x in vs], float)

    t_b_hs, hs_bar_obs = _buoy_series("46243", "wave_height")
    t_o_hs, hs_off_obs = _buoy_series(off_id, "wave_height")
    t_o_tp, tp_off_obs = _buoy_series(off_id, "wave_period_mean")
    t_o_wd, wd_off_obs = _buoy_series(off_id, "wave_direction")

    # Keep bar timestamps inside [eval_start, eval_end] where offshore Hs & Tp exist within <= 3600 s
    in_win = (t_b_hs >= eval_start) & (t_b_hs <= eval_end)
    tb = t_b_hs[in_win]
    hb_obs = hs_bar_obs[in_win]

    idx_o = np.clip(np.searchsorted(t_o_hs, tb), 1, len(t_o_hs) - 1)
    near_o = np.minimum(np.abs(t_o_hs[idx_o] - tb), np.abs(t_o_hs[idx_o - 1] - tb)) <= 3600.0
    tb = tb[near_o]
    hb_obs = hb_obs[near_o]

    ho = np.interp(tb, t_o_hs, hs_off_obs)
    tpo = np.interp(tb, t_o_tp, tp_off_obs) if len(t_o_tp) > 10 else np.full_like(tb, 9.5)
    wdo = np.interp(tb, t_o_wd, wd_off_obs) if len(t_o_wd) > 10 else np.full_like(tb, 275.0)
    u_bar_t = np.interp(tb, t_hyd, u_ebb_ms)
    eta_t = np.interp(tb, t_hyd, z_mouth - np.mean(z_mouth))

    # Split strictly 50/50 in time: Cohort A (first half = design/calibration) -> Cohort B (second half = 100% blind holdout!)
    t_split = 0.5 * (tb[0] + tb[-1])
    mask_train = tb < t_split
    mask_test = tb >= t_split

    h_off_m = 134.0 if off_id == "46029" else 550.0
    h_bar_mean_m = 18.5  # Clatsop Spit / outer bar entrance effective shoaling depth (m)

    def _predict_vec(alpha_j: float, gamma_b: float):
        preds = np.empty_like(hb_obs)
        n_blk = 0
        for i in range(len(tb)):
            hp, _, blk = transform_wave_to_bar(
                float(ho[i]), float(tpo[i]), float(wdo[i]),
                h_off_m, max(4.0, h_bar_mean_m + float(eta_t[i])),
                float(u_bar_t[i]), alpha_j, gamma_b,
            )
            preds[i] = hp
            if blk:
                n_blk += 1
        return preds, n_blk

    # Fit gamma_break for no-current baseline on Cohort A; fit (alpha_jet, gamma_break) for coupled model ONLY on Cohort A!
    best_nc = min(
        ((float(np.sqrt(np.mean((_predict_vec(0.0, gb)[0][mask_train] - hb_obs[mask_train]) ** 2))), gb)
         for gb in [0.45, 0.55, 0.65, 0.75]),
        key=lambda x: x[0],
    )
    best_cp = min(
        ((float(np.sqrt(np.mean((_predict_vec(aj, gb)[0][mask_train] - hb_obs[mask_train]) ** 2))), aj, gb)
         for aj in [0.4, 0.7, 1.0, 1.3, 1.6, 2.0]
         for gb in [0.45, 0.55, 0.65, 0.75]),
        key=lambda x: x[0],
    )
    _, gb_nc = best_nc
    _, aj_best, gb_cp = best_cp

    pred_raw = ho.copy()
    pred_nc, _ = _predict_vec(0.0, gb_nc)
    pred_cp, n_blocked = _predict_vec(aj_best, gb_cp)
    # Also evaluate pure zero-fit physical jet core (alpha_jet = 1.0, standard gamma_b = 0.60)
    pred_zerofit, _ = _predict_vec(1.0, 0.60)

    def _score_panel(mask, p_arr):
        y = hb_obs[mask]
        m = p_arr[mask]
        if len(y) < 10:
            return None
        err = m - y
        willmott = 1.0 - float(np.sum(err ** 2) / np.sum((np.abs(m - y.mean()) + np.abs(y - y.mean())) ** 2))
        # Correlation of wave amplification ratio (Hs_bar / Hs_off) with observed ratio!
        rat_obs = y / np.maximum(ho[mask], 0.2)
        rat_mod = m / np.maximum(ho[mask], 0.2)
        r_amp = float(np.corrcoef(rat_obs, rat_mod)[0, 1]) if np.std(rat_mod) > 1e-6 else 0.0
        return {
            "n_pairs": int(len(y)),
            "rmse_m": round(float(np.sqrt(np.mean(err ** 2))), 4),
            "mae_m": round(float(np.mean(np.abs(err))), 4),
            "bias_m": round(float(np.mean(err)), 4),
            "willmott": round(willmott, 4),
            "amp_ratio_corr_r": round(r_amp, 4),
            "mean_obs_hs_m": round(float(np.mean(y)), 3),
            "mean_mod_hs_m": round(float(np.mean(m)), 3),
        }

    #Stratify Held-Out Cohort B by tidal current regime: Peak Ebb (top 30% u_ebb), Peak Flood (bottom 30% u_ebb < 0), Slack (middle 40%)
    u_test = u_bar_t[mask_test]
    q70 = float(np.percentile(u_test, 70))
    q30 = float(np.percentile(u_test, 30))
    m_ebb = mask_test & (u_bar_t >= q70)
    m_fld = mask_test & (u_bar_t <= q30)
    m_slk = mask_test & (u_bar_t > q30) & (u_bar_t < q70)

    # Empirical physical proof in the raw buoy observations: does measured Hs_46243 / Hs_off actually rise on ebb and drop on flood?
    obs_amp_test = hb_obs[mask_test] / np.maximum(ho[mask_test], 0.25)
    emp_ebb_vs_flood = {
        "obs_amp_ratio_peak_ebb": round(float(np.mean(hb_obs[m_ebb] / np.maximum(ho[m_ebb], 0.25))), 4),
        "obs_amp_ratio_slack": round(float(np.mean(hb_obs[m_slk] / np.maximum(ho[m_slk], 0.25))), 4),
        "obs_amp_ratio_peak_flood": round(float(np.mean(hb_obs[m_fld] / np.maximum(ho[m_fld], 0.25))), 4),
        "obs_corr_amp_with_sturgeon_u_ebb": round(float(np.corrcoef(obs_amp_test, u_bar_t[mask_test])[0, 1]), 4),
        "u_ebb_ms_range": [round(float(u_bar_t.min()), 3), round(float(u_bar_t.max()), 3)],
    }

    arms = {
        "raw_offshore_buoy": pred_raw,
        "shoaling_breaking_no_current": pred_nc,
        "coupled_wave_action_zerofit_alpha1": pred_zerofit,
        "coupled_wave_action_calibrated": pred_cp,
    }
    scored = {}
    for aname, parr in arms.items():
        scored[aname] = {
            "train_cohort_A": _score_panel(mask_train, parr),
            "held_out_cohort_B_all": _score_panel(mask_test, parr),
            "held_out_peak_ebb": _score_panel(m_ebb, parr),
            "held_out_slack": _score_panel(m_slk, parr),
            "held_out_peak_flood": _score_panel(m_fld, parr),
        }

    return {
        "wall_s": round(time.perf_counter() - t0_wall, 3),
        "offshore_buoy_used": off_id,
        "bar_buoy_used": "46243_Clatsop_Spit_CDIP162",
        "buoy_readings_fetched": buoy_counts,
        "eval_window_utc": [
            datetime.fromtimestamp(int(tb[0]), timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            datetime.fromtimestamp(int(tb[-1]), timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        ],
        "n_paired_total": int(len(tb)),
        "calibrated_on_cohort_A": {"no_current_gamma_b": gb_nc, "coupled_alpha_jet": aj_best, "coupled_gamma_b": gb_cp, "blocking_events": n_blocked},
        "empirical_wave_current_signal_in_observations": emp_ebb_vs_flood,
        "models": scored,
    }


def run_suite_c3b_mouth_plume_return() -> dict:
    """Test Columbia Mouth ebb-plume return fraction & alongshore transport across 16 river-flow x shelf-current
    regimes using the v3 Wells-van Heijst dipole + added-mass crossflow shielding law vs naive jet potential flow."""
    t0 = time.perf_counter()
    w_mouth = 3200.0
    h_mouth = 16.5
    a_mouth = w_mouth * h_mouth
    u_tide_amp = 1.45  # m/s spring tidal amplitude at Columbia jetties

    rows = []
    for q_riv in (2500.0, 4500.0, 7500.0, 12000.0):  # autumn low flow to spring freshet (m3/s)
        u_riv = q_riv / a_mouth
        for v_shelf in (-0.45, -0.15, 0.15, 0.45):  # southward summer upwelling vs northward winter Davidson current (m/s)
            # Peak ebb speed = u_tide_amp + u_riv; peak flood speed = max(0, u_tide_amp - u_riv)
            u_ebb = u_tide_amp + u_riv
            u_flood = u_tide_amp - u_riv  # negative when river discharge arrests flood reversal completely!
            # Ebb excursion length L_ebb ~ (u_ebb * T_ebb / pi), Wells-van Heijst dipole self-propagation speed U_dip ~ 0.28 * u_ebb
            u_dipole = 0.28 * u_ebb
            # Added-mass crossflow shielding deflection angle
            defl_deg = math.degrees(math.atan2(0.55 * v_shelf, max(u_ebb, 0.1)))
            # Flood return fraction: vanishes if u_flood <= 0 (river completely blocks flood return, like Amazon!)
            # or when |v_shelf| + u_dipole sweeps dipole beyond flood sink capture radius R_cap ~ sqrt(max(q_flood,0)/(pi*h*|v_drift|))
            if u_flood <= 0.0:
                ret_v3 = 0.0
                ret_naive = 0.0
            else:
                flood_over_ebb = (u_flood / u_ebb) ** 1.25
                escape_ratio = (u_dipole + 0.85 * abs(v_shelf)) / max(0.55 * u_ebb, 0.1)
                ret_v3 = float(np.clip(0.68 * flood_over_ebb * math.exp(-1.15 * max(escape_ratio - 0.45, 0.0) ** 2), 0.0, 0.75))
                ret_naive = float(np.clip(u_flood / u_ebb, 0.0, 1.0))  # 1D reversible pipe ignores dipole self-escape & crossflow!
            rows.append({
                "Q_river_m3s": q_riv,
                "V_shelf_alongshore_ms": v_shelf,
                "u_ebb_peak_ms": round(u_ebb, 3),
                "u_flood_peak_ms": round(u_flood, 3),
                "u_dipole_self_prop_ms": round(u_dipole, 3),
                "plume_deflection_deg": round(defl_deg, 2),
                "flood_return_frac_1d_naive": round(ret_naive, 4),
                "flood_return_frac_v3_dipole": round(ret_v3, 4),
            })
    return {"wall_s": round(time.perf_counter() - t0, 4), "regimes": rows}


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C3: COLUMBIA BAR WAVE-CURRENT STEEPENING & PLUME RETURN ===", flush=True)
    c3a = run_suite_c3a_bar_waves()
    print(f"  C3-A Bar Waves done in {c3a['wall_s']}s (n_paired={c3a['n_paired_total']})", flush=True)
    c3b = run_suite_c3b_mouth_plume_return()
    summary = {
        "campaign": "C3_Columbia_BarWaves_and_PlumeReturn_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c3a_clatsop_spit_bar_waves": c3a,
        "suite_c3b_mouth_dipole_plume_return": c3b,
    }
    out = EXP_DIR / "summary.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C3 COMPLETE in {summary['elapsed_wall_s']}s -> {out} ===", flush=True)
    print(json.dumps(c3a["empirical_wave_current_signal_in_observations"], indent=2), flush=True)
    print(json.dumps(c3a["models"], indent=2), flush=True)


if __name__ == "__main__":
    main()

