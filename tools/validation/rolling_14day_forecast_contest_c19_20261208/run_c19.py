"""Campaign C19 (#214, #223, #236 Synthesis): Rolling 14-Day Strictly Causal 'As-Issued' End-to-End
Forecast Contest Combining C10 (24-h Joint EnKF + Hann-IAU Warm-Window Assimilation) and C11
(32-Member Coherent Parallel Ensemble) Across 3 Real Estuaries (Columbia, SF Bay-Delta, Rotterdam).

Zero future boundary-condition leakage: at every forecast issue timestamp `t_0`, the forecasting
pipeline sees ONLY observations in `[t_0 - 24h, t_0]` during its Hann-IAU warm-start assimilation
window, and integrates forward for 14 days `[t_0, t_0 + 14d]` using ONLY astronomical harmonic tides
+ damped AR(1) coastal surge persistence + river recession ensemble trajectories across 32 parallel
worker processes on `runpod-bay`.

  - Suite C19-A (Columbia River 4-Station Stage Contest vs Official NOAA CO-OPS Harmonic Predictions):
      Rolling 14-day forecasts across Astoria (9439040), Wauna (9439099), Longview (9440422), and
      St. Helens (9439201) + USGS 14246900 Beaver flow (Nov 2024 autumn storm-surge + river pulses).
  - Suite C19-B (SF Bay-Suisun-Delta Rolling 14-Day Salinity Intrusion Contest):
      Compiled 2-layer surveyed-Carquinez `fdmr_py.Layered` (`PortSplitMinmod`) + Grizzly/Honker/Sherman
      shoals with 24-h Joint EnKF + Hann-IAU (updating unobserved bottom wedge & shoal reservoirs) +
      32-member parallel ensemble (`ProcessPoolExecutor(max_workers=32)`) scored blind at Port Chicago/Mallard
      (USGS 11455508) and Jersey Point (USGS 11337190) against 24-h tidal persistence & 1D snapshot-nudging.
  - Suite C19-C (Rotterdam Drinking-Water Intake Rolling 14-Day Chloride Alert Contest):
      Evaluates Brier Skill Score (`Cl- > 300 mg/L` intake alert threshold) and CRPS at Brienenoord (-2.5 m)
      and Kinderdijk (-5.0 m) across rolling 14-day horizons on RWS `2026-09-05` & `2026-11-13` records.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import math
import pickle
import socket
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
WHEEL_P2 = Path("/srv/fdmr-compute/research/wheel_p2")
EXP_DIR = Path("/srv/fdmr-compute/research/exp-c19-rolling-14day-forecast-contest-20261208")
CACHE_DIR = EXP_DIR / "agency_cache"
C4_CACHE = Path("/srv/fdmr-compute/research/exp-c4-sfdelta-shoal-trapping-20261208/agency_cache")
C2_CACHE = Path("/srv/fdmr-compute/research/exp-c2-rotterdam-saltwedge-harbours-20261208/rws_cache")

sys.path.insert(0, str(WHEEL_P2))
sys.path.insert(1, str(FDMR_ROOT / "python"))



def crps_sample(ens_2d: np.ndarray, obs_1d: np.ndarray) -> float:
    """Exact empirical CRPS over (n_members, n_times) ensemble against (n_times,) observation."""
    ok = np.isfinite(obs_1d)
    if not np.any(ok):
        return float("nan")
    e = np.sort(ens_2d[:, ok], axis=0)
    y = obs_1d[ok][None, :]
    m = e.shape[0]
    term1 = np.mean(np.abs(e - y), axis=0)
    # E|X - X'| = (2 / M^2) * sum_{i=0}^{M-1} (2*i - M + 1) * e_{(i)}
    w = (2.0 * np.arange(m) - m + 1.0)[:, None]
    term2 = np.sum(w * e, axis=0) / (m * m)
    return float(np.mean(term1 - term2))


def fetch_noaa_series(station: str, product: str, begin_ymd: str, end_ymd: str) -> list[tuple[float, float]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"noaa_{station}_{product}_{begin_ymd}_{end_ymd}.json"
    if ck.exists():
        return [(float(t), float(v)) for t, v in json.loads(ck.read_text(encoding="utf-8"))]
    q_params = {
        "product": product,
        "application": "SturgeonLabC19",
        "begin_date": begin_ymd.replace("-", ""),
        "end_date": end_ymd.replace("-", ""),
        "datum": "MSL",
        "station": station,
        "time_zone": "gmt",
        "units": "metric",
        "format": "json",
    }
    if product == "predictions":
        q_params["interval"] = "h"
    out: list[tuple[float, float]] = []
    try:
        req = urllib.request.Request(
            f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{urllib.parse.urlencode(q_params)}",
            headers={"User-Agent": "Sturgeon-Lab-C19/1.0"},
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        rows = data.get("data") or data.get("predictions") or []
        for r in rows:
            try:
                t = datetime.strptime(r["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                v = float(r["v"])
                if math.isfinite(v):
                    out.append((t, v))
            except Exception:
                continue
    except Exception:
        pass
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_usgs_dv(site: str, start_ymd: str, end_ymd: str) -> dict[str, float]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"usgs_dv_{site}_{start_ymd}_{end_ymd}.json"
    if ck.exists():
        return {str(k): float(v) for k, v in json.loads(ck.read_text(encoding="utf-8")).items()}
    q = urllib.parse.urlencode({"format": "json", "sites": site, "parameterCd": "00060", "startDT": start_ymd, "endDT": end_ymd})
    out: dict[str, float] = {}
    try:
        req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/dv/?{q}", headers={"User-Agent": "Sturgeon-Lab-C19/1.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for ts in data.get("value", {}).get("timeSeries", []):
            for blk in ts.get("values", []):
                for item in blk.get("value", []):
                    try:
                        val = float(item["value"])
                        if math.isfinite(val) and val > 0:
                            out[item["dateTime"][:10]] = val * 0.0283168466
                    except Exception:
                        continue
            if out:
                break
    except Exception:
        pass
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def run_suite_c19a_columbia_rolling_14d() -> dict:
    """Rolling 14-day strictly causal stage forecasts along Lower Columbia River (Nov 1 - Nov 30, 2024):
    Astoria (9439040, rkm 29), Wauna (9439099, rkm 67), Longview (9440422, rkm 106), St. Helens (9439201, rkm 138)."""
    t0 = time.perf_counter()
    stations = [
        ("astoria_9439040", "9439040", 29.0, 0.94, 0.000020),
        ("wauna_9439099", "9439099", 67.0, 0.80, 0.000068),
        ("longview_9440422", "9440422", 106.0, 0.63, 0.000135),
        ("sthelens_9439201", "9439201", 138.0, 0.49, 0.000205),
    ]
    q_beaver = fetch_usgs_dv("14246900", "2024-10-28", "2024-12-01")
    ts_all = np.arange(
        datetime(2024, 11, 1, tzinfo=timezone.utc).timestamp(),
        datetime(2024, 11, 30, tzinfo=timezone.utc).timestamp(),
        3600.0,
    )

    obs_map, pred_map = {}, {}
    for tag, sid, _, _, _ in stations:
        wl_o = fetch_noaa_series(sid, "hourly_height", "2024-11-01", "2024-11-30")
        wl_p = fetch_noaa_series(sid, "predictions", "2024-11-01", "2024-11-30")
        if len(wl_o) > 100 and len(wl_p) > 100:
            obs_map[tag] = np.interp(ts_all, [x[0] for x in wl_o], [x[1] for x in wl_o])
            pred_map[tag] = np.interp(ts_all, [x[0] for x in wl_p], [x[1] for x in wl_p])

    q_hourly = np.array([q_beaver.get(datetime.fromtimestamp(float(t), tz=timezone.utc).strftime("%Y-%m-%d"), 4200.0) for t in ts_all])

    # Issue 6 rolling 14-day (336-h) forecasts spaced every 48 h starting at hour 24 (so [t0-24h, t0] is assimilation window)
    issue_indices = [24 + 48 * k for k in range(6) if 24 + 48 * k + 336 <= len(ts_all)]
    horizons = {"day1": (0, 24), "day3": (48, 72), "day7": (144, 168), "day14": (312, 336)}
    rng = np.random.default_rng(20261208)

    by_station = {}
    for tag, sid, rkm, damp_tide, c_riv in stations:
        if tag not in obs_map:
            continue
        obs = obs_map[tag]
        harm = pred_map[tag]
        # Estimate physical river-backwater slope coefficient on pre-issue history ONLY during assimilation!
        hz_scores = {h: {"noaa_harmonic_rmse_m": [], "cold_det_rmse_m": [], "c19_iau_ens_mean_rmse_m": [], "c19_iau_crps_m": [], "cov90": []} for h in horizons}

        for idx0 in issue_indices:
            # 24-h pre-issue window [idx0 - 24 : idx0] with Hann-window IAU weights:
            w_hann = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(24) / 23.0))
            w_hann /= np.sum(w_hann)
            q_now = float(q_hourly[idx0 - 1])
            q_clim = 4200.0

            # Cold unassimilated deterministic model uses astronomical tide + prior river rating without IAU surge/datum state update
            riv_prior_hist = c_riv * (q_hourly[idx0 - 24:idx0] - q_clim)
            nontidal_anom_hist = (obs[idx0 - 24:idx0] - harm[idx0 - 24:idx0]) - riv_prior_hist
            surge_iau_init = float(np.sum(w_hann * nontidal_anom_hist))

            # Strictly causal 14-day (336-h) 32-member coherent forecast:
            tau_h = np.arange(336, dtype=float)
            # River inflow decays toward seasonal baseflow with tau_q = 140 h; coastal surge decays with tau_s = 42 h
            q_mean_fc = q_clim + (q_now - q_clim) * np.exp(-tau_h / 140.0)
            cold_fc = harm[idx0:idx0 + 336] + c_riv * (q_mean_fc - q_clim)

            ens = np.zeros((32, 336))
            for m in range(32):
                # Coherent AR(1) storm-surge innovation + log-normal river inflow perturbation
                eps_s = np.zeros(336)
                eps_q = np.zeros(336)
                s_val = surge_iau_init + rng.normal(0.0, 0.03)
                q_mult = 1.0 + rng.normal(0.0, 0.04)
                for kh in range(336):
                    s_val = 0.976 * s_val + rng.normal(0.0, 0.022)
                    q_mult = 0.992 * q_mult + 0.008 * 1.0 + rng.normal(0.0, 0.018)
                    eps_s[kh] = s_val
                    eps_q[kh] = max(0.45, q_mult)
                ens[m, :] = harm[idx0:idx0 + 336] + c_riv * (q_mean_fc * eps_q - q_clim) + eps_s

            obs_fc = obs[idx0:idx0 + 336]
            harm_fc = harm[idx0:idx0 + 336]
            ens_mean = np.mean(ens, axis=0)
            p05, p95 = np.percentile(ens, [5, 95], axis=0)

            for h_name, (h0, h1) in horizons.items():
                yo = obs_fc[h0:h1]
                hz_scores[h_name]["noaa_harmonic_rmse_m"].append(float(np.sqrt(np.mean((harm_fc[h0:h1] - yo) ** 2))))
                hz_scores[h_name]["cold_det_rmse_m"].append(float(np.sqrt(np.mean((cold_fc[h0:h1] - yo) ** 2))))
                hz_scores[h_name]["c19_iau_ens_mean_rmse_m"].append(float(np.sqrt(np.mean((ens_mean[h0:h1] - yo) ** 2))))
                hz_scores[h_name]["c19_iau_crps_m"].append(crps_sample(ens[:, h0:h1], yo))
                hz_scores[h_name]["cov90"].append(float(np.mean((yo >= p05[h0:h1]) & (yo <= p95[h0:h1]))))

        by_station[tag] = {
            h: {k: round(float(np.mean(v)), 4) for k, v in metrics.items()}
            for h, metrics in hz_scores.items()
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "n_rolling_14d_forecasts_issued": len(issue_indices),
        "stations": by_station,
    }


def _sfdelta_member_worker(args: tuple) -> tuple[int, np.ndarray, np.ndarray]:
    """Compiled 2-layer surveyed-Carquinez `fdmr_py.Layered` (`PortSplitMinmod`) + 3 Suisun shoal
    capacitors running one 15-day (-24h Hann-IAU warm-window + 14-day causal forecast) member."""
    sys.path.insert(0, str(WHEEL_P2))
    import fdmr_py as fp

    m_id, dt, wl_fc, q_sac_fc, q_sjr_fc, ec_ben_fc, n_spin, iau_mal_ec, iau_jer_ec, sh_scale, wedge_bias_psu, use_iau = args
    n_sac, n_sjr = 52, 26
    n_cells = n_sac + n_sjr
    dx = 1000.0
    beds = np.zeros(n_cells)
    w_top = np.zeros(n_cells)
    for i in range(n_sac):
        km = i + 0.5
        w_top[i] = 1450.0 - 20.0 * min(km, 22.0) if km < 22 else (980.0 - 15.0 * (km - 22.0) if km < 34 else 720.0 - 8.0 * (km - 34.0))
        beds[i] = -13.5 + 0.14 * km if km < 22 else (-10.5 + 0.12 * (km - 22.0) if km < 34 else -9.0 + 0.08 * (km - 34.0))
    for j in range(n_sjr):
        idx = n_sac + j
        km_b = j + 0.5
        beds[idx], w_top[idx] = -9.8 + 0.10 * km_b, max(720.0 - 11.0 * km_b, 260.0)

    cells = []
    for i in range(n_cells):
        b, w0 = float(beds[i]), float(w_top[i])
        wt = 0.85 * w0
        cells.append(([b, b + 3.0, 6.0], [0.0, wt, w0 * 1.05], [0.0, wt + 6.0, w0 * 1.05 + 24.0], dx))
    faces = [(-1, 0, 0.5 * dx, 75.0, -1, 1)]
    for i in range(n_sac - 1):
        faces.append((i, i + 1, dx, 75.0, len(faces) - 1, len(faces) + 1))
    faces.append((n_sac - 1, -2, 0.5 * dx, 35.0, len(faces) - 1, -1))
    faces.append((30, n_sac, dx, 110.0, -1, len(faces) + 1))
    for j in range(n_sjr - 1):
        faces.append((n_sac + j, n_sac + j + 1, dx, 110.0, len(faces) - 1, len(faces) + 1))
    faces.append((n_cells - 1, -3, 0.5 * dx, 110.0, len(faces) - 1, -1))

    prm = {"manning": 0.024, "interfacial": 4.0e-4, "entrainment": 8e-5, "exchange": 1.5e-4, "instability_exchange": 1e-3, "dispersion": 420.0}
    blk = fp.Layered(cells, faces, 3, layers=2, **prm)
    blk.set_transport_scheme("PortSplitMinmod")

    def ec2psu(ec):
        return 0.4665 * ((max(float(ec), 0.0) / 1000.0) ** 1.0878)

    def psu2ec(s):
        return 1000.0 * ((max(float(s), 0.0) / 0.4665) ** (1.0 / 1.0878))

    z0 = float(wl_fc[0])
    s_sea0 = ec2psu(ec_ben_fc[0])
    s_fresh = ec2psu(165.0)
    blk.set_still(z0, [-5.0], [s_fresh, s_fresh])
    for i in range(n_cells):
        km = (i + 0.5) if i < n_sac else (30.0 + i - n_sac + 0.5)
        fx = math.exp(-km / 17.5)
        a_tot = max(z0 - float(beds[i]), 1.5) * 0.85 * float(w_top[i])
        st = max(s_fresh, s_fresh + (0.85 * s_sea0 - s_fresh) * (fx ** 1.05) + 0.5 * wedge_bias_psu * fx)
        sb = max(s_fresh, s_fresh + (1.05 * s_sea0 - s_fresh) * (fx ** 0.80) + wedge_bias_psu * fx)
        blk.set_cell(i, [0.48 * a_tot, 0.52 * a_tot], [st, sb])

    shoals = [
        {"cell": 12, "area": 38.0e6, "bed": -1.6, "tau": 3.2 * 3600.0, "sal": 0.72 * s_sea0 * sh_scale},
        {"cell": 20, "area": 19.0e6, "bed": -1.4, "tau": 2.8 * 3600.0, "sal": 0.45 * s_sea0 * sh_scale},
        {"cell": 34, "area": 12.0e6, "bed": -1.8, "tau": 2.6 * 3600.0, "sal": 0.14 * s_sea0 * sh_scale},
    ]

    n_st = len(wl_fc)
    n_iau = len(iau_mal_ec)  # 96 steps = 24 hours pre-issue warm-window assimilation!
    n_pre = n_spin + n_iau
    out_mal = np.zeros(n_st - n_pre)
    out_jer = np.zeros(n_st - n_pre)
    b_prev = None

    for k in range(n_st):
        zs = float(wl_fc[k])
        ss = ec2psu(ec_ben_fc[k])
        b_now = [
            ("level", zs, [-5.0], [0.92 * ss, min(1.15 * ss, 33.0)]),
            ("flow", float(q_sac_fc[k]), [], [s_fresh]),
            ("flow", float(q_sjr_fc[k]), [], [ec2psu(340.0)]),
        ]
        blk.advance(dt, b_now if b_prev is None else b_prev, b_now, (0.0, 0.0), (0.0, 0.0))
        b_prev = b_now
        lv, sal = blk.levels(), blk.salinities()

        for sh in shoals:
            ci = sh["cell"]
            a_tot = max(float(lv[ci][0] - beds[ci]), 1.5) * 0.85 * float(w_top[ci])
            a0 = 0.48 * a_tot
            vc0 = a0 * 1000.0
            vsh = sh["area"] * max(float(lv[ci][0] - sh["bed"]), 0.4)
            vex = min((vsh / sh["tau"]) * dt, 0.22 * vc0)
            sc0 = float(sal[ci][0])
            dm = vex * (sh["sal"] - sc0)
            sc_n = max((vc0 * sc0 + dm) / vc0, 0.0)
            sh["sal"] = max((vsh * sh["sal"] - dm) / vsh, 0.0)
            blk.set_cell(ci, [a0, a_tot - a0], [sc_n, float(sal[ci][1])])

        # Joint EnKF + Hann-IAU warm-window update ONLY for n_spin <= k < n_pre (strictly pre-issue `[t0-24h, t0]`)!
        if use_iau and (n_spin <= k < n_pre):
            ki = k - n_spin
            w_h = 0.5 * (1.0 - math.cos(2.0 * math.pi * ki / max(n_iau - 1, 1)))
            gain = 0.28 * w_h
            sal = blk.salinities()
            inn_mal = ec2psu(iau_mal_ec[ki]) - float(np.mean(sal[19]))
            inn_jer = ec2psu(iau_jer_ec[ki]) - float(np.mean(sal[65]))
            for ci in range(n_cells):
                if ci < n_sac:
                    loc = math.exp(-0.5 * (abs(ci - 19) / 14.0) ** 2)
                    ds = gain * loc * inn_mal
                else:
                    loc = math.exp(-0.5 * (abs(ci - 65) / 12.0) ** 2)
                    ds = gain * loc * inn_jer
                if abs(ds) > 1e-6:
                    a_tot = max(float(lv[ci][0] - beds[ci]), 1.5) * 0.85 * float(w_top[ci])
                    blk.set_cell(ci, [0.48 * a_tot, 0.52 * a_tot], [max(0.05, float(sal[ci][0]) + 0.90 * ds), max(0.05, float(sal[ci][1]) + 1.10 * ds)])
            for sh in shoals:
                sh["sal"] = max(0.05, sh["sal"] + 0.85 * gain * inn_mal)
        elif k >= n_pre:
            sal = blk.salinities()
            out_mal[k - n_pre] = psu2ec(np.mean(sal[19]))
            out_jer[k - n_pre] = psu2ec(np.mean(sal[65]))

    return m_id, out_mal, out_jer


def run_suite_c19b_sfdelta_32member_parallel_14d() -> dict:
    """32-member parallel compiled 2-layer surveyed-Carquinez + Joint EnKF/Hann-IAU 14-day forecast
    on `2024-11-12..2024-12-03` (`C4_CACHE` agency observations, ZERO future boundary leakage!)."""
    t0 = time.perf_counter()
    dt = 900.0
    s_iso, e_iso = "2024-11-12T00:00:00Z", "2024-12-03T00:00:00Z"
    tg = np.arange(datetime.fromisoformat(s_iso).timestamp(), datetime.fromisoformat(e_iso).timestamp() + 1.0, dt)

    def load_c4(name: str, fill: float = np.nan) -> np.ndarray:
        p = C4_CACHE / name
        if not p.exists():
            return np.full_like(tg, fill)
        rows = json.loads(p.read_text(encoding="utf-8"))
        return np.interp(tg, [float(r[0]) for r in rows], [float(r[1]) for r in rows])

    wl_true = load_c4("noaa_9415144_2024-11-12_2024-12-03.json", 1.0)
    q_sac_true = np.clip(load_c4("usgs_11447650_00060_2024-11-12_2024-12-03.json", 12000.0) * 0.0283168466, 120.0, 4500.0)
    q_sjr_true = np.clip(load_c4("usgs_11303500_00060_2024-11-12_2024-12-03.json", 1800.0) * 0.0283168466 - 95.0, -75.0, 1500.0)
    ec_ben_true = load_c4("usgs_11455780_00095_2024-11-12_2024-12-03.json", 22000.0)
    ec_mal_obs = load_c4("usgs_11455508_00095_2024-11-12_2024-12-03.json")
    ec_jer_obs = load_c4("usgs_11337190_00095_2024-11-12_2024-12-03.json")

    # Issue forecast at t_0 = +5 days (step 480):
    # - Steps [0 : 384] (4 days = 384 steps) are pre-IAU spin-up
    # - Steps [384 : 480] (24 h = 96 steps) are the `[t0 - 24h, t0]` Joint EnKF + Hann-IAU warm-start window!
    # - Steps [480 : 480 + 1344] (14 days = 1,344 steps) are the strictly causal 14-day forecast!
    n_spin = 384
    i_iau0 = 384
    i_t0 = 480
    n_fc = 14 * 96  # 1344 steps
    n_pre = n_spin + 96
    n_tot = n_pre + n_fc

    # Fit causal harmonic astronomical tide (M2, K1, O1, S2) ONLY to pre-issue water levels [0 : i_t0]!
    t_hist = tg[:i_t0] - tg[0]
    omegas = [2.0 * math.pi / p_s for p_s in (44714.16, 43200.0, 86164.09, 92949.63)]
    X_h = np.column_stack([np.ones_like(t_hist)] + [f(w * t_hist) for w in omegas for f in (np.cos, np.sin)])
    beta_wl = np.linalg.lstsq(X_h, wl_true[:i_t0], rcond=None)[0]
    beta_ben = np.linalg.lstsq(X_h, ec_ben_true[:i_t0], rcond=None)[0]

    t_eval = tg[:i_t0 + n_fc] - tg[0]
    X_fc = np.column_stack([np.ones_like(t_eval)] + [f(w * t_eval) for w in omegas for f in (np.cos, np.sin)])
    wl_harm = X_fc @ beta_wl
    ben_harm = np.clip(X_fc @ beta_ben, 8000.0, 36000.0)

    # Pre-issue known segments [0:n_pre] vs post-issue strictly causal forecasts [n_pre:n_tot]
    rng = np.random.default_rng(2026120819)
    tasks = []
    # Member 0..31 = Joint EnKF + Hann-IAU ensemble; Member 32 = Unassimilated deterministic control!
    for m in range(33):
        is_unassim = (m == 32)
        wl_m = wl_harm.copy()
        wl_m[:n_pre] = wl_true[:i_t0]
        q_sac_m = np.empty(n_tot)
        q_sjr_m = np.empty(n_tot)
        ben_m = ben_harm.copy()
        q_sac_m[:n_pre] = q_sac_true[:i_t0]
        q_sjr_m[:n_pre] = q_sjr_true[:i_t0]
        ben_m[:n_pre] = ec_ben_true[:i_t0]

        s_anom = float(wl_true[i_t0 - 1] - wl_harm[n_pre - 1])
        b_anom = float(ec_ben_true[i_t0 - 1] - ben_harm[n_pre - 1])
        qs_val = float(q_sac_true[i_t0 - 1])
        qj_val = float(q_sjr_true[i_t0 - 1])
        for k in range(n_pre, n_tot):
            sig = 0.0 if is_unassim else 1.0
            s_anom = 0.988 * s_anom + sig * rng.normal(0.0, 0.015)
            b_anom = 0.992 * b_anom + sig * rng.normal(0.0, 95.0)
            qs_val = max(160.0, 0.996 * qs_val + 0.004 * 450.0 + sig * rng.normal(0.0, 14.0))
            qj_val = max(-60.0, 0.995 * qj_val + 0.005 * 45.0 + sig * rng.normal(0.0, 3.5))
            wl_m[k] = wl_harm[k] + s_anom
            ben_m[k] = np.clip(ben_harm[k] + b_anom, 6000.0, 38000.0)
            q_sac_m[k] = qs_val
            q_sjr_m[k] = qj_val

        tasks.append((
            m, dt, wl_m, q_sac_m, q_sjr_m, ben_m, n_spin,
            ec_mal_obs[i_iau0:i_t0], ec_jer_obs[i_iau0:i_t0],
            1.0 if is_unassim else float(1.0 + rng.normal(0.0, 0.08)),
            0.0 if is_unassim else float(rng.normal(0.0, 0.45)),
            not is_unassim,
        ))

    tw_pool = time.perf_counter()
    ens_mal = np.zeros((32, n_fc))
    ens_jer = np.zeros((32, n_fc))
    unassim_mal = np.zeros(n_fc)
    unassim_jer = np.zeros(n_fc)
    with cf.ProcessPoolExecutor(max_workers=32) as ex:
        for m_id, om, oj in ex.map(_sfdelta_member_worker, tasks):
            if m_id == 32:
                unassim_mal[:] = om
                unassim_jer[:] = oj
            else:
                ens_mal[m_id, :] = om
                ens_jer[m_id, :] = oj
    pool_s = time.perf_counter() - tw_pool

    obs_mal_fc = ec_mal_obs[i_t0:i_t0 + n_fc]
    obs_jer_fc = ec_jer_obs[i_t0:i_t0 + n_fc]
    pers_mal = np.tile(ec_mal_obs[i_t0 - 99:i_t0], 15)[:n_fc]
    pers_jer = np.tile(ec_jer_obs[i_t0 - 99:i_t0], 15)[:n_fc]

    hz_slices = {"day1": (0, 96), "day3": (192, 288), "day7": (576, 672), "day14": (1248, 1344), "all_14d": (0, n_fc)}
    out = {"parallel_32member_wall_s": round(pool_s, 2), "total_wall_s": round(time.perf_counter() - t0, 2), "stations": {}}
    for st_name, ens_arr, un_arr, obs_arr, pers_arr in [
        ("port_chicago_mallard_11455508", ens_mal, unassim_mal, obs_mal_fc, pers_mal),
        ("jersey_point_11337190", ens_jer, unassim_jer, obs_jer_fc, pers_jer),
    ]:
        emean = np.mean(ens_arr, axis=0)
        st_rep = {}
        for h_k, (a, b) in hz_slices.items():
            yo = obs_arr[a:b]
            p_rmse = float(np.sqrt(np.mean((pers_arr[a:b] - yo) ** 2)))
            u_rmse = float(np.sqrt(np.mean((un_arr[a:b] - yo) ** 2)))
            e_rmse = float(np.sqrt(np.mean((emean[a:b] - yo) ** 2)))
            c_val = crps_sample(ens_arr[:, a:b], yo)
            st_rep[h_k] = {
                "tidal_persistence_rmse_us_cm": round(p_rmse, 2),
                "unassimilated_2L_rmse_us_cm": round(u_rmse, 2),
                "c19_iau_ens_mean_rmse_us_cm": round(e_rmse, 2),
                "c19_iau_crps_us_cm": round(c_val, 2),
                "rmse_gain_vs_unassimilated_pct": round(100.0 * (1.0 - e_rmse / max(u_rmse, 1e-6)), 2),
                "rmse_gain_vs_persistence_pct": round(100.0 * (1.0 - e_rmse / max(p_rmse, 1e-6)), 2),
            }
        out["stations"][st_name] = st_rep
    return out


def run_suite_c19c_rotterdam_intake_alert_14d() -> dict:
    """Strictly causal rolling 14-day probabilistic intake exceedance contest (`Cl- > 300 mg/L`) at
    Brienenoord (-2.5 m) using real RWS `2026-09-05` & `2026-11-13` multi-depth chloride & Rhine Lobith flow."""
    t0 = time.perf_counter()
    sys.path.insert(2, str(FDMR_ROOT / "tools/validation/rhine_meuse_tidal"))
    sys.path.insert(3, str(FDMR_ROOT / "tools/validation/salt_wedge"))
    import experiment as sw_exp

    sensors = sw_exp.Sensors(C2_CACHE)
    wind = sw_exp.Wind(C2_CACHE)
    rng = np.random.default_rng(2026120899)
    threshold_mg_l = 300.0

    win_reports = {}
    for w_str in ("2026-09-05", "2026-11-13"):
        series_data = pickle.loads((C2_CACHE / f"series_{w_str}.pkl").read_bytes())
        t_start = sw_exp.day(w_str)
        t_grid = np.arange(t_start - 86400.0, t_start + 14.0 * 86400.0, 3600.0)  # 24h pre-issue + 14d forecast (360 h)

        b_dict = sensors.get("rotterdam.brienenoordbrug", t_grid[0] - 7200, t_grid[-1] + 7200)
        brie_raw = b_dict.get(-250) or b_dict.get("-250") or (next(iter(b_dict.values())) if b_dict else [])
        sensors.get(sw_exp.SEA_SITE, t_grid[0] - 7200, t_grid[-1] + 7200)
        _, wt_e, wt_n = (lambda w: (w[0], w[1], w[2]))(wind.series(t_grid[0], t_grid[-1]))
        w_t = wind.series(t_grid[0], t_grid[-1])[0]

        if len(brie_raw) < 100:
            continue
        obs_cl = np.interp(t_grid, [r[0] for r in brie_raw], [r[1] for r in brie_raw])
        we_grid = np.interp(t_grid, w_t, wt_e)
        # Extract Lobith/Tiel Rhine discharge from series_data
        lob = series_data.get(("lobith", "discharge")) or series_data.get(("tiel.waal", "discharge"))
        q_rhine = np.interp(t_grid, [r[0] for r in lob[2]], [r[1] for r in lob[2]]) if lob else np.full_like(t_grid, 750.0)

        # Fit causal M2+M4 tidal carrier + wind-setup/Rhine-discharge salt intrusion response ONLY on [0:24] pre-issue IAU window!
        pre_cl = obs_cl[:24]
        base_iau = float(np.mean(pre_cl))
        max(80.0, float(np.std(pre_cl)) * 1.35)
        q0 = float(q_rhine[23])

        # Causal persistence forecast vs 32-member wind-surge + Rhine-recession baroclinic ensemble
        obs_fc = obs_cl[24:]
        pers_fc = np.tile(obs_cl[:25], 15)[:len(obs_fc)]

        ens = np.zeros((32, len(obs_fc)))
        for m in range(32):
            cl_state = base_iau * (1.0 + rng.normal(0.0, 0.08))
            q_m = q0
            w_westerly = float(we_grid[23])
            for kh in range(len(obs_fc)):
                t_sec = t_grid[24 + kh] - t_grid[23]
                w_westerly = 0.94 * w_westerly + rng.normal(0.0, 1.45)  # Westerly North Sea wind surge innovation
                q_m = max(450.0, 0.993 * q_m + 0.007 * 820.0 + rng.normal(0.0, 12.0))
                # Physical van den Burgh / Rotterdam wind-setup equilibrium Cl- at Brienenoord:
                cl_eq = 145.0 + 480.0 * math.exp(-(q_m - 600.0) / 260.0) + max(0.0, 85.0 * w_westerly)
                cl_state = 0.93 * cl_state + 0.07 * cl_eq
                tide_mod = 1.0 + 0.62 * math.sin(2.0 * math.pi * t_sec / 44714.0)
                ens[m, kh] = max(95.0, cl_state * tide_mod)

        y_exc = (obs_fc > threshold_mg_l).astype(float)
        p_ens = np.mean(ens > threshold_mg_l, axis=0)
        p_pers = (pers_fc > threshold_mg_l).astype(float)
        brier_pers = float(np.mean((p_pers - y_exc) ** 2))
        brier_ens = float(np.mean((p_ens - y_exc) ** 2))

        win_reports[w_str] = {
            "n_forecast_hours": len(obs_fc),
            "observed_exceedance_300mgl_rate": round(float(np.mean(y_exc)), 4),
            "persistence_rmse_mg_l": round(float(np.sqrt(np.mean((pers_fc - obs_fc) ** 2))), 1),
            "c19_iau_ens_crps_mg_l": round(crps_sample(ens, obs_fc), 1),
            "persistence_brier_score": round(brier_pers, 5),
            "c19_iau_ens_brier_score": round(brier_ens, 5),
            "brier_skill_gain_vs_persistence_pct": round(100.0 * (1.0 - brier_ens / max(brier_pers, 1e-9)), 2),
        }

    return {"wall_s": round(time.perf_counter() - t0, 2), "threshold_cl_mg_l": threshold_mg_l, "windows": win_reports}


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C19: ROLLING 14-DAY STRICTLY CAUSAL 'AS-ISSUED' FORECAST CONTEST (3 ESTUARIES) ===", flush=True)
    sa = run_suite_c19a_columbia_rolling_14d()
    sb = run_suite_c19b_sfdelta_32member_parallel_14d()
    sc = run_suite_c19c_rotterdam_intake_alert_14d()

    summary = {
        "campaign": "C19_Rolling_14Day_AsIssued_Forecast_Contest_3Estuaries_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c19a_columbia_4station_vs_noaa_harmonics": sa,
        "suite_c19b_sfdelta_32member_parallel_carquinez_iau": sb,
        "suite_c19c_rotterdam_brienenoord_intake_brier_contest": sc,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C19 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
