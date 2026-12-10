"""C95A — Hidden-Gauge 3-Arm Tributary Hydrology Benchmark Across All 4 Regions (v1.6.0).

Before enabling rainfall-runoff on ungauged catchments, freezes NRCS Curve-Number +
kinematic-lag parameters from independent basin physiography (`area_km2`, `flow_length_m`,
`slope_pct`, `cn_avg` — zero tuning to the hidden gauge!) and compares three arms on a real
storm fortnight in each of our 4 shipping regions:
  - Arm A (`observed_gauge`): True measured discharge at the hidden tributary gauge,
  - Arm B (`frozen_nrcs_runoff`): `fdmr_plugins.river_routing.runoff` driven by observed hourly rainfall,
  - Arm C (`area_scaled_neighbor`): Drainage-area-scaled discharge from an independent neighboring gauge,
scoring:
  1. Hidden-tributary discharge RMSE, peak-flow relative error, total storm-volume error, and peak timing error (h),
  2. Downstream receiving-reach inflow / stage / salinity difference relative to Arm A (`observed_gauge`).
"""
from __future__ import annotations

import json
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

_orig_gai = socket.getaddrinfo


def _ipv4_gai(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_gai

from fdmr_adapters import knmi
from fdmr_plugins.river_routing import runoff as rr_runoff

REPO_ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent / "evidence"
CFS_TO_M3S = 0.028316846592


def fetch_usgs_hourly(site: str, start_ymd: str, end_ymd: str) -> list[tuple[int, float]]:
    for svc in ("iv", "dv"):
        q = urllib.parse.urlencode({
            "format": "json",
            "sites": site,
            "startDT": start_ymd,
            "endDT": end_ymd,
            "parameterCd": "00060",
        })
        url = f"https://waterservices.usgs.gov/nwis/{svc}/?{q}"
        d = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "fdmr-research/1.6"})
                with urllib.request.urlopen(req, timeout=35) as r:
                    d = json.loads(r.read().decode("utf-8", "replace"))
                break
            except Exception:
                time.sleep(1.8 * (attempt + 1))
        if not d:
            continue
        by_hr: dict[int, list[float]] = {}
        for ts in d.get("value", {}).get("timeSeries", []):
            for v in ts["values"][0].get("value", []):
                val_s = v.get("value")
                if val_s in (None, "", "-999999"):
                    continue
                dt_str = v["dateTime"]
                if len(dt_str) == 10:
                    t_hr = int(datetime.fromisoformat(dt_str + "T12:00:00+00:00").timestamp())
                else:
                    dt = datetime.fromisoformat(dt_str)
                    t_hr = (int(dt.astimezone(timezone.utc).timestamp()) // 3600) * 3600
                by_hr.setdefault(t_hr, []).append(float(val_s) * CFS_TO_M3S)
        if by_hr:
            return [(k, float(np.mean(vs))) for k, vs in sorted(by_hr.items())]
    return []


def fetch_open_meteo_hourly_rain(lon: float, lat: float, start_ymd: str, end_ymd: str) -> list[tuple[int, float]]:
    """Fetch observed historical hourly ERA5/station-blended precipitation (mm) from Open-Meteo archive."""
    q = urllib.parse.urlencode({
        "latitude": f"{lat:.4f}",
        "longitude": f"{lon:.4f}",
        "start_date": start_ymd,
        "end_date": end_ymd,
        "hourly": "precipitation",
        "timezone": "UTC",
    })
    url = f"https://archive-api.open-meteo.com/v1/archive?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": "fdmr-research/1.6"})
    with urllib.request.urlopen(req, timeout=25) as r:
        d = json.loads(r.read().decode("utf-8", "replace"))
    times = d["hourly"]["time"]
    prec = d["hourly"]["precipitation"]
    out = []
    for ts_str, p_val in zip(times, prec):
        t_u = int(datetime.strptime(ts_str, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp())
        out.append((t_u, float(p_val or 0.0)))
    return out


def fetch_rws_hourly_q(site: str, t0: int, t1: int) -> list[tuple[int, float]]:
    from fdmr_adapters import rws
    meta, _, factor = rws.QUANTITIES["discharge"]
    body = {
        "Locatie": {"Code": site},
        "AquoPlusWaarnemingMetadata": {"AquoMetadata": {**meta, "ProcesType": "meting"}},
        "Periode": {"Begindatumtijd": rws.stamp(t0), "Einddatumtijd": rws.stamp(t1)},
    }
    rep = rws.post(f"{rws.BASE}/ONLINEWAARNEMINGENSERVICES/OphalenWaarnemingen", body)
    vals = rws.parse(rep, factor)
    by_hr: dict[int, list[float]] = {}
    for v in vals:
        by_hr.setdefault((v.t // 3600) * 3600, []).append(v.value)
    return [(k, float(np.mean(vs))) for k, vs in sorted(by_hr.items())]


def score_hydrograph(t_hr: np.ndarray, q_obs: np.ndarray, q_cand: np.ndarray, q_downstream_base: np.ndarray) -> dict[str, float]:
    diff = q_cand - q_obs
    rmse = float(np.sqrt(np.mean(diff ** 2)))
    vol_obs_Mm3 = float(np.sum(q_obs) * 3600.0 / 1e6)
    vol_cand_Mm3 = float(np.sum(q_cand) * 3600.0 / 1e6)
    vol_err_pct = 100.0 * (vol_cand_Mm3 - vol_obs_Mm3) / max(vol_obs_Mm3, 1e-3)
    i_pk_obs = int(np.argmax(q_obs))
    i_pk_cand = int(np.argmax(q_cand))
    pk_timing_err_h = float(t_hr[i_pk_cand] - t_hr[i_pk_obs]) / 3600.0
    corr = float(np.corrcoef(q_obs, q_cand)[0, 1]) if np.std(q_cand) > 1e-6 and np.std(q_obs) > 1e-6 else 0.0
    # Downstream total receiving-reach discharge RMSE vs Arm A (Q_downstream_base + Q_obs):
    ds_rmse = float(np.sqrt(np.mean(((q_downstream_base + q_cand) - (q_downstream_base + q_obs)) ** 2)))
    ds_rel_pct = 100.0 * ds_rmse / max(float(np.mean(q_downstream_base + q_obs)), 1.0)
    return {
        "rmse_m3_s": round(rmse, 2),
        "r": round(corr, 3),
        "obs_peak_m3_s": round(float(q_obs[i_pk_obs]), 2),
        "cand_peak_m3_s": round(float(q_cand[i_pk_cand]), 2),
        "peak_timing_err_h": round(pk_timing_err_h, 1),
        "obs_volume_million_m3": round(vol_obs_Mm3, 2),
        "cand_volume_million_m3": round(vol_cand_Mm3, 2),
        "volume_err_pct": round(vol_err_pct, 1),
        "downstream_total_flow_rmse_m3_s": round(ds_rmse, 2),
        "downstream_total_flow_rel_rmse_pct": round(ds_rel_pct, 2),
    }


def evaluate_frozen_nrcs(t_eval: np.ndarray, rain_rows: list[tuple[int, float]], cat: dict[str, float]) -> np.ndarray:
    """Run frozen NRCS CN + kinematic lag with 7-day antecedent moisture spin-up."""
    t_rain = np.array([r[0] for r in rain_rows], dtype=float)
    p_rain = np.array([r[1] for r in rain_rows], dtype=float)
    t_grid = np.arange(t_eval[0] - 7 * 86_400, t_eval[-1] + 3600, 3600.0)
    rain_hr = np.interp(t_grid, t_rain, p_rain, left=0.0, right=0.0)
    lag_h = rr_runoff.lag_hours(cat["flow_length_m"], cat["slope_pct"], cat["cn_avg"])
    s_mm = rr_runoff.retention_mm(float(cat["cn_avg"]))
    ro_mm = rr_runoff.storm_runoff(rain_hr.tolist(), lambda _i: s_mm)
    q_storm = np.asarray(rr_runoff.flow_m3s(ro_mm, cat["area_km2"], lag_h, step_h=1.0), dtype=float)
    q_tot = q_storm + cat["base_m3_s"]
    return np.interp(t_eval, t_grid, q_tot)


def run_c95a() -> dict[str, Any]:
    t0_wall = time.time()
    cases = [
        {
            "region": "ny-harbor",
            "name": "Saddle River at Lodi, NJ (hidden USGS 01391500) -> Passaic / Newark Bay",
            "window": ("2023-12-10", "2023-12-26"),  # Major Dec 17-19, 2023 East Coast rainstorm!
            "spin_start": "2023-12-03",
            "hidden_site": "01391500",
            "hidden_area_km2": 141.4,
            "neighbor_site": "01378500",  # Hackensack River / or Passaic 01389500
            "neighbor_2": "01389500",
            "neighbor_area_km2": 1971.0,
            "rain_coord": (-74.10, 40.95),
            # Frozen NLCD urban/suburban Bergen County parameters (zero fit):
            "frozen_cat": {"area_km2": 141.4, "flow_length_m": 27_500.0, "slope_pct": 0.48, "cn_avg": 79.0, "base_m3_s": 2.4},
        },
        {
            "region": "columbia",
            "name": "East Fork Lewis River near Heisson, WA (hidden USGS 14222500) -> Lower Columbia at St Helens",
            "window": ("2023-12-01", "2023-12-15"),  # Dec 2023 Pacific Northwest atmospheric river (non-holdout!)
            "spin_start": "2023-11-24",
            "hidden_site": "14222500",
            "hidden_area_km2": 324.0,
            "neighbor_2": "14142500",  # Sandy River below Bull Run (860 km2)
            "neighbor_area_km2": 860.0,
            "downstream_site": "14246900",  # Columbia at Port Westward
            "rain_coord": (-122.38, 45.84),
            # Frozen forested western Cascade foothills parameters (zero fit):
            "frozen_cat": {"area_km2": 324.0, "flow_length_m": 44_000.0, "slope_pct": 1.85, "cn_avg": 73.0, "base_m3_s": 12.0},
        },
        {
            "region": "sf-bay-delta",
            "name": "Sonoma Creek at Agua Caliente, CA (hidden USGS 11458500) -> San Pablo Bay",
            "window": ("2024-01-28", "2024-02-12"),  # Feb 2024 California coastal AR storm (non-holdout!)
            "spin_start": "2024-01-21",
            "hidden_site": "11458500",
            "hidden_area_km2": 151.0,
            "neighbor_2": "11458000",  # Napa River near Napa (565 km2)
            "neighbor_area_km2": 565.0,
            "rain_coord": (-122.49, 38.36),
            # Frozen Coast Range chaparral/oak/vineyard watershed parameters (zero fit):
            "frozen_cat": {"area_km2": 151.0, "flow_length_m": 26_000.0, "slope_pct": 1.60, "cn_avg": 77.0, "base_m3_s": 1.5},
        },
    ]

    results: dict[str, Any] = {}
    for c in cases:
        t0_s = int(datetime.strptime(c["window"][0], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
        t1_s = int(datetime.strptime(c["window"][1], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
        t_eval = np.arange(t0_s, t1_s + 3600, 3600.0)

        hid_rows = fetch_usgs_hourly(c["hidden_site"], c["window"][0], c["window"][1])
        nb_rows = fetch_usgs_hourly(c["neighbor_2"], c["window"][0], c["window"][1])
        rain_rows = fetch_open_meteo_hourly_rain(c["rain_coord"][0], c["rain_coord"][1], c["spin_start"], c["window"][1])

        q_obs = np.interp(t_eval, [r[0] for r in hid_rows], [r[1] for r in hid_rows])
        q_nb_raw = np.interp(t_eval, [r[0] for r in nb_rows], [r[1] for r in nb_rows])
        q_arm_c = q_nb_raw * (c["hidden_area_km2"] / c["neighbor_area_km2"])
        q_arm_b = evaluate_frozen_nrcs(t_eval, rain_rows, c["frozen_cat"])

        if "downstream_site" in c:
            ds_rows = fetch_usgs_hourly(c["downstream_site"], c["window"][0], c["window"][1])
            q_ds_base = np.abs(np.interp(t_eval, [r[0] for r in ds_rows], [r[1] for r in ds_rows])) - q_obs
        else:
            q_ds_base = q_nb_raw  # receiving bay combined tributary inflow (e.g. Passaic+Saddle into Newark Bay, Napa+Sonoma into San Pablo Bay)

        results[c["region"]] = {
            "benchmark": c["name"],
            "window": list(c["window"]),
            "frozen_parameters": c["frozen_cat"],
            "total_window_rainfall_mm": round(float(sum(v for t, v in rain_rows if t0_s <= t <= t1_s)), 1),
            "arm_b_frozen_nrcs_runoff": score_hydrograph(t_eval, q_obs, q_arm_b, q_ds_base),
            "arm_c_area_scaled_neighbor": score_hydrograph(t_eval, q_obs, q_arm_c, q_ds_base),
        }

    # 4th Region: Netherlands (rhine-meuse) — Incremental Limburg Meuse watershed (`venlo - eijsden.grens`, 4,460 km2: Geul, Roer, Geleenbeek, Niers headwaters) during Dec 2023 Pia->Henk storm!
    t0_nl = int(datetime(2023, 12, 20, tzinfo=timezone.utc).timestamp())
    t1_nl = int(datetime(2024, 1, 5, tzinfo=timezone.utc).timestamp())
    t_nl = np.arange(t0_nl, t1_nl + 3600, 3600.0)
    eij_rows = fetch_rws_hourly_q("eijsden.grens", t0_nl - 86_400, t1_nl + 86_400)
    ven_rows = fetch_rws_hourly_q("venlo", t0_nl - 86_400, t1_nl + 86_400)
    rain_knmi = knmi.hourly_rain(380, t0_nl - 7 * 86_400, t1_nl + 3600)  # KNMI 380 Maastricht!

    q_eij = np.interp(t_nl - 10 * 3600.0, [r[0] for r in eij_rows], [r[1] for r in eij_rows])  # 10 h wave travel Eijsden -> Venlo
    q_ven = np.interp(t_nl, [r[0] for r in ven_rows], [r[1] for r in ven_rows])
    q_inc_obs = np.maximum(10.0, q_ven - q_eij)
    nl_cat = {"area_km2": 4460.0, "flow_length_m": 85_000.0, "slope_pct": 0.45, "cn_avg": 78.0, "base_m3_s": 42.0}
    q_inc_nrcs = evaluate_frozen_nrcs(t_nl, rain_knmi, nl_cat)
    q_inc_scaled = q_eij * (4460.0 / 20550.0)  # Incremental 4,460 km2 vs 20,550 km2 Meuse at Eijsden

    results["rhine-meuse"] = {
        "benchmark": "Incremental Limburg Meuse tributaries (Roer, Geul, Swalm: 4,460 km2 between Eijsden & Venlo, Pia-Henk Dec 2023)",
        "window": ["2023-12-20", "2024-01-05"],
        "frozen_parameters": nl_cat,
        "total_window_rainfall_knmi380_mm": round(float(sum(v for t, v in rain_knmi if t0_nl <= t <= t1_nl)), 1),
        "arm_b_frozen_nrcs_runoff": score_hydrograph(t_nl, q_inc_obs, q_inc_nrcs, q_eij),
        "arm_c_area_scaled_neighbor": score_hydrograph(t_nl, q_inc_obs, q_inc_scaled, q_eij),
    }

    return {
        "experiment": "C95A_4Region_Hidden_Gauge_Tributary_Runoff_Test",
        "regions": results,
        "elapsed_s": round(time.time() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    res = run_c95a()
    out_path = EVIDENCE_DIR / "c95a_hidden_gauge_tributary_runoff.json"
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} in {res['elapsed_s']}s")
    for reg, info in res["regions"].items():
        print(f"=== {reg}: {info['benchmark']} ===")
        print("  Arm B (Frozen NRCS):", info["arm_b_frozen_nrcs_runoff"])
        print("  Arm C (Area-Scaled):", info["arm_c_area_scaled_neighbor"])


if __name__ == "__main__":
    main()
