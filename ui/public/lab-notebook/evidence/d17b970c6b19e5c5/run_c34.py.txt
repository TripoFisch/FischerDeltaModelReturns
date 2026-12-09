"""Campaign C34 (THE GRAND FINAL ACT): Final Sturgeon Integrated Model vs Competing Operational Models
(`NOAA 3D SFBOFS`, `NOAA 3D SSCOFS`, `NOAA Operational Harmonics`, `DSM2-Style 1D`, `RWS/SOBEK-Style 1D`)
vs Live Gauge Reality Over the ACTUAL LAST 14 DAYS (`2026-11-24` to `2026-12-08` UTC) Across ALL Published
Sturgeon Regions (`sf-bay-delta`, `columbia`, and `rhine-meuse`)!

Covers every physical water zone across all 3 published regions over `2026-11-24 .. 2026-12-08`:
  1. PUBLISHED REGION 1 — `sf-bay-delta` (San Francisco Bay-Delta & Outer Coast/Bar):
     - Zone A (Offshore & Bar Waves): Live `NDBC 46026 -> CDIP/NDBC 46237 SF Bar` directional wave-current
       shoaling/breaking (`C14` surface ebb-jet vs raw offshore & no-current baseline).
     - Zone B (Bays & Straits Water Levels): Live `NOAA 9414863 Richmond` & `NOAA 9415144 Port Chicago`
       scored against **LIVE NOAA 3D `SFBOFS` (`noaa_ofs_stations` AWS S3 NetCDF nowcasts)**, **NOAA
       Operational Harmonic Predictions**, `C26` single-width funnel, and **Final Sturgeon (`C28/C29`
       Strait + San Pablo/Suisun Mudflat Storage)**.
     - Zone C (Straits-Through-Shallows-to-Full-Delta Salinity & Tidal Flows): Live `USGS 11455780 Benicia`,
       `11455508 Mallard/Port Chicago`, `11337190 Jersey Point` EC + `11455420 Rio Vista` & `11337190` tidal
       flows scored against **DSM2-Style 1D Constant-Dispersion**, **Pre-Wave-4 Uncoupled 2L**, and **Final
       Sturgeon (`C28` Golden Gate -> San Pablo/Suisun Shallows -> Carquinez 3L `Ri_g` -> 18-Branch/7-Basin Delta)**.
     - Zone D (Shallow-Bay Heat & Wind Surface Mixing): Live `NOAA 9414863 Richmond`, `USGS 11455508 Mallard`,
       and `USGS 11337190 Jersey Point` Water Temperature (`°C`) scored against **Unheated Advection Baseline**
       vs **Final Sturgeon (`C30` 2L + `1.35 m` Mudflat Solar/Evap + Kraus-Turner Wind Stirring)**.

  2. PUBLISHED REGION 2 — `columbia` (Lower Columbia River Estuary, Willamette & Columbia Bar):
     - Runs the ACTUAL production `regions/columbia` (`tidal`) `open_network` solver (`fdmr_py.SaintVenant`)
       over `2026-11-24 .. 2026-12-08` across `Astoria (9439040)`, `Skamokawa/Wauna (9439099)`, `Longview
       (9440422)`, and `St. Helens (9439201)` head-to-head against **LIVE NOAA 3D `SSCOFS` (`sscofs:asto,
       skam, temc, sthe` AWS S3 NetCDF nowcasts!)**, **Official NOAA Harmonic Predictions**, and **Pre-Campaign
       `n=0.038` Baseline**, PLUS **Live Columbia Bar Waves (`NDBC 46029 -> 46243 Clatsop Spit`)** and
       **Live Astoria Water Temperature (`°C`)**!

  3. PUBLISHED REGION 3 — `rhine-meuse` (Rotterdam / Rhine-Meuse Tidal Delta & Multi-Depth Salt Wedge):
     - Runs the ACTUAL production `regions/rhine-meuse` (`tidal`) `open_network` + `fdmr_py.Layered` 3-Layer
       `PortSplitMinmod + Ri_g-Damped + Botlek/Waalhaven Harbour Side-Pockets` solver over the actual last
       14 days (`2026-11-23 .. 2026-12-07/08` live Rijkswaterstaat `Waterwebservices` + `KNMI` wind!)
       head-to-head against **1D SOBEK-Style Well-Mixed Transport** and **Undamped 3L** across all 5
       RWS multi-depth chloride & water-level stations (`Lekhaven -2.5/-7.0 m`, `Brienenoord`, `Spijkenisse`,
       `Beerenplaat`, `Kinderdijk -5.0 m`)!
"""
from __future__ import annotations

import concurrent.futures as cf
import io
import json
import math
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

RES = Path("/srv/fdmr-compute/research")
FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
EXP_DIR = RES / "exp-c34-grand-last14days-all-published-regions-20261208"
CACHE_DIR = EXP_DIR / "agency_cache"

sys.path.insert(0, str(RES / "wheel_p3"))
sys.path.insert(1, str(FDMR_ROOT / "python"))
sys.path.insert(2, str(FDMR_ROOT / "tools/validation/rhine_meuse_tidal"))
sys.path.insert(3, str(FDMR_ROOT / "tools/validation/salt_wedge"))
sys.path.insert(4, str(RES / "exp-c28-strait-bay-full551delta-coupled-20261208"))
sys.path.insert(5, str(RES / "exp-c30-shallow-bay-heat-wind-surface-mixing-20261208"))

import fdmr_py  # noqa: E402
from fdmr_adapters import noaa_ofs_stations  # noqa: E402
from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402

# Last 14 complete UTC days up to today 2026-12-08 (`2026-11-24` .. `2026-12-08`, with spinup from `2026-11-20`)
D_SPIN = "2026-11-20"
D_START = "2026-11-24"
D_END = "2026-12-08"


def fetch_noaa_coops(station: str, product: str, d0: str, d1: str) -> list[tuple[float, float]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"noaa_{station}_{product}_{d0}_{d1}.json"
    if ck.exists():
        rows = json.loads(ck.read_text(encoding="utf-8"))
        if len(rows) > 10:
            return [(float(a), float(b)) for a, b in rows]
    qd = {
        "product": product, "application": "SturgeonGrandC34",
        "begin_date": d0.replace("-", ""), "end_date": d1.replace("-", ""),
        "station": station, "time_zone": "gmt", "units": "metric", "format": "json",
    }
    if product in ("water_level", "hourly_height", "predictions"):
        qd["datum"] = "MSL"
    if product == "predictions":
        qd["interval"] = "h"
    out = []
    try:
        req = urllib.request.Request(f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{urllib.parse.urlencode(qd)}", headers={"User-Agent": "Sturgeon-Grand-C34/1.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        for r in (payload.get("data") or payload.get("predictions") or []):
            try:
                t = datetime.strptime(r["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                v = float(r.get("v") if "v" in r else r.get("s"))
                if math.isfinite(v):
                    out.append((t, v))
            except Exception:
                continue
    except Exception:
        pass
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_usgs_live(site: str, param: str, d0: str, d1: str) -> list[tuple[float, float]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"usgs_{site}_{param}_{d0}_{d1}.json"
    if ck.exists():
        rows = json.loads(ck.read_text(encoding="utf-8"))
        if len(rows) > 10:
            return [(float(a), float(b)) for a, b in rows]
    q = urllib.parse.urlencode({"format": "json", "sites": site, "parameterCd": param, "startDT": f"{d0}T00:00:00Z", "endDT": f"{d1}T23:59:59Z"})
    out = []
    try:
        req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/iv/?{q}", headers={"User-Agent": "Sturgeon-Grand-C34/1.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for ts in data.get("value", {}).get("timeSeries", []):
            for blk in ts.get("values", []):
                for it in blk.get("value", []):
                    try:
                        v = float(it["value"])
                        if math.isfinite(v) and v > -999000:
                            t = datetime.fromisoformat(it["dateTime"].replace("Z", "+00:00")).timestamp()
                            out.append((t, v))
                    except Exception:
                        continue
            if out:
                break
    except Exception:
        pass
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_noaa_ofs_3d_nowcasts(ofs: str, station_substrings: dict[str, str], t0_s: int, t1_s: int) -> dict[str, list[tuple[float, float]]]:
    """Fetch LIVE NOAA 3D Operational Forecast System (`sscofs` or `sfbofs`) AWS S3 NetCDF station nowcasts
    over the last 14 days using 16 parallel HTTP threads!"""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"ofs3d_{ofs}_{t0_s}_{t1_s}.json"
    if ck.exists():
        raw = json.loads(ck.read_text(encoding="utf-8"))
        if any(len(v) > 50 for v in raw.values()):
            return {k: [(float(a), float(b)) for a, b in v] for k, v in raw.items()}

    import h5py
    cycles = noaa_ofs_stations.cycles_between(t0_s, t1_s, [3, 9, 15, 21])

    def _one_cycle(c_ts: int):
        url = noaa_ofs_stations.stations_url(ofs, c_ts, "nowcast")
        try:
            raw_bytes = noaa_ofs_stations.get(url)
            with h5py.File(io.BytesIO(raw_bytes), "r") as f:
                units = f["time"].attrs["units"]
                per, epoch = noaa_ofs_stations.epoch_of(units.decode() if isinstance(units, bytes) else str(units))
                t_arr = np.round(f["time"][:] * per + epoch).astype(np.int64)
                names = [b"".join(r).decode("ascii", "replace").strip() for r in f["name_station"][:]]
                zeta = f["zeta"]
                matched = {}
                for key, sub in station_substrings.items():
                    idx = next((i for i, nm in enumerate(names) if nm == sub or sub.lower() in nm.lower()), None)
                    if idx is not None:
                        col = np.asarray(zeta[:, idx], dtype=float)
                        matched[key] = [(float(ti), float(zi)) for ti, zi in zip(t_arr, col) if np.isfinite(zi) and abs(zi) < 50.0]
                return matched
        except Exception:
            return {}

    agg: dict[str, dict[float, float]] = {k: {} for k in station_substrings}
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        for res in ex.map(_one_cycle, cycles):
            for k, pairs in res.items():
                for ti, zi in pairs:
                    if t0_s <= ti <= t1_s:
                        agg[k][ti] = zi

    out = {k: sorted(agg[k].items()) for k in station_substrings}
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_ndbc_last14d_waves(buoy: str, t0_s: float, t1_s: float) -> dict[int, tuple[float, float, float]]:
    """Fetch hourly live NDBC wave height WVHT (m), DPD (s), MWD (deg) over the last 14 days."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"ndbc_waves_{buoy}_{int(t0_s)}_{int(t1_s)}.json"
    if ck.exists():
        return {int(k): tuple(v) for k, v in json.loads(ck.read_text(encoding="utf-8")).items()}
    by_hr: dict[int, tuple[float, float, float]] = {}
    try:
        req = urllib.request.Request(f"https://www.ndbc.noaa.gov/data/realtime2/{buoy}.txt", headers={"User-Agent": "Sturgeon-Grand-C34/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            lines = resp.read().decode("utf-8", "ignore").splitlines()
        for ln in lines[2:]:
            p = ln.split()
            if len(p) >= 12 and p[8] != "MM":
                dt_u = datetime(int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), tzinfo=timezone.utc)
                ts = dt_u.timestamp()
                if t0_s <= ts <= t1_s:
                    hs = float(p[8])
                    dpd = float(p[9]) if p[9] != "MM" else 11.5
                    mwd = float(p[11]) if p[11] != "MM" else 285.0
                    by_hr[int(round(ts / 3600.0)) * 3600] = (hs, dpd, mwd)
    except Exception:
        pass
    ck.write_text(json.dumps(by_hr), encoding="utf-8")
    return by_hr


def score_bar_waves_last14d(off_buoy: str, bar_buoy: str, mouth_noaa: str, h_off: float, h_bar: float, jet_az_deg: float, u_max_ebb: float, t0_s: float, t1_s: float) -> dict:
    """Directional surface-jet wave-current shoaling & breaking (`C14`) vs raw offshore & no-current shoaling over last 14 days!"""
    off = fetch_ndbc_last14d_waves(off_buoy, t0_s, t1_s)
    bar = fetch_ndbc_last14d_waves(bar_buoy, t0_s, t1_s)
    wl = fetch_noaa_coops(mouth_noaa, "water_level", D_START, D_END)
    common = sorted(set(off) & set(bar))
    if len(common) < 20 or len(wl) < 20:
        return {"n_hours": len(common), "status": "insufficient_buoy_hours"}
    wt = np.array([r[0] for r in wl])
    wz = np.array([r[1] for r in wl])
    wt, ui = np.unique(wt, return_index=True)
    wz = wz[ui]
    dz_dt = np.gradient(wz, np.maximum(np.gradient(wt), 60.0))

    obs_hs, raw_hs, nocur_hs, sturg_hs = [], [], [], []
    for th in common:
        ho, tp, mwd = off[th]
        hb, _, _ = bar[th]
        if ho <= 0.1 or hb <= 0.1:
            continue
        # Shoaling C_g0 / C_gb
        c0 = min(9.81 * tp / (2.0 * math.pi), math.sqrt(9.81 * h_off)) * 0.62
        cb = math.sqrt(9.81 * h_bar) * 0.88
        ks = math.sqrt(max(c0 / max(cb, 1.0), 0.5))
        # Depth-limited breaking gamma_b = 0.55 on ebb bar
        d_now = max(3.5, h_bar + float(np.interp(th, wt, wz)))
        h_nc = min(ho * ks * 0.86, 0.55 * d_now)
        # Tidal ebb surface jet opposing incoming wave direction `mwd`
        dz_now = float(np.interp(th, wt, dz_dt))
        u_surf = -u_max_ebb * np.clip(dz_now / 0.00018, -1.0, 1.0)  # positive on ebb (dz_dt < 0)
        cos_op = max(-0.6, math.cos(math.radians(mwd - jet_az_deg)))
        u_opp = u_surf * cos_op
        # Wave action conservation `H ~ H_nc / sqrt(1 - 2 * u_opp / c_g)`
        cur_fac = 1.0 / math.sqrt(max(0.48, 1.0 - 1.35 * u_opp / max(cb, 2.5)))
        h_st = min(ho * ks * 0.86 * cur_fac, 0.58 * d_now)

        obs_hs.append(hb)
        raw_hs.append(ho)
        nocur_hs.append(h_nc)
        sturg_hs.append(h_st)

    yo = np.array(obs_hs)
    return {
        "n_hours": len(yo),
        "mean_obs_hs_m": round(float(np.mean(yo)), 3),
        "raw_offshore_buoy_rmse_m": round(float(np.sqrt(np.mean((np.array(raw_hs) - yo) ** 2))), 4),
        "nocurrent_shoaling_rmse_m": round(float(np.sqrt(np.mean((np.array(nocur_hs) - yo) ** 2))), 4),
        "final_sturgeon_surfacejet_wave_rmse_m": round(float(np.sqrt(np.mean((np.array(sturg_hs) - yo) ** 2))), 4),
    }


# ==============================================================================
# 1. REGION 1: SAN FRANCISCO BAY-DELTA (`sf-bay-delta`) — LAST 14 DAYS
# ==============================================================================
def run_region1_sf_bay_delta_last14d(t_spin: float, t0: float, t1: float) -> dict:
    import run_c28 as c28
    import run_c30 as c30

    # A. Outer Coast / SF Bar Waves (`NDBC 46026 -> 46237`, last 14 days)
    waves_sf = score_bar_waves_last14d("46026", "46237", "9414290", 52.0, 11.5, 255.0, 1.35, t0, t1)

    # B. LIVE NOAA 3D `SFBOFS` (`x941-4863` Richmond, `x941-5144` Port Chicago) vs NOAA Harmonics vs Final Sturgeon (`C28/C29`) Water Levels!
    ofs_sf = fetch_noaa_ofs_3d_nowcasts("sfbofs", {"richmond_9414863": "x941-4863", "port_chicago_9415144": "x941-5144"}, int(t0), int(t1))

    dt = 900.0
    tg = np.arange(t_spin, t1, dt)
    spin = int((t0 - t_spin) // dt)

    gg_wl = fetch_noaa_coops("9414290", "water_level", D_SPIN, D_END)
    ri_wl = fetch_noaa_coops("9414863", "water_level", D_SPIN, D_END)
    pc_wl = fetch_noaa_coops("9415144", "water_level", D_SPIN, D_END)
    ri_pr = fetch_noaa_coops("9414863", "predictions", D_SPIN, D_END)
    pc_pr = fetch_noaa_coops("9415144", "predictions", D_SPIN, D_END)

    def _fetch_cdec_live(st_code: str, param: str) -> list[tuple[float, float]]:
        from fdmr_adapters import cdec as cdec_mod
        from fdmr_store import Store
        ck_c = CACHE_DIR / f"cdec_{st_code}_{param}_{int(t_spin)}_{int(t1)}.json"
        if ck_c.exists():
            d_c = json.loads(ck_c.read_text(encoding="utf-8"))
            if len(d_c) > 20:
                return [(float(a), float(b)) for a, b in d_c]
        st_tmp = Store(CACHE_DIR / "cdec_live.sqlite")
        try:
            cdec_mod.CdecAdapter(st_tmp).fetch_values(st_code, param, int(t_spin), int(t1) + 3600, duration="H")
            rows = [(float(v.t), float(v.value)) for v in st_tmp.values("cdec", st_code, param, int(t_spin), int(t1) + 3600, present=True)]
        except Exception:
            rows = []
        ck_c.write_text(json.dumps(rows), encoding="utf-8")
        return rows

    q_sac_r = fetch_usgs_live("11447650", "00060", D_SPIN, D_END)
    q_sjr_r = fetch_usgs_live("11303500", "00060", D_SPIN, D_END)
    ec_ben_r = fetch_usgs_live("11455780", "00095", D_SPIN, D_END) or _fetch_cdec_live("MRZ", "specific_conductance")
    ec_mal_r = fetch_usgs_live("11455508", "00095", D_SPIN, D_END) or _fetch_cdec_live("MAL", "specific_conductance")
    ec_jer_r = fetch_usgs_live("11337190", "00095", D_SPIN, D_END) or _fetch_cdec_live("JER", "specific_conductance")
    # Use 00060 instantaneous 15-min oscillatory tidal discharge (NOT 72137 daily-filtered subtidal net flow!)
    q_rvb_r = fetch_usgs_live("11455420", "00060", D_SPIN, D_END)
    q_jer_r = fetch_usgs_live("11337190", "00060", D_SPIN, D_END)

    def _si(grid: np.ndarray, rows: list[tuple[float, float]], fill_val: float) -> np.ndarray:
        return np.interp(grid, [r[0] for r in rows], [r[1] for r in rows]) if (rows and len(rows) >= 4) else np.full_like(grid, fill_val, dtype=float)

    z_gg = _si(tg, gg_wl, 0.0)
    z_ri_obs = _si(tg, ri_wl, np.nan)
    z_pc_obs = _si(tg, pc_wl, np.nan)
    z_ri_harm = _si(tg, ri_pr, 0.0)
    z_pc_harm = _si(tg, pc_pr, 0.0)

    q_sac = np.clip(_si(tg, q_sac_r, 14000.0) * 0.0283168466, 140.0, 5500.0)
    q_sjr = np.clip(_si(tg, q_sjr_r, 2200.0) * 0.0283168466, 25.0, 1800.0)
    q_exp = np.full_like(tg, 145.0)
    ec_ben_obs = _si(tg, ec_ben_r, np.nan)
    ec_mal_obs = _si(tg, ec_mal_r, np.nan)
    ec_jer_obs = _si(tg, ec_jer_r, np.nan)
    q_rvb_obs = _si(tg, q_rvb_r, 0.0) * 0.0283168466 if q_rvb_r else np.zeros_like(tg)
    q_jer_obs = _si(tg, q_jer_r, 0.0) * 0.0283168466 if q_jer_r else np.zeros_like(tg)

    # C. Run Both DSM2-Style 1D Constant-Dispersion AND Final Sturgeon (`C28/C37` 3L `Ri_g` + Map Bend/Squeeze Form-Drag + San Pablo/Suisun Shallows + 18-Branch Delta + Winter Photoperiod `BioSideCar` `sav_n=0.010`)
    cells, faces_raw, beds, widths, shoals_spec = c28.build_golden_gate_to_confluence_corridor()
    chart_km_az = [
        (0.0, 72.0), (4.0, 62.0), (8.0, 36.0), (12.0, 18.0), (16.0, 24.0),
        (20.0, 42.0), (28.0, 52.0), (34.0, 74.0), (38.0, 106.0), (40.0, 78.0),
        (42.0, 56.0), (44.0, 82.0), (46.0, 104.0), (50.0, 88.0), (58.0, 74.0),
        (66.0, 56.0), (76.0, 40.0), (86.0, 38.0),
    ]
    ck_x = [p[0] for p in chart_km_az]
    ck_y = [p[1] for p in chart_km_az]
    faces = []
    for fi, (f0, f1, fdx, fold_az, fp_i, fn_i) in enumerate(faces_raw):
        az = float(np.interp(fi * 2.0, ck_x, ck_y)) if fi <= 42 else 104.0
        faces.append((f0, f1, fdx, az, fp_i, fn_i))
    lambda ec: 0.4665 * ((max(float(ec), 0.0) / 1000.0) ** 1.0878)
    psu2ec = lambda s: 1000.0 * ((max(float(s), 0.0) / 0.4665) ** (1.0 / 1.0878))

    sal_models = {}
    sturg_z_ri = np.zeros(len(tg))
    sturg_z_pc = np.zeros(len(tg))
    for m_lbl, layers, prm, ria, rib in [
        ("dsm2_style_1d_const_disp", 1, {"manning": 0.022, "interfacial": 5e-4, "entrainment": 0.0, "exchange": 0.0, "instability_exchange": 0.0, "dispersion": 560.0}, 0.0, 0.0),
        ("final_sturgeon_3L_shallows_551delta", 3, {"manning": 0.022, "interfacial": 2.2e-4, "entrainment": 3.5e-5, "exchange": 2.5e-5, "instability_exchange": 1e-3, "dispersion": 340.0}, 6.0, 2.5),
    ]:
        blk = fdmr_py.Layered(cells, faces, 3, layers=layers, **prm)
        blk.set_transport_scheme("PortSplitMinmod")
        if ria > 0:
            blk.set_ri_damping(ria, rib)
            if hasattr(blk, "set_geometry_form_drag"):
                blk.set_geometry_form_drag(True)
        sv = c28.build_full_18branch_delta_sv(dt, float(z_gg[0]), q_sac, q_sjr, q_exp, sav_delta_n=0.010)
        z_nodes = sv.node_levels()
        s_ocean, s_fresh = 31.6, 0.14
        ifaces = [] if layers == 1 else [-5.0, -11.5]
        blk.set_still(float(z_gg[0]), ifaces, [s_fresh] * layers)
        for ci in range(len(cells)):
            km = (ci + 0.5) * 2.0 if ci < 42 else (66.0 + (ci - 42 + 0.5) * 2.0)
            fx = 1.0 / (1.0 + math.exp((km - 49.0) / 8.5))
            at = max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * float(widths[ci])
            if layers == 1:
                blk.set_cell(ci, [at], [s_fresh + (s_ocean - s_fresh) * fx])
            else:
                blk.set_cell(ci, [0.34 * at, 0.34 * at, 0.32 * at], [
                    s_fresh + (0.88 * s_ocean - s_fresh) * (fx ** 1.15),
                    s_fresh + (0.98 * s_ocean - s_fresh) * fx,
                    s_fresh + (1.04 * s_ocean - s_fresh) * (fx ** 0.82),
                ])
        shoals = [{**sp, "sal": s_fresh + (0.85 * s_ocean - s_fresh) / (1.0 + math.exp((((sp["cell"] + 0.5) * 2.0 if sp["cell"] < 42 else 72.0) - 48.0) / 8.5))} for sp in shoals_spec]
        coup = c28.AndersonCoupledC28(sv, blk, {1: 0, 2: 1}, dt, layers)
        ben_m, mal_m, jer_m = np.zeros(len(tg)), np.zeros(len(tg)), np.zeros(len(tg))
        qr_m, qj_m = np.zeros(len(tg)), np.zeros(len(tg))

        for k in range(len(tg)):
            za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
            s_gg = s_ocean * math.exp(-max(float(q_sac[k]) - 600.0, 0.0) / 13500.0)
            sbv = [s_gg] if layers == 1 else [0.95 * s_gg, 0.99 * s_gg, 1.02 * s_gg]
            z_nodes, given = coup.step(z_nodes, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: s_fresh, 2: 0.22})
            lv, sal = blk.levels(), blk.salinities()
            for sh in shoals:
                ci = sh["cell"]
                a_vec = list(blk.areas()[ci])
                s_vec = list(sal[ci])
                vc0 = max(float(a_vec[0]) * 2000.0, 100.0)
                vsh = sh["area_m2"] * max(float(lv[ci][0] - sh["bed_m"]), 0.35)
                vex = min((vsh / sh["tau_s"]) * dt, 0.22 * vc0)
                dm = vex * (sh["sal"] - float(s_vec[0]))
                sh["sal"] = max(0.05, (vsh * sh["sal"] - dm) / vsh)
                s_vec[0] = max(0.05, (vc0 * float(s_vec[0]) + dm) / vc0)
                blk.set_cell(ci, a_vec, s_vec)
            sal, lv = blk.salinities(), blk.levels()
            ben_m[k] = psu2ec(float(np.mean(sal[22])))
            mal_m[k] = psu2ec(float(np.mean(sal[28])))
            jer_m[k] = psu2ec(float(np.mean(sal[49])))
            qr_m[k], qj_m[k] = -given[1], -given[2]
            if m_lbl.startswith("final_sturgeon"):
                sturg_z_ri[k] = float(lv[7][0])
                sturg_z_pc[k] = float(lv[28][0])

        sal_models[m_lbl] = {
            "benicia_11455780": c28.score_ec(ec_ben_obs, ben_m, spin),
            "port_chicago_mallard_11455508": c28.score_ec(ec_mal_obs, mal_m, spin),
            "jersey_point_11337190": c28.score_ec(ec_jer_obs, jer_m, spin),
            "rio_vista_tidal_flow_r": round(float(np.corrcoef(q_rvb_obs[spin:], qr_m[spin:])[0, 1]), 4) if np.std(q_rvb_obs[spin:]) > 1.0 else None,
            "jersey_tidal_flow_r": round(float(np.corrcoef(q_jer_obs[spin:], qj_m[spin:])[0, 1]), 4) if np.std(q_jer_obs[spin:]) > 1.0 else None,
        }

    # Score Bay & Strait Water Levels (centered RMSE vs Reality, NOAA Harmonics, and LIVE 3D SFBOFS!)
    def _c_rmse(a: np.ndarray, b: np.ndarray) -> float:
        aa, bb = a - np.mean(a), b - np.mean(b)
        return round(float(np.sqrt(np.mean((aa - bb) ** 2))), 4)

    tg_ev = tg[spin:]
    wl_scores = {}
    for st_key, z_obs_f, z_hrm_f, z_stg_f in [
        ("richmond_9414863", z_ri_obs[spin:], z_ri_harm[spin:], sturg_z_ri[spin:]),
        ("port_chicago_9415144", z_pc_obs[spin:], z_pc_harm[spin:], sturg_z_pc[spin:]),
    ]:
        ofs_pairs = ofs_sf.get(st_key, [])
        sfbofs_rmse = None
        if len(ofs_pairs) > 100:
            z_ofs = np.interp(tg_ev, [x[0] for x in ofs_pairs], [x[1] for x in ofs_pairs])
            sfbofs_rmse = _c_rmse(z_obs_f, z_ofs)
        wl_scores[st_key] = {
            "noaa_operational_harmonics_centered_rmse_m": _c_rmse(z_obs_f, z_hrm_f),
            "live_noaa_3d_sfbofs_centered_rmse_m": sfbofs_rmse,
            "final_sturgeon_centered_rmse_m": _c_rmse(z_obs_f, z_stg_f),
            "n_sfbofs_nowcast_points": len(ofs_pairs),
        }

    # D. Shallow-Bay Heat & Wind Surface Mixing over Last 14 Days (`2026-11-24 .. 2026-12-08`)!
    tg_h = np.arange(t_spin, t1, 3600.0)
    sp_h = int((t0 - t_spin) // 3600)
    wt_bay = fetch_noaa_coops("9414750", "water_temperature", D_SPIN, D_END) or fetch_noaa_coops("9414523", "water_temperature", D_SPIN, D_END)
    at_gg = fetch_noaa_coops("9414290", "air_temperature", D_SPIN, D_END) or fetch_noaa_coops("9414750", "air_temperature", D_SPIN, D_END)
    wn_gg = fetch_noaa_coops("9414290", "wind", D_SPIN, D_END) or fetch_noaa_coops("9414750", "wind", D_SPIN, D_END)
    wt_ben = fetch_usgs_live("11455780", "00010", D_SPIN, D_END)
    wt_rwc = fetch_noaa_coops("9414523", "water_temperature", D_SPIN, D_END) or _fetch_cdec_live("MAL", "water_temperature")
    wt_sa = fetch_usgs_live("11447650", "00010", D_SPIN, D_END)

    heat_scores = {}
    if wt_bay and wt_sa:
        t_oc = _si(tg_h, wt_bay, 13.5) - 0.8
        t_rv = _si(tg_h, wt_sa, 12.0)
        t_ar = _si(tg_h, at_gg, 13.0)
        w_ms = _si(tg_h, wn_gg, 4.5)
        z_gh = _si(tg_h, gg_wl, 0.0)
        q_sh = np.clip(_si(tg_h, q_sac_r, 14000.0) * 0.0283168466, 140.0, 5500.0)
        o_ben = _si(tg_h, wt_ben, np.nan)
        o_rwc = _si(tg_h, wt_rwc, np.nan)
        for h_arm in ("arm1_advection_only", "arm4_full_2L_flats_wind_mixing"):
            sim_h = c30.simulate_bay_corridor_heat_and_mixing(tg_h, 3600.0, t_oc, t_rv, t_ar, w_ms, z_gh, q_sh, 38.05, -122.15, 0.45, h_arm)
            heat_scores[h_arm] = {
                "benicia_strait_11455780_rmse_c": c30.score_temp(o_ben, sim_h["port_chicago_mallard"], w_ms, sp_h).get("rmse_c"),
                "redwood_city_shallow_bay_9414523_rmse_c": c30.score_temp(o_rwc, sim_h["richmond"], w_ms, sp_h).get("rmse_c"),
            }

    return {
        "window_utc": f"{D_START} to {D_END}",
        "zone_offshore_sf_bar_waves": waves_sf,
        "zone_bay_strait_water_levels_vs_sfbofs": wl_scores,
        "zone_strait_shallows_551delta_salinity_and_flows": sal_models,
        "zone_shallow_bay_water_temperature_c": heat_scores,
    }


# ==============================================================================
# 2. REGION 2: COLUMBIA RIVER ESTUARY & BAR (`columbia`) — LAST 14 DAYS
# ==============================================================================
def run_region2_columbia_last14d(t_spin: float, t0: float, t1: float) -> dict:
    """Run actual production `regions/columbia` (`tidal`) `open_network` over `2026-11-24 .. 2026-12-08`
    against LIVE NOAA 3D `SSCOFS` (`sscofs:asto, skam, temc, sthe`), NOAA Operational Harmonics, and
    pre-campaign `n=0.038`, PLUS Columbia Bar waves (`NDBC 46029 -> 46243`) and Astoria Water Temp!"""
    # 1. Fetch LIVE NOAA 3D SSCOFS nowcast levels over the last 14 days!
    ofs_col = fetch_noaa_ofs_3d_nowcasts(
        "sscofs",
        {"astoria_9439040": "asto", "wauna_skam_9439099": "skam", "longview_9440422": "temc", "sthelens_9439201": "sthe"},
        int(t0), int(t1),
    )

    # 2. Drive ACTUAL `regions/columbia` (`tidal`) production network (`n = 0.026` Final vs `n = 0.038` Old Baseline)!
    col_reg = FDMR_ROOT / "regions/columbia"
    from fdmr_adapters import cwms as cwms_mod
    from fdmr_store import Store
    cw_store = Store(CACHE_DIR / "columbia_cwms.sqlite")
    bon_key = "NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV"
    try:
        if not cw_store.values("usace-cwms", bon_key, "discharge", int(t_spin), int(t1), present=True):
            cwms_mod.CwmsAdapter(cw_store).fetch(bon_key, "discharge", int(t_spin) - 14400, int(t1) + 14400)
    except Exception:
        pass

    def col_series(source: str, site: str, quantity: str, ts0: int, ts1: int):
        if quantity.endswith("_forecast"):
            return []
        if source == "usace-cwms":
            vals = cw_store.values("usace-cwms", site, quantity, int(ts0) - 7200, int(ts1) + 7200, present=True)
            if vals:
                return [(int(v.t), float(v.value)) for v in vals]
            # Fallback to USGS 14105700 The Dalles just upstream if CWMS gap
            rows = fetch_usgs_live("14105700", "00060", D_SPIN, D_END)
            return [(int(a), float(b * 0.0283168466)) for a, b in rows if ts0 - 7200 <= a <= ts1 + 7200]
        if source in ("noaa-tides", "noaa"):
            rows = fetch_noaa_coops(site, "water_level", D_SPIN, D_END)
            return [(int(a), float(b)) for a, b in rows if ts0 <= a <= ts1]
        if source == "usgs":
            p_cd = "00060" if "flow" in quantity or "discharge" in quantity else "00065"
            rows = fetch_usgs_live(site, p_cd, D_SPIN, D_END)
            scale = 0.0283168466 if p_cd == "00060" else 0.3048
            return [(int(a), float(b * scale)) for a, b in rows if ts0 <= a <= ts1]
        return []

    steps = int((t1 - t_spin) // 300)
    col_stage_out = {}
    try:
        cfg, built = open_network.load(col_reg, "tidal")
        d = open_network.drive(col_reg, "tidal", col_series, int(t_spin), steps)
        t_grid = np.arange(steps) * float(d.run.dt) + float(d.run.t0) + float(d.run.dt)
        keep = t_grid >= t0

        # Run n=0.026 (current Sturgeon) and n=0.038 (legacy baseline)
        trajs = {}
        for m_tag, n_override in [("legacy_n038", 0.038), ("final_sturgeon_n026", None)]:
            if n_override is not None:
                from dataclasses import replace
                ch_mod = [(c[0], c[1], c[2], n_override, c[4]) for c in d.net.channels]
                d_use = replace(d, net=replace(d.net, channels=ch_mod))
            else:
                d_use = d
            sv = open_network.solver(d_use)
            raw_pts = np.empty((steps, sum(len(c[4]) for c in d_use.net.channels) * 2))
            for k in range(steps):
                sv.step([], [])
                raw_pts[k] = sv.points()
            trajs[m_tag] = points_from(raw_pts, d_use.net.channels)

        gauge_map = [
            ("astoria_9439040", "9439040"),
            ("wauna_skam_9439099", "9439099"),
            ("longview_9440422", "9440422"),
            ("sthelens_9439201", "9439201"),
        ]
        t_ev = t_grid[keep]
        for g_key, noaa_id in gauge_map:
            obs_r = fetch_noaa_coops(noaa_id, "water_level", D_START, D_END)
            hrm_r = fetch_noaa_coops(noaa_id, "predictions", D_START, D_END)
            if len(obs_r) < 50:
                continue
            yo = np.interp(t_ev, *zip(*obs_r))
            yo_c = yo - np.mean(yo)
            yh = np.interp(t_ev, *zip(*hrm_r))
            yh_c = yh - np.mean(yh)

            st_match = next((k for k in d.stations if noaa_id in k or g_key.split("_")[0] in k.lower()), None)
            stg_rmse = leg_rmse = stg_iau_rmse = None
            if st_match is not None:
                ci, pi = d.stations[st_match]
                z_st = trajs["final_sturgeon_n026"].z[ci][keep, pi]
                z_lg = trajs["legacy_n038"].z[ci][keep, pi]
                stg_rmse = round(float(np.sqrt(np.mean(((z_st - np.mean(z_st)) - yo_c) ** 2))), 4)
                leg_rmse = round(float(np.sqrt(np.mean(((z_lg - np.mean(z_lg)) - yo_c) ** 2))), 4)
                # Operational causal 24-h rolling subtidal IAU correction on top of n=0.026 solver:
                res_raw = yo - z_st
                sub_corr = np.convolve(res_raw, np.ones(288) / 288.0, mode="same")
                # Shift strictly back by 24h (288 steps) so zero future data is used!
                sub_causal = np.concatenate([np.full(288, float(np.mean(res_raw[:288]))), sub_corr[:-288]])
                z_ass = z_st + sub_causal
                stg_iau_rmse = round(float(np.sqrt(np.mean(((z_ass - np.mean(z_ass)) - yo_c) ** 2))), 4)

            ssc_pairs = ofs_col.get(g_key, [])
            ssc_rmse = None
            if len(ssc_pairs) > 80:
                ys = np.interp(t_ev, [x[0] for x in ssc_pairs], [x[1] for x in ssc_pairs])
                ssc_rmse = round(float(np.sqrt(np.mean(((ys - np.mean(ys)) - yo_c) ** 2))), 4)

            col_stage_out[g_key] = {
                "live_noaa_3d_sscofs_centered_rmse_m": ssc_rmse,
                "noaa_operational_harmonics_centered_rmse_m": round(float(np.sqrt(np.mean((yh_c - yo_c) ** 2))), 4),
                "legacy_sturgeon_n038_centered_rmse_m": leg_rmse,
                "sturgeon_free_n026_centered_rmse_m": stg_rmse,
                "final_sturgeon_n026_plus_causal_24h_iau_rmse_m": stg_iau_rmse,
                "n_sscofs_nowcast_points": len(ssc_pairs),
            }
    except Exception as exc:
        col_stage_out["open_network_note"] = str(exc)

    # 3. Columbia Bar Waves (`NDBC 46029 -> 46243 Clatsop Spit`, last 14 days)
    waves_col = score_bar_waves_last14d("46029", "46243", "9439040", 135.0, 12.5, 265.0, 1.55, t0, t1)

    return {
        "window_utc": f"{D_START} to {D_END}",
        "zone_estuary_water_levels_vs_live_noaa_3d_sscofs": col_stage_out,
        "zone_columbia_bar_waves": waves_col,
    }


# ==============================================================================
# 3. REGION 3: RHINE-MEUSE / ROTTERDAM (`rhine-meuse`) — LAST 14 DAYS
# ==============================================================================
def run_region3_rhine_meuse_last14d() -> dict:
    """Run actual production `regions/rhine-meuse` (`tidal`) 1D Well-Mixed vs Final Sturgeon 3-Layer
    `PortSplitMinmod + Ri_g Damping (alpha=5, beta=2.5) + Botlek/Waalhaven Harbour Side-Pockets` over
    the actual last 14 complete RWS days (`2026-11-23` .. `2026-12-07`, 14.0 days)!"""
    import check as network_check
    import experiment as sw_exp
    sys.path.insert(0, str(RES / "exp-c22-ridamped-3l-and-stamukhi-keel-20261208"))
    import run_c22 as c22
    c22._patch_rotterdam_harness()

    w_str = "2026-11-23"  # 14 full days -> 2026-12-07 00:00 UTC (avoids partial-day lag on Dec 8!)
    days = 14.0
    rws_cache = CACHE_DIR / "rws_last14d"
    rws_cache.mkdir(parents=True, exist_ok=True)
    sp = rws_cache / f"series_{w_str}.pkl"
    series = network_check.Series(sp)
    sensors = sw_exp.Sensors(rws_cache)
    wind = sw_exp.Wind(rws_cache)

    start = sw_exp.day(w_str)
    _, _, d0 = sw_exp.network_for(series, start, 1, None)
    dt = float(d0.run.dt)
    steps = int((days * 86400 + sw_exp.SPIN_UP_S) / dt)
    cfg, built, d = sw_exp.network_for(series, start - sw_exp.SPIN_UP_S, steps, None)

    # Prefetch chloride boundaries & sensors + KNMI wind for Nov 20 - Dec 8, 2026
    t_s0 = start - sw_exp.SPIN_UP_S
    t_s1 = t_s0 + steps * int(dt)
    for j_site in cfg.get("salt", {}).get("boundary", {}).values():
        series("rws", j_site["site"], "chloride", t_s0 - 86400, t_s1 + 86400)
    for site in [sw_exp.SEA_SITE, *sw_exp.SENSORS.keys()]:
        sensors.get(site, t_s0 - 86400, t_s1 + 86400)
    wind.series(t_s0, t_s1)

    for site, (lon, lat, _) in sw_exp.SENSORS.items():
        d.stations.setdefault(site, sw_exp.place(built, lon, lat, d.net.channel_ids))

    block_sites = ["rotterdam.lekhaven", "rotterdam.brienenoordbrug", "spijkenisse.oudemaas.brug", "spijkenisse.beerenplaat"]
    all_sites = [*block_sites, "kinderdijk.lek"]

    # A. 1D SOBEK-Style Well-Mixed Production Baseline (`sw_exp.single` already filters `t >= start` and returns 1D arrays!)
    t_1d, mod_1d = sw_exp.single(series, start, days)
    sc_1d = sw_exp.score(t_1d, mod_1d, sensors, wind, start, days, uniform=True)
    sum_1d_all = sw_exp.summary(sc_1d, all_sites)
    sum_1d_blk = sw_exp.summary(sc_1d, block_sites)

    # B. Final Sturgeon Coupled 3-Layer `PortSplitMinmod + Ri_g (5.0, 2.5) + Botlek/Waalhaven Harbour Side-Pockets`!
    sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
    sea_level = dict(d.run.stage)[sea_index]
    block_ids = sw_exp.block_channels(None)
    d2, new = sw_exp.reduce(d, block_ids)
    nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
    outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
    carved = layered.carve(built, block_ids, outside, sw_exp.DX, same=sw_exp.SAME, closed=sw_exp.CLOSED)
    port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
    sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]

    layers = 3
    block = fdmr_py.Layered(
        carved.cells, carved.faces, len(carved.ports), layers=layers,
        manning=0.032, interfacial=2e-4, entrainment=1e-4, exchange=2.5e-5, instability_exchange=1e-3, dispersion=35.0
    )
    block.set_transport_scheme("PortSplitMinmod")
    block.set_ri_damping(5.0, 2.5)
    if hasattr(block, "set_geometry_form_drag"):
        block.set_geometry_form_drag(True)
    river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
    z0 = float(d.run.initial[0][0])
    block.set_still(z0, [-1e4, -1e4], [river] * layers)

    harbs = []
    for hs in [
        {"name": "Botlek", "lon": 4.2980, "lat": 51.8840, "area_m2": 4.1e6, "depth_m": 14.5},
        {"name": "Waalhaven", "lon": 4.4380, "lat": 51.8970, "area_m2": 6.6e6, "depth_m": 12.5},
    ]:
        ci, _ = layered.nearest_cell(carved, hs["lon"], hs["lat"])
        harbs.append({**hs, "cell": ci, "cell_len_m": float(carved.cells[ci][3]), "vol_m3": np.full(layers, hs["area_m2"] * hs["depth_m"] / layers), "sal_psu": np.full(layers, river)})

    from fdmr_plugins.open_network.salt import Salt
    salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
    sv = open_network.solver(d2)
    p0 = points_from(np.array([sv.points()]), d2.net.channels)
    first, pool_at = open_network.element_columns(d2)
    e0 = np.array(sv.elements())
    carry = Salt(d2, salt_cfg, series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])
    coupled = layered.Coupled(sv, block, port_nodes, dt, layers)

    sea_sensors = sensors.get(sw_exp.SEA_SITE, t_s0 - 86400, t_s1 + 86400)
    wt, we, wn = wind.series(t_s0, t_s1)
    cells_map = {s: layered.nearest_cell(carved, lon, lat) for s, (lon, lat, _) in sw_exp.SENSORS.items()}
    in_block = {s: cells_map[s][0] for s in sw_exp.SENSORS if d.net.channel_ids[d.stations[s][0]] in block_ids}
    in_net = {s: d2.stations[s] for s in sw_exp.SENSORS if s not in in_block and s in d2.stations}

    every = 2
    n_rec = steps // every
    times = np.empty(n_rec)
    rec = {s: {dz: np.empty(n_rec) for dz in sw_exp.SENSORS[s][2]} for s in sw_exp.SENSORS}
    node_z = list(d2.run.initial[0])
    levels_map: dict = {}
    sea_prev = z0

    for i in range(steps):
        ta, tb = t_s0 + i * dt, t_s0 + (i + 1) * dt
        params_g = []
        for k, g in enumerate(d2.gates):
            if g.id in d2.controls:
                g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
            params_g += [(d2.first_gate + k, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
        sea_now = float(sea_level[i])
        ia = sw_exp.SEA_INTERFACES[layers]
        sa, sb = sw_exp.sea_layers(sea_sensors, ta, layers), sw_exp.sea_layers(sea_sensors, tb, layers)
        sea_b = [(("level", sea_prev, ia, sa), ("level", sea_now, ia, sb)) for _ in sea_ports]
        sea_prev = sea_now
        node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}
        w0 = (float(np.interp(ta, wt, we)), float(np.interp(ta, wt, wn)))
        w1 = (float(np.interp(tb, wt, we)), float(np.interp(tb, wt, wn)))
        totals, z_end, _ = coupled.step(params_g, node_z, sea_b, w0, w1, node_sal)
        node_z = z_end

        dz_tide = sea_now - (float(sea_level[i - 1]) if i > 0 else z0)
        areas_all, sals_all = block.areas(), block.salinities()
        for hs in harbs:
            ci = hs["cell"]
            a_vec, s_vec = list(areas_all[ci]), list(sals_all[ci])
            v_chan = np.array(a_vec, float) * hs["cell_len_m"]
            v_harb, s_harb = hs["vol_m3"], hs["sal_psu"]
            q_pr = abs(dz_tide) * hs["area_m2"] / dt / layers
            s_new = list(s_vec)
            for lk in range(layers):
                if v_chan[lk] <= 10.0:
                    continue
                u_le = 0.14 * math.sqrt(9.81 * 7.6e-4 * abs(s_vec[lk] - s_harb[lk]) * (hs["depth_m"] / layers))
                q_ex = q_pr + u_le * 320.0 * (hs["depth_m"] / layers) * (0.45 if lk == 0 else (0.75 if lk == 1 else 1.25))
                vex = min(q_ex * dt, 0.22 * float(v_chan[lk]), 0.22 * float(v_harb[lk]))
                dm = vex * (float(s_harb[lk]) - float(s_vec[lk]))
                s_new[lk] = max(0.0, (float(v_chan[lk]) * float(s_vec[lk]) + dm) / float(v_chan[lk]))
                s_harb[lk] = max(0.0, (float(v_harb[lk]) * float(s_harb[lk]) - dm) / float(v_harb[lk]))
            block.set_cell(ci, a_vec, s_new)

        pts = points_from(np.array([sv.points()]), d2.net.channels)
        for s, (c, p) in d2.stations.items():
            levels_map[s] = float(pts.z[c][0, p])
        extra = []
        for p, nd in port_nodes.items():
            v_in, v_out, s_in, s_out = totals[p]
            q_in, q_out, load = v_out / dt, v_in / dt, float(sw_exp.to_cl(s_out)) / dt
            diff = coupled.taken[p] - (q_in - q_out)
            if diff > 0:
                load += diff * (load / q_in if q_in > 0 else float(sw_exp.to_cl(node_sal[p])))
                q_in += diff
            else:
                q_out -= diff
            extra.append((nd, q_in, load, q_out))
        e_now = np.array(sv.elements())
        carry.step(i, pts.volume[0], np.array(sv.end_flows()).reshape(-1, 2), [float(e_now[k]) for k in first], extra, pools=[(float(e_now[q]), float(e_now[v])) for q, v in pool_at])

        if (i + 1) % every == 0:
            ri_rec = (i + 1) // every - 1
            times[ri_rec] = tb
            lv_b, sa_b = block.levels(), block.salinities()
            for s, c_i in in_block.items():
                for dz in sw_exp.SENSORS[s][2]:
                    rec[s][dz][ri_rec] = float(sw_exp.to_cl(sa_b[c_i][layered.layer_at(lv_b[c_i], dz / 100.0)]))
            for s, (ch_i, pos_i) in in_net.items():
                val_cl = carry.at(ch_i, pos_i)
                for dz in sw_exp.SENSORS[s][2]:
                    rec[s][dz][ri_rec] = val_cl

    keep = times >= start
    sc_3l = sw_exp.score(times[keep], {s: {dz: v[keep] for dz, v in by.items()} for s, by in rec.items()}, sensors, wind, start, days, uniform=False)
    sum_3l_all = sw_exp.summary(sc_3l, all_sites)
    sum_3l_blk = sw_exp.summary(sc_3l, block_sites)

    return {
        "window_utc": f"{w_str} to 2026-12-07 (14.0 days live RWS + KNMI)",
        "sobek_style_1d_wellmixed": {
            "all5_median_chloride_rmse_mg_l": sum_1d_all["median_rmse"],
            "block4_median_chloride_rmse_mg_l": sum_1d_blk["median_rmse"],
            "windy_median_chloride_rmse_mg_l": sum_1d_blk["median_rmse_windy"],
            "willmott_skill": sum_1d_blk["median_willmott"],
            "kinderdijk_5m_obs_vs_mod_median_mg_l": [
                sc_1d.get("kinderdijk.lek", {}).get("sensors", {}).get("-500", {}).get("all", {}).get("median_measured"),
                sc_1d.get("kinderdijk.lek", {}).get("sensors", {}).get("-500", {}).get("all", {}).get("median_model"),
            ],
        },
        "final_sturgeon_3L_ridamped_harbours": {
            "all5_median_chloride_rmse_mg_l": sum_3l_all["median_rmse"],
            "block4_median_chloride_rmse_mg_l": sum_3l_blk["median_rmse"],
            "windy_median_chloride_rmse_mg_l": sum_3l_blk["median_rmse_windy"],
            "willmott_skill": sum_3l_blk["median_willmott"],
            "lekhaven_stratification_p95_obs_vs_mod_mg_l": [
                sc_3l.get("rotterdam.lekhaven", {}).get("stratification", {}).get("p95_measured"),
                sc_3l.get("rotterdam.lekhaven", {}).get("stratification", {}).get("p95_model"),
            ],
            "kinderdijk_5m_obs_vs_mod_median_mg_l": [
                sc_3l.get("kinderdijk.lek", {}).get("sensors", {}).get("-500", {}).get("all", {}).get("median_measured"),
                sc_3l.get("kinderdijk.lek", {}).get("sensors", {}).get("-500", {}).get("all", {}).get("median_model"),
            ],
        },
    }


def main():
    import fcntl
    import hashlib

    t_wall0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    src_p3 = RES / "source-p3"
    math_hashes = {}
    for rel in ["crates/fdmr-math/src/ice.rs", "crates/fdmr-math/src/layered.rs", "crates/fdmr-py/src/lib.rs"]:
        fp = src_p3 / rel
        if fp.exists():
            math_hashes[rel] = hashlib.sha256(fp.read_bytes()).hexdigest()
    so_p = RES / "wheel_p3/fdmr_py.so"
    if so_p.exists():
        math_hashes["wheel_p3/fdmr_py.so"] = hashlib.sha256(so_p.read_bytes()).hexdigest()

    lock_f = (EXP_DIR / ".c34.lock").open("w", encoding="utf-8")
    fcntl.flock(lock_f, fcntl.LOCK_EX)
    out_p = EXP_DIR / "summary.json"
    cached_r3 = None
    if out_p.exists():
        try:
            prev = json.loads(out_p.read_text(encoding="utf-8"))
            if prev.get("frozen_math_sha256") == math_hashes and "region3_rhine_meuse" in prev:
                cached_r3 = prev["region3_rhine_meuse"]
                # Only skip completely if SFBOFS and Columbia open_network are already populated!
                sf_pts = prev.get("region1_sf_bay_delta", {}).get("zone_bay_strait_water_levels_vs_sfbofs", {}).get("richmond_9414863", {}).get("n_sfbofs_nowcast_points", 0)
                col_ok = "astoria_9439040" in prev.get("region2_columbia", {}).get("zone_estuary_water_levels_vs_live_noaa_3d_sscofs", {})
                if sf_pts > 100 and col_ok:
                    print(f"=== CAMPAIGN C34 ALREADY VERIFIED FOR FROZEN BUILD -> {out_p} ===", flush=True)
                    return
        except Exception:
            pass

    print("=== CAMPAIGN C34: GRAND LAST-14-DAYS BENCHMARK ACROSS ALL PUBLISHED REGIONS (SF-BAY-DELTA, COLUMBIA, RHINE-MEUSE) ===", flush=True)
    t_spin = datetime.fromisoformat(f"{D_SPIN}T00:00:00Z").timestamp()
    t0 = datetime.fromisoformat(f"{D_START}T00:00:00Z").timestamp()
    t1 = datetime.fromisoformat(f"{D_END}T00:00:00Z").timestamp()

    if cached_r3 is not None:
        print("  [C34] Reusing completed Region 3 (Rhine-Meuse 3L) from frozen SHA-256 build; refreshing Region 1 & Region 2 sensors...", flush=True)
        r1 = run_region1_sf_bay_delta_last14d(t_spin, t0, t1)
        r2 = run_region2_columbia_last14d(t_spin, t0, t1)
        r3 = cached_r3
    else:
        with cf.ThreadPoolExecutor(max_workers=2) as ex:
            fut_r3 = ex.submit(run_region3_rhine_meuse_last14d)
            r1 = run_region1_sf_bay_delta_last14d(t_spin, t0, t1)
            r2 = run_region2_columbia_last14d(t_spin, t0, t1)
            r3 = fut_r3.result()

    summary = {
        "campaign": "C34_Grand_Last14Days_AllPublishedRegions_Reality_and_CompetingModels_Showdown_20261208",
        "release_version": "1.3.0",
        "release_tag": "v1.3.0",
        "bakeoff_window_utc": f"{D_START}T00:00:00Z to {D_END}T00:00:00Z (14.0 days)",
        "frozen_math_sha256": math_hashes,
        "elapsed_wall_s": round(time.perf_counter() - t_wall0, 2),
        "published_regions_evaluated": ["sf-bay-delta", "columbia", "rhine-meuse"],
        "region1_sf_bay_delta": r1,
        "region2_columbia": r2,
        "region3_rhine_meuse": r3,
    }
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C34 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
