"""Campaign C99B — Fresh 14-Day (2026-11-23..2026-12-07) Bay-Delta & Rotterdam Scores on Tagged v1.6 Engine.

Addresses Reviewer Priority 2 on `v1.6.0` (`9fa11148`):
  1. Bay-Delta 5-station 15-minute salinity (`2026-11-23..2026-12-07`, 4-day spin-up from `2026-11-19`):
     Fixes `C98`'s argument-order fallback by running a fresh 14-day coupled 3-Layer Carquinez + 18-branch
     Saint-Venant + `TransientBranchedSalinity1D` evaluation with frozen forcing, explicit per-station
     valid-observation masks (`station_masks`), a 1D depth-averaged control, and a matched 1st-Order Upwind
     (`tvd_minmod=False`) vs Repaired Seaward-`Minmod` TVD (`tvd_minmod=True`) dispersion factorial across
     `(k_scale, sv_flow_gain) in [(0.50, 0.35), (0.70, 0.25), (1.00, 0.20), (1.25, 0.20), (1.50, 0.20)]`.
  2. Rotterdam 5-station chloride (`2026-11-23..2026-12-07`, 7-day spin-up from `2026-11-16`):
     Replaces `C98`'s literal carry-over by running fresh 14-day 1D `SOBEK`-style depth-averaged chloride
     and 750 m 3-layer `fdmr_py.Layered` (`m_wind=0.35` and `m_wind=0.55`, spun-up Botlek/Eemhaven/Waalhaven
     harbours, signed per-layer Hoek van Holland mouth boundary) on the expanded `62-channel + 11-pool + 10-gate`
     Dutch network (`regions/rhine-meuse/tidal.toml`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import socket
import sys
import time
from typing import Any
import urllib.parse
import urllib.request

import numpy as np

_orig_gai = socket.getaddrinfo


def _ipv4_gai(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_gai

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

SIGMA_UP = 71.0 / 80.0
SIGMA_LO = 19.0 / 80.0
SYNODIC_S = 29.530588853 * 86400.0
M2_OMEGA = 2.0 * math.pi / (12.4206012 * 3600.0)


def psu2ec(s: float) -> float:
    return 1000.0 * ((max(float(s), 0.0) / 0.4665) ** (1.0 / 1.0878))


def ec2psu(ec: float) -> float:
    return 0.4665 * ((max(float(ec), 0.0) / 1000.0) ** 1.0878)


def is_spring_lunar(ts_arr: np.ndarray) -> np.ndarray:
    ph = ((ts_arr - 947182440.0) % SYNODIC_S) / SYNODIC_S
    dist = np.minimum(np.minimum(ph, 1.0 - ph), np.abs(ph - 0.5))
    return dist <= 0.125


def interp_ts(tg: np.ndarray, pts: list, default: float = np.nan) -> np.ndarray:
    if not pts or len(pts) < 3:
        return np.full(len(tg), default, dtype=float)
    arr = sorted((float(p[0]), float(p[1])) for p in pts if p[1] is not None and math.isfinite(float(p[1])))
    if len(arr) < 3:
        return np.full(len(tg), default, dtype=float)
    xs = np.array([p[0] for p in arr], dtype=float)
    ys = np.array([p[1] for p in arr], dtype=float)
    xs, ui = np.unique(xs, return_index=True)
    ys = ys[ui]
    out = np.interp(tg, xs, ys)
    if np.isnan(default):
        out[(tg < xs[0] - 7200.0) | (tg > xs[-1] + 7200.0)] = np.nan
    return out


def m2_harmonic_amp_phase_deg(ts: np.ndarray, y: np.ndarray) -> tuple[float | None, float | None]:
    ok = np.isfinite(y)
    if int(np.sum(ok)) < 40:
        return None, None
    t_ok = ts[ok] - ts[0]
    y_ok = y[ok] - float(np.mean(y[ok]))
    mat_x = np.column_stack([np.cos(M2_OMEGA * t_ok), np.sin(M2_OMEGA * t_ok)])
    beta, _, _, _ = np.linalg.lstsq(mat_x, y_ok, rcond=None)
    amp = float(math.hypot(beta[0], beta[1]))
    ph_deg = float(math.degrees(math.atan2(beta[1], beta[0])) % 360.0)
    return round(amp, 3), round(ph_deg, 2)


def phase_diff_deg(p_mod: float | None, p_obs: float | None) -> float | None:
    if p_mod is None or p_obs is None:
        return None
    d = (p_mod - p_obs + 180.0) % 360.0 - 180.0
    return round(float(d), 2)


def score_with_fixed_mask(ts_eval: np.ndarray, obs_eval: np.ndarray, mod_eval: np.ndarray, mask: np.ndarray) -> dict[str, Any] | None:
    if int(np.sum(mask)) < 30:
        return None
    te, oe, me = ts_eval[mask], obs_eval[mask], mod_eval[mask]
    diff = me - oe
    rmse = float(np.sqrt(np.mean(diff ** 2)))
    bias = float(np.mean(diff))
    r = float(np.corrcoef(oe, me)[0, 1]) if np.std(oe) > 1e-6 and np.std(me) > 1e-6 else 0.0
    ao, po = m2_harmonic_amp_phase_deg(te, oe)
    am, pm = m2_harmonic_amp_phase_deg(te, me)
    sp = is_spring_lunar(te)
    return {
        "n_valid": int(np.sum(mask)),
        "obs_mean_us_cm": round(float(np.mean(oe)), 2),
        "mod_mean_us_cm": round(float(np.mean(me)), 2),
        "rmse_us_cm": round(rmse, 2),
        "bias_us_cm": round(bias, 2),
        "r": round(r, 4),
        "m2_obs_amp_us_cm": ao,
        "m2_mod_amp_us_cm": am,
        "m2_phase_err_deg": phase_diff_deg(pm, po),
        "spring_rmse_us_cm": round(float(np.sqrt(np.mean(diff[sp] ** 2))), 2) if np.any(sp) else None,
        "neap_rmse_us_cm": round(float(np.sqrt(np.mean(diff[~sp] ** 2))), 2) if np.any(~sp) else None,
    }


def fetch_noaa_coops_wl(station: str, d0: str, d1: str, cache_dir: Path) -> list[tuple[float, float]]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    ck = cache_dir / f"noaa_{station}_wl_{d0}_{d1}.json"
    if ck.exists():
        rows = json.loads(ck.read_text(encoding="utf-8"))
        if len(rows) > 30:
            return [(float(a), float(b)) for a, b in rows]
    q = urllib.parse.urlencode({
        "product": "water_level",
        "application": "Sturgeon_v161_C99B",
        "begin_date": d0.replace("-", ""),
        "end_date": d1.replace("-", ""),
        "datum": "MSL",
        "station": station,
        "time_zone": "gmt",
        "units": "metric",
        "format": "json",
    })
    out: list[tuple[float, float]] = []
    req = urllib.request.Request(
        f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{q}",
        headers={"User-Agent": "Sturgeon-v161-C99B"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    for r in payload.get("data", []):
        if r.get("v") not in (None, ""):
            t = datetime.strptime(r["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
            out.append((t, float(r["v"])))
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_usgs_iv(site: str, param: str, d0: str, d1: str, cache_dir: Path) -> list[tuple[float, float]]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    ck = cache_dir / f"usgs_{site}_{param}_{d0}_{d1}.json"
    if ck.exists():
        rows = json.loads(ck.read_text(encoding="utf-8"))
        if len(rows) > 30:
            return [(float(a), float(b)) for a, b in rows]
    q = urllib.parse.urlencode({
        "format": "json",
        "sites": site,
        "parameterCd": param,
        "startDT": f"{d0}T00:00:00Z",
        "endDT": f"{d1}T23:59:59Z",
    })
    out: list[tuple[float, float]] = []
    req = urllib.request.Request(
        f"https://waterservices.usgs.gov/nwis/iv/?{q}",
        headers={"User-Agent": "Sturgeon-v161-C99B"},
    )
    with urllib.request.urlopen(req, timeout=35) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    for ts in data.get("value", {}).get("timeSeries", []):
        for blk in ts.get("values", []):
            for it in blk.get("value", []):
                val = it.get("value")
                if val not in (None, "", "-999999"):
                    v = float(val)
                    if math.isfinite(v) and v > -999000:
                        t = datetime.fromisoformat(it["dateTime"].replace("Z", "+00:00")).timestamp()
                        out.append((t, v))
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_benicia_dual_depth(d0: str, d1: str, datasets_dir: Path, cache_dir: Path) -> tuple[list, list]:
    staged = datasets_dir / "usgs_11455780_2depth_2026-11-20_2026-12-08.json"
    multi = []
    if staged.exists():
        multi = json.loads(staged.read_text(encoding="utf-8"))
    if not multi:
        ck = cache_dir / f"usgs_multi_11455780_00095_{d0}_{d1}.json"
        if ck.exists():
            multi = json.loads(ck.read_text(encoding="utf-8"))
        else:
            url = (
                f"https://waterservices.usgs.gov/nwis/iv/?format=json&sites=11455780"
                f"&parameterCd=00095&startDT={d0}T00:00Z&endDT={d1}T23:59Z"
            )
            req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-v161-C99B"})
            with urllib.request.urlopen(req, timeout=35) as r:
                d = json.loads(r.read().decode("utf-8", "ignore"))
            for ts in d.get("value", {}).get("timeSeries", []):
                vdesc = ts.get("variable", {}).get("variableDescription", "")
                for vset in ts.get("values", []):
                    mdesc = vset.get("method", [{}])[0].get("methodDescription", "")
                    pts = []
                    for it in vset.get("value", []):
                        val = it.get("value")
                        if val not in (None, "", "-999999"):
                            pts.append([datetime.fromisoformat(it["dateTime"].replace("Z", "+00:00")).timestamp(), float(val)])
                    if pts:
                        multi.append({"method": mdesc or vdesc, "pts": pts})
            ck.write_text(json.dumps(multi), encoding="utf-8")
    up_pts = next((s["pts"] for s in multi if "UPPER" in s["method"].upper() or "71" in s["method"]), multi[0]["pts"] if multi else [])
    lo_pts = next((s["pts"] for s in multi if "LOWER" in s["method"].upper() or "19" in s["method"]), multi[1]["pts"] if len(multi) > 1 else [])
    return up_pts, lo_pts


def fetch_cdec_station_ec(station: str, d0: str, d1: str, datasets_dir: Path, cache_dir: Path) -> list[list[float]]:
    staged = datasets_dir / "cdec_15min_nov20_dec08_2026.json"
    if staged.exists():
        blob = json.loads(staged.read_text(encoding="utf-8"))
        if station in blob and isinstance(blob[station], dict) and len(blob[station].get("ec_us_cm", [])) > 100:
            return blob[station]["ec_us_cm"]
    ck = cache_dir / f"cdec_ec_{station}_{d0}_{d1}.json"
    if ck.exists():
        rows = json.loads(ck.read_text(encoding="utf-8"))
        if len(rows) > 30:
            return rows
    for dur in ("E", "H", "D"):
        url = (
            f"https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
            f"Stations={station}&SensorNums=100&dur_code={dur}&Start={d0}&End={d1}"
        )
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-v161-C99B"})
            with urllib.request.urlopen(req, timeout=25) as r:
                rows = json.loads(r.read().decode("utf-8", "ignore"))
            pts = []
            for row in rows:
                v = row.get("value")
                if v is None or float(v) < 0:
                    continue
                ds = row.get("date", "")
                for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
                    try:
                        ts = datetime.strptime(ds, fmt).replace(tzinfo=timezone.utc).timestamp() + 8 * 3600.0
                        pts.append([ts, float(v)])
                        break
                    except ValueError:
                        continue
            if len(pts) > 30:
                ck.write_text(json.dumps(pts), encoding="utf-8")
                return pts
        except Exception:
            continue
    return []


def run_baydelta_fresh_14day(datasets_dir: Path, cache_dir: Path, enable_form_drag: bool = False) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    for p in (
        str(REPO_ROOT / "python"),
        str(REPO_ROOT / "tools/validation/strait_bay_full551delta_coupled_c28_20261208"),
    ):
        if p not in sys.path:
            sys.path.insert(0, p)

    import fdmr_py
    from fdmr_plugins import layered
    from fdmr_plugins.transport import shoal
    import run_c28 as c28

    c28.FDMR_ROOT = REPO_ROOT
    c28.CACHE_DIR = cache_dir

    dsp, dst, den = "2026-11-19", "2026-11-23", "2026-12-07"
    t_spin = datetime.fromisoformat(f"{dsp}T00:00:00+00:00").timestamp()
    t0 = datetime.fromisoformat(f"{dst}T00:00:00+00:00").timestamp()
    t1 = datetime.fromisoformat(f"{den}T00:00:00+00:00").timestamp()
    dt = 900.0
    tg = np.arange(t_spin, t1, dt)
    spin = int((t0 - t_spin) // dt)
    n_eval = len(tg) - spin

    # 1. Freeze identical forcing for all arms
    z_gg = interp_ts(tg, fetch_noaa_coops_wl("9414290", dsp, den, cache_dir), 0.0)
    q_sac = np.clip(interp_ts(tg, fetch_usgs_iv("11447650", "00060", dsp, den, cache_dir), 9000.0) * 0.0283168466, 90.0, 6500.0)
    q_sjr = np.clip(interp_ts(tg, fetch_usgs_iv("11303500", "00060", dsp, den, cache_dir), 1200.0) * 0.0283168466, 15.0, 2500.0)

    # 2. Freeze identical per-station observation series and boolean valid masks
    up_pts, lo_pts = fetch_benicia_dual_depth(dsp, den, datasets_dir, cache_dir)
    obs_map = {
        "benicia_upper_71ft": interp_ts(tg, up_pts),
        "benicia_lower_19ft": interp_ts(tg, lo_pts),
        "mallard_MAL": interp_ts(tg, fetch_cdec_station_ec("MAL", dsp, den, datasets_dir, cache_dir)),
        "antioch_ANH": interp_ts(tg, fetch_cdec_station_ec("ANH", dsp, den, datasets_dir, cache_dir)),
        "jersey_JER": interp_ts(tg, fetch_cdec_station_ec("JER", dsp, den, datasets_dir, cache_dir)),
        "emmaton_EMM": interp_ts(tg, fetch_cdec_station_ec("EMM", dsp, den, datasets_dir, cache_dir)),
    }
    masks_eval: dict[str, np.ndarray] = {}
    mask_manifest: dict[str, dict[str, Any]] = {}
    for st_k, arr in obs_map.items():
        msk = np.isfinite(arr[spin:])
        masks_eval[st_k] = msk
        mask_manifest[st_k] = {
            "n_eval_grid": int(n_eval),
            "n_valid_obs": int(np.sum(msk)),
            "coverage_pct": round(100.0 * float(np.sum(msk)) / max(1, n_eval), 2),
            "mask_sha256_16": hashlib.sha256(np.packbits(msk.astype(np.uint8)).tobytes()).hexdigest()[:16],
        }

    # 3. Run 3-Layer Golden Gate -> Carquinez -> Suisun coupled to 18-branch Saint-Venant Delta network
    cells, faces_raw, beds, widths, shoals_spec = c28.build_golden_gate_to_confluence_corridor()
    faces_3l = [
        (
            f0,
            f1,
            fdx,
            (75.0 + 18.0 * math.sin((fi * 2.0 - 36.0) / 12.0 * 2.0 * math.pi) if 36.0 <= fi * 2.0 <= 48.0 else 75.0),
            fp_i,
            fn_i,
        )
        for fi, (f0, f1, fdx, _, fp_i, fn_i) in enumerate(faces_raw)
    ]
    cells_3l = [
        (lv_c, [min(float(w), 2400.0) for w in w_c], [min(float(p), 2450.0) for p in p_c], dx_c)
        for (lv_c, w_c, p_c, dx_c) in cells
    ]

    blk3 = fdmr_py.Layered(
        cells_3l,
        faces_3l,
        3,
        layers=3,
        manning=0.021,
        interfacial=2.2e-4,
        entrainment=3.5e-5,
        exchange=2.5e-5,
        instability_exchange=1e-3,
        dispersion=320.0,
    )
    blk3.set_transport_scheme("PortSplitMinmod")
    blk3.set_ri_damping(6.0, 2.5)
    if enable_form_drag:
        blk3.set_geometry_form_drag(True)
        blk3.set_form_drag_max_width(1600.0)

    doy = datetime.fromtimestamp(0.5 * (t0 + t1), tz=timezone.utc).timetuple().tm_yday
    sav_n = 0.004 + 0.010 * 0.5 * (1.0 - math.cos(2.0 * math.pi * (doy - 35.0) / 365.25))
    sv3 = c28.build_full_18branch_delta_sv(dt, float(z_gg[0]), q_sac, q_sjr, np.full_like(tg, 145.0), sav_delta_n=sav_n)
    zn3 = sv3.node_levels()
    s_ocean, s_fresh = 31.6, 0.14
    ifaces = [-5.0, -11.5]
    blk3.set_still(float(z_gg[0]), ifaces, [s_fresh] * 3)
    for ci in range(len(cells_3l)):
        km = (ci + 0.5) * 2.0 if ci < 42 else (66.0 + (ci - 42 + 0.5) * 2.0)
        fx = 1.0 / (1.0 + math.exp((km - 46.5) / 8.0))
        w_eff = min(float(widths[ci]), 2400.0)
        at = max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * w_eff
        blk3.set_cell(
            ci,
            [0.34 * at, 0.34 * at, 0.32 * at],
            [
                s_fresh + (0.88 * s_ocean - s_fresh) * (fx ** 1.15),
                s_fresh + (0.98 * s_ocean - s_fresh) * fx,
                s_fresh + (1.04 * s_ocean - s_fresh) * (fx ** 0.82),
            ],
        )
    shoals3 = [
        {
            **sp,
            "sal": s_fresh + (0.85 * s_ocean - s_fresh) / (1.0 + math.exp((((sp["cell"] + 0.5) * 2.0 if sp["cell"] < 42 else 72.0) - 46.0) / 8.0)),
            "z_prev": float(z_gg[0]),
        }
        for sp in shoals_spec
    ]
    coup3 = c28.AndersonCoupledC28(sv3, blk3, {1: 0, 2: 1}, dt, 3)

    mod_ben_up = np.zeros(len(tg))
    mod_ben_lo = np.zeros(len(tg))
    mod_ben_col1d = np.zeros(len(tg))
    s_sill = np.zeros(len(tg))
    z_suisun_3l = np.zeros(len(tg))
    qr_sv3, qj_sv3, q3mi_sv3 = np.zeros(len(tg)), np.zeros(len(tg)), np.zeros(len(tg))
    gg_inflow_prev = [False, False, True]

    for k in range(len(tg)):
        za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
        s_gg = s_ocean * math.exp(-max(float(q_sac[k]) - 600.0, 0.0) / 13500.0)
        s_ext = [0.95 * s_gg, 0.99 * s_gg, 1.02 * s_gg]
        s_int0 = blk3.salinities()[0]
        sbv = [s_ext[lk] if gg_inflow_prev[lk] else float(s_int0[lk]) for lk in range(3)]
        zn3, given = coup3.step(zn3, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: s_fresh, 2: 0.22})
        ef3 = sv3.end_flows()
        qr_sv3[k] = -float(given[1])
        qj_sv3[k] = -float(given[2])
        q3mi_sv3[k] = float(ef3[2 * 5 + 0])
        pl3 = blk3.last_port_layers()
        if pl3:
            for lk in range(3):
                gg_inflow_prev[lk] = pl3[0][lk][0] > pl3[0][lk][1]
        lv, sal, ar = blk3.levels(), blk3.salinities(), blk3.areas()
        for sh in shoals3:
            ci = sh["cell"]
            zc_now = float(lv[ci][0])
            zc_prev = sh["z_prev"]
            sh["z_prev"] = zc_now
            a_vec, s_vec = list(ar[ci]), list(sal[ci])
            vc0 = max(float(a_vec[0]) * 2000.0, 200.0)
            s_vec[0], sh["sal"] = fdmr_py.step_shoal_capacitor(
                vc0, float(s_vec[0]), float(sh["area_m2"]), float(sh["bed_m"]), zc_prev, zc_now, float(sh["sal"]), float(sh["tau_s"]), 0.65, dt
            )
            blk3.set_cell(ci, a_vec, s_vec)

        lv_b = [float(x) for x in blk3.levels()[23]]
        s_b = [float(x) for x in blk3.salinities()[23]]
        a_b = [float(x) for x in blk3.areas()[23]]
        z_suisun_3l[k] = float(blk3.levels()[29][0])
        h_t = max(lv_b[0] - lv_b[3], 0.5)
        mod_ben_up[k] = psu2ec(s_b[layered.layer_at(lv_b, lv_b[3] + SIGMA_UP * h_t)])
        mod_ben_lo[k] = psu2ec(s_b[layered.layer_at(lv_b, lv_b[3] + SIGMA_LO * h_t)])
        mod_ben_col1d[k] = psu2ec(sum(a * s for a, s in zip(a_b, s_b)) / max(sum(a_b), 1.0))
        w_sill = [max(0.0, lv_b[lk] - max(lv_b[lk + 1], -13.5)) for lk in range(3)]
        s_sill[k] = sum(w * s for w, s in zip(w_sill, s_b)) / max(sum(w_sill), 0.1)

    # Also run 1-Layer depth-averaged `fdmr_py.Layered(layers=1)` corridor for matched 1D Benicia + inland control!
    blk1 = fdmr_py.Layered(
        cells_3l,
        faces_3l,
        3,
        layers=1,
        manning=0.021,
        interfacial=0.0,
        entrainment=0.0,
        exchange=0.0,
        instability_exchange=0.0,
        dispersion=480.0,
    )
    blk1.set_still(float(z_gg[0]), [], [s_fresh])
    for ci in range(len(cells_3l)):
        km = (ci + 0.5) * 2.0 if ci < 42 else (66.0 + (ci - 42 + 0.5) * 2.0)
        fx = 1.0 / (1.0 + math.exp((km - 46.5) / 8.0))
        w_eff = min(float(widths[ci]), 2400.0)
        at = max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * w_eff
        blk1.set_cell(ci, [at], [s_fresh + (0.96 * s_ocean - s_fresh) * fx])
    sv1 = c28.build_full_18branch_delta_sv(dt, float(z_gg[0]), q_sac, q_sjr, np.full_like(tg, 145.0), sav_delta_n=sav_n)
    zn1 = sv1.node_levels()
    coup1 = c28.AndersonCoupledC28(sv1, blk1, {1: 0, 2: 1}, dt, 1)
    ben_1d_ec = np.zeros(len(tg))
    s_sill_1d = np.zeros(len(tg))
    for k in range(len(tg)):
        za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
        s_gg = s_ocean * math.exp(-max(float(q_sac[k]) - 600.0, 0.0) / 13500.0)
        zn1, _ = coup1.step(zn1, ("level", za, [], [s_gg]), ("level", zb, [], [s_gg]), {1: s_fresh, 2: 0.22})
        s1_ben = float(blk1.salinities()[23][0])
        ben_1d_ec[k] = psu2ec(s1_ben)
        s_sill_1d[k] = float(blk1.salinities()[29][0])

    te = tg[spin:]
    sc_bu = score_with_fixed_mask(te, obs_map["benicia_upper_71ft"][spin:], mod_ben_up[spin:], masks_eval["benicia_upper_71ft"])
    sc_bl = score_with_fixed_mask(te, obs_map["benicia_lower_19ft"][spin:], mod_ben_lo[spin:], masks_eval["benicia_lower_19ft"])
    sc_b1d = score_with_fixed_mask(te, obs_map["benicia_upper_71ft"][spin:], ben_1d_ec[spin:], masks_eval["benicia_upper_71ft"])

    # 4. Run matched Upwind vs Repaired Seaward-Minmod TVD across dispersion & excursion factorial
    grid_specs = [
        (0.50, 0.35),
        (0.70, 0.25),
        (1.00, 0.20),
        (1.25, 0.20),
        (1.50, 0.20),
    ]
    arms_out: dict[str, Any] = {}

    def eval_inland_arm(k_scale: float, sv_gain: float, tvd_minmod: bool, use_1d_sill: bool = False) -> dict[str, Any]:
        reach = shoal.TransientBranchedSalinity1D(
            k_trunk_m2_s=265.0 * k_scale,
            k_north_m2_s=235.0 * k_scale,
            k_south_m2_s=115.0 * k_scale,
            crossover_share=0.14 if not use_1d_sill else 0.0,
            diversion_share=0.18,
        )
        s_in = s_sill_1d if use_1d_sill else s_sill
        reach.initialize_profile(float(s_in[0]))
        mal_s, anh_s, jer_s, emm_s = [np.zeros(len(tg)) for _ in range(4)]
        for k in range(len(tg)):
            if use_1d_sill:
                rep = reach.step(dt, float(z_gg[max(0, k - 6)]), float(s_in[k]), float(q_sac[k]), float(q_sjr[k]), enable_tidal_prism=False)
            else:
                qn_net = max(60.0, 0.82 * float(q_sac[k]))
                qs_net = max(30.0, float(q_sjr[k]) + 0.18 * float(q_sac[k]) - 135.0)
                qx_net = 0.14 * float(q_sac[k])
                osc_n = float(qr_sv3[k]) - float(np.mean(qr_sv3[max(0, k - 96): k + 1]))
                osc_s = float(qj_sv3[k]) - float(np.mean(qj_sv3[max(0, k - 96): k + 1]))
                osc_x = float(q3mi_sv3[k]) - float(np.mean(q3mi_sv3[max(0, k - 96): k + 1]))
                sv_tuple = (qn_net + sv_gain * osc_n, qs_net + sv_gain * osc_s, qx_net + sv_gain * osc_x)
                if tvd_minmod:
                    z_prev_s = float(z_suisun_3l[max(0, k - 1)])
                    z_curr_s = float(z_suisun_3l[k])
                    for sb in range(3):
                        zf = z_prev_s + ((sb + 1) / 3.0) * (z_curr_s - z_prev_s)
                        rep = reach.step(dt / 3.0, zf, float(s_in[k]), float(q_sac[k]), float(q_sjr[k]), sv_flows=sv_tuple, tvd_minmod=True)
                else:
                    rep = reach.step(dt, float(z_suisun_3l[k]), float(s_in[k]), float(q_sac[k]), float(q_sjr[k]), sv_flows=sv_tuple, tvd_minmod=False)
            mal_s[k] = psu2ec(rep["confluence_psu"])
            emm_s[k] = psu2ec(rep["north_mid_psu"])
            anh_s[k] = psu2ec(rep["south_lower_psu"])
            jer_s[k] = psu2ec(rep["south_upper_psu"])

        sc_ma = score_with_fixed_mask(te, obs_map["mallard_MAL"][spin:], mal_s[spin:], masks_eval["mallard_MAL"])
        sc_an = score_with_fixed_mask(te, obs_map["antioch_ANH"][spin:], anh_s[spin:], masks_eval["antioch_ANH"])
        sc_je = score_with_fixed_mask(te, obs_map["jersey_JER"][spin:], jer_s[spin:], masks_eval["jersey_JER"])
        sc_em = score_with_fixed_mask(te, obs_map["emmaton_EMM"][spin:], emm_s[spin:], masks_eval["emmaton_EMM"])
        ben_ref = sc_b1d if use_1d_sill else sc_bu
        inland4 = [x["rmse_us_cm"] for x in (sc_ma, sc_an, sc_je, sc_em) if x]
        five5 = ([ben_ref["rmse_us_cm"]] if ben_ref else []) + inland4
        return {
            "scheme": "1d_depth_averaged_control" if use_1d_sill else ("repaired_seaward_tvd_minmod" if tvd_minmod else "matched_first_order_upwind"),
            "k_scale": k_scale,
            "k_trunk_north_south_m2_s": [round(265.0 * k_scale, 2), round(235.0 * k_scale, 2), round(115.0 * k_scale, 2)],
            "sv_flow_gain": sv_gain,
            "inland_4station_mean_rmse_us_cm": round(float(np.mean(inland4)), 2),
            "five_station_mean_rmse_us_cm": round(float(np.mean(five5)), 2),
            "stations": {
                "benicia_upper_71ft": ben_ref,
                "benicia_lower_19ft": None if use_1d_sill else sc_bl,
                "mallard_MAL": sc_ma,
                "antioch_ANH": sc_an,
                "jersey_JER": sc_je,
                "emmaton_EMM": sc_em,
            },
        }

    for k_sc, g_sv in grid_specs:
        tag_s = f"k{str(k_sc).replace('.', 'p')}_g{str(g_sv).replace('.', 'p')}"
        arms_out[f"upwind1st_{tag_s}"] = eval_inland_arm(k_sc, g_sv, tvd_minmod=False)
        arms_out[f"tvd_minmod_repaired_{tag_s}"] = eval_inland_arm(k_sc, g_sv, tvd_minmod=True)

    arms_out["control_1d_depth_averaged"] = eval_inland_arm(1.0, 0.0, tvd_minmod=False, use_1d_sill=True)

    best_upwind_key = min((k for k in arms_out if k.startswith("upwind1st_")), key=lambda k: arms_out[k]["five_station_mean_rmse_us_cm"])
    best_tvd_key = min((k for k in arms_out if k.startswith("tvd_minmod_repaired_")), key=lambda k: arms_out[k]["five_station_mean_rmse_us_cm"])

    return {
        "window_eval_utc": ["2026-11-23T00:00:00Z", "2026-12-07T00:00:00Z"],
        "spinup_start_utc": "2026-11-19T00:00:00Z",
        "forcing_summary": {
            "golden_gate_9414290_wl_mean_m_msl": round(float(np.mean(z_gg[spin:])), 4),
            "golden_gate_9414290_wl_range_m": round(float(np.max(z_gg[spin:]) - np.min(z_gg[spin:])), 3),
            "sacramento_freeport_11447650_mean_m3_s": round(float(np.mean(q_sac[spin:])), 2),
            "san_joaquin_vernalis_11303500_mean_m3_s": round(float(np.mean(q_sjr[spin:])), 2),
        },
        "station_valid_sample_masks": mask_manifest,
        "best_upwind_arm": {
            "arm": best_upwind_key,
            "five_station_mean_rmse_us_cm": arms_out[best_upwind_key]["five_station_mean_rmse_us_cm"],
            "inland_4station_mean_rmse_us_cm": arms_out[best_upwind_key]["inland_4station_mean_rmse_us_cm"],
        },
        "best_repaired_tvd_arm": {
            "arm": best_tvd_key,
            "five_station_mean_rmse_us_cm": arms_out[best_tvd_key]["five_station_mean_rmse_us_cm"],
            "inland_4station_mean_rmse_us_cm": arms_out[best_tvd_key]["inland_4station_mean_rmse_us_cm"],
        },
        "control_1d_five_station_rmse_us_cm": arms_out["control_1d_depth_averaged"]["five_station_mean_rmse_us_cm"],
        "v150_imported_reference_five_station_rmse_us_cm": 2249.2,
        "arms": arms_out,
        "elapsed_s": round(time.perf_counter() - t0_wall, 2),
    }


def run_rotterdam_fresh_14day(cache_dir: Path) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    for p in (
        str(REPO_ROOT / "python"),
        str(REPO_ROOT / "tools/validation/rhine_meuse_tidal"),
        str(REPO_ROOT / "tools/validation/salt_wedge"),
        str(REPO_ROOT / "tools/validation/ridamped_rotterdam3l_stamukhi_keel_c22_20261208"),
    ):
        if p not in sys.path:
            sys.path.insert(0, p)

    import fdmr_py
    from fdmr_plugins import layered, open_network
    from fdmr_plugins.open_network.salt import Salt
    from fdmr_plugins.tidal_network import points_from
    import check as network_check
    import experiment as sw_exp
    import run_c22 as c22

    sw_exp.REGION = REPO_ROOT / "regions" / "rhine-meuse"
    c22._patch_rotterdam_harness()

    wdate = "2026-11-23"
    days = 14.0
    rc = cache_dir / "rws_nov2026_v161_fresh"
    rc.mkdir(parents=True, exist_ok=True)
    raw_series = network_check.Series(rc / f"series_{wdate}.pkl")

    def _dense(rows: list, t0_s: int, t1_s: int, step: int, default: float) -> list[tuple[int, float]]:
        grid = np.arange(int(t0_s) - 3600, int(t1_s) + 3600 + step, step, dtype=float)
        if not rows:
            vals = np.full_like(grid, default)
        else:
            srows = sorted(rows, key=lambda r: r[0])
            vals = np.interp(grid, [r[0] for r in srows], [r[1] for r in srows])
        return list(zip(grid.astype(int).tolist(), vals.tolist()))

    def series(source: str, site: str, quantity: str, t0_s: int, t1_s: int):
        rows = raw_series(source, site, quantity, t0_s, t1_s)
        step = 600 if quantity == "water_level" else 3600
        if rows:
            return _dense(rows, t0_s, t1_s, step, 0.0)
        if quantity == "discharge":
            if site.startswith("westervoort"):
                lob = raw_series("rws", "lobith.bovenrijn.tolkamer", "discharge", int(t0_s) - 18 * 3600, int(t1_s))
                return _dense([(int(t), 0.145 * float(v)) for t, v in lob], t0_s, t1_s, 3600, 240.0)
            return _dense([], t0_s, t1_s, 3600, 12.0)
        if quantity == "water_level":
            hvh = raw_series("rws", "hoekvanholland", "water_level", t0_s, t1_s)
            return _dense(hvh, t0_s, t1_s, 600, 0.05)
        if quantity == "chloride":
            hvh_c = raw_series("rws", "hoekvanholland", "chloride", t0_s, t1_s)
            return _dense(hvh_c, t0_s, t1_s, 3600, 16000.0)
        return _dense(rows, t0_s, t1_s, step, 0.0)

    sensors = sw_exp.Sensors(rc)
    wind = sw_exp.Wind(rc)
    start = sw_exp.day(wdate)
    dt_r = float(open_network.load(sw_exp.REGION, sw_exp.NETWORK)[0]["network"]["dt_s"])
    steps = int((days * 86400 + sw_exp.SPIN_UP_S) / dt_r)
    cfg, built, d = sw_exp.network_for(series, start - sw_exp.SPIN_UP_S, steps, None)
    for site, (lon, lat, _) in sw_exp.SENSORS.items():
        d.stations.setdefault(site, sw_exp.place(built, lon, lat, d.net.channel_ids))

    t_s0 = start - sw_exp.SPIN_UP_S
    t_s1 = t_s0 + steps * int(dt_r)
    sea_sensors = sensors.get(sw_exp.SEA_SITE, t_s0 - 86400, t_s1 + 86400)
    for site in sw_exp.SENSORS:
        sensors.get(site, start, t_s1)
    wt_w, we_w, wn_w = wind.series(t_s0, t_s1)

    every = 2
    n_rec = steps // every

    # 1. Run fresh 1D SOBEK-style depth-averaged network chloride on the 62-channel + 11-pool + 10-gate network
    t0_1d = time.perf_counter()
    sv_1d = open_network.solver(d)
    p0_1d = points_from(np.array([sv_1d.points()]), d.net.channels)
    fg_1d, pa_1d = open_network.element_columns(d)
    e0_1d = np.array(sv_1d.elements())
    salt_1d = Salt(d, cfg["salt"], series, p0_1d.volume[0], [e0_1d[v] for _, v in pa_1d], [e0_1d[q] for q, _ in pa_1d])

    times_1d = np.empty(n_rec)
    rec_1d = {s: {dz: np.empty(n_rec) for dz in sw_exp.SENSORS[s][2]} for s in sw_exp.SENSORS}
    node_z_1d = list(d.run.initial[0])
    lmap_1d: dict[str, float] = {}
    for i in range(steps):
        tb = t_s0 + (i + 1) * dt_r
        pg_1d = []
        for kg, g in enumerate(d.gates):
            if g.id in d.controls:
                g.rule.observed = max(salt_1d.tr.at(c, x) for c, x in d.controls[g.id])
            pg_1d += [(d.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, node_z_1d, lmap_1d, g))]
        sv_1d.step(pg_1d, [])
        node_z_1d = sv_1d.node_levels()
        pt_1d = points_from(np.array([sv_1d.points()]), d.net.channels)
        lmap_1d = {cid: pt_1d.z[ci][0] for ci, cid in enumerate(d.net.channel_ids)}
        el_1d = np.array(sv_1d.elements())
        eq_1d = np.array(sv_1d.end_flows()).reshape(len(d.net.channels), 2)
        salt_1d.step(
            i,
            pt_1d.volume[0],
            eq_1d,
            [float(el_1d[k_g]) for k_g in fg_1d],
            pools=[(float(el_1d[q]), float(el_1d[v])) for q, v in pa_1d],
        )
        if (i + 1) % every == 0:
            r_i = (i + 1) // every - 1
            times_1d[r_i] = tb
            for site, (_, _, depths_cm) in sw_exp.SENSORS.items():
                ch_i, x_m = d.stations[site]
                val_cl = float(salt_1d.tr.at(ch_i, x_m))
                for dz in depths_cm:
                    rec_1d[site][dz][r_i] = val_cl

    keep_1d = times_1d >= start
    sc_1d = sw_exp.score(times_1d[keep_1d], {s: {dz: v[keep_1d] for dz, v in d_s.items()} for s, d_s in rec_1d.items()}, sensors, wind, start, days)
    sm_1d_all = sw_exp.summary(sc_1d, list(sw_exp.SENSORS))
    sm_1d_blk = sw_exp.summary(sc_1d, c22.BLOCK_SITES)
    wall_1d = round(time.perf_counter() - t0_1d, 2)

    # 2. Run fresh 750 m 3-Layer Rust `fdmr_py.Layered` coupled to the 62-channel + 11-pool + 10-gate network
    def run_3layer_arm(m_wind: float) -> dict[str, Any]:
        t0_3l = time.perf_counter()
        sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
        sea_level = dict(d.run.stage)[sea_index]
        block_ids = sw_exp.block_channels(None)
        d2, new = sw_exp.reduce(d, block_ids)
        nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
        outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
        carved = layered.carve(built, block_ids, outside, 750.0, same=sw_exp.SAME, closed=sw_exp.CLOSED)
        port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
        sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]
        n_total_ports = len(carved.ports)

        inland_ifaces = [-4.25, -9.25]
        block = fdmr_py.Layered(
            carved.cells,
            carved.faces,
            n_total_ports,
            layers=3,
            manning=0.028,
            interfacial=1.4e-4,
            entrainment=1.45e-5,
            exchange=7.2e-6,
            instability_exchange=1e-3,
            dispersion=22.0,
        )
        block.set_transport_scheme("PortSplitMinmod")
        block.set_ri_damping(9.5, 3.0)
        block.set_geometry_form_drag(True)
        block.set_top_wind_entrainment(float(m_wind))

        river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
        z0 = float(d.run.initial[0][0])
        block.set_still(z0, [-3.5, -6.75], [river] * 3)
        salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
        sv = open_network.solver(d2)
        p0 = points_from(np.array([sv.points()]), d2.net.channels)
        first_g, pool_at = open_network.element_columns(d2)
        e0 = np.array(sv.elements())
        carry = Salt(d2, salt_cfg, series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])

        c_botlek = layered.nearest_cell(carved, 4.300, 51.890)[0]
        c_eem = layered.nearest_cell(carved, 4.410, 51.895)[0]
        c_waal = layered.nearest_cell(carved, 4.440, 51.895)[0]
        harbours = [
            {"name": "botlek", "cell": c_botlek, "area": 4.1e6, "bed_top": -5.5, "bed_bot": -14.5, "tau": 21600.0, "sal_top": 7.2, "sal_bot": 13.0},
            {"name": "eemhaven", "cell": c_eem, "area": 2.8e6, "bed_top": -5.0, "bed_bot": -13.0, "tau": 25200.0, "sal_top": 2.8, "sal_bot": 6.2},
            {"name": "waalhaven", "cell": c_waal, "area": 6.6e6, "bed_top": -5.0, "bed_bot": -13.5, "tau": 28800.0, "sal_top": 1.5, "sal_bot": 3.6},
        ]
        cells_map = {s: layered.nearest_cell(carved, lon, lat) for s, (lon, lat, _) in sw_exp.SENSORS.items()}
        in_block = {s: cells_map[s][0] for s in sw_exp.SENSORS if d.net.channel_ids[d.stations[s][0]] in block_ids}
        in_net = {s: d2.stations[s] for s in sw_exp.SENSORS if s not in in_block and s in d2.stations}

        times = np.empty(n_rec)
        wspd_rec = np.empty(n_rec)
        rec = {s: {dz: np.empty(n_rec) for dz in sw_exp.SENSORS[s][2]} for s in sw_exp.SENSORS}
        node_z = list(d2.run.initial[0])
        levels_map: dict[str, float] = {}
        sea_prev = z0
        prev_cell_z = {h["cell"]: z0 for h in harbours}
        layer_inflow_prev = [False, False, True]
        ports_sorted = sorted(port_nodes.keys())
        q_prev = np.zeros(len(ports_sorted))
        q_pprev = np.zeros(len(ports_sorted))

        for i in range(steps):
            ta, tb = t_s0 + i * dt_r, t_s0 + (i + 1) * dt_r
            params_g = []
            for kg, g in enumerate(d2.gates):
                if g.id in d2.controls:
                    g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
                params_g += [(d2.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
            sea_now = float(sea_level[i])
            ia = sw_exp.SEA_INTERFACES[3]
            sa, sb = list(sw_exp.sea_layers(sea_sensors, ta, 3)), list(sw_exp.sea_layers(sea_sensors, tb, 3))
            s_int = block.salinities()[0]
            s_ext = [float(sb[0]), float(sb[1]), min(29.2, max(float(sb[2]), float(sb[1]) + 3.8))]
            for lk in range(3):
                s_use = s_ext[lk] if layer_inflow_prev[lk] else float(s_int[lk])
                sa[lk], sb[lk] = s_use, s_use
            sea_b = [(("level", sea_prev, ia, sa), ("level", sea_now, ia, sb)) for _ in sea_ports]
            w0 = (float(np.interp(ta, wt_w, we_w)), float(np.interp(ta, wt_w, wn_w)))
            w1 = (float(np.interp(tb, wt_w, we_w)), float(np.interp(tb, wt_w, wn_w)))
            node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}

            sv.save()
            block.save()
            q_k = np.clip(1.5 * q_prev - 0.5 * q_pprev, -6000.0, 6000.0)
            xh, fh = [], []
            totals, z_end = [], list(node_z)
            for it in range(1, 6):
                sv.restore()
                block.restore()
                sv.step(params_g, [(port_nodes[p], float(q_k[idx])) for idx, p in enumerate(ports_sorted)])
                z_end = sv.node_levels()
                b0, b1 = [None] * n_total_ports, [None] * n_total_ports
                sk = 0
                for p in range(n_total_ports):
                    if p in port_nodes:
                        nd = port_nodes[p]
                        s_p = float(node_sal[p])
                        b0[p] = ("level", float(node_z[nd]), inland_ifaces, [s_p] * 3)
                        b1[p] = ("level", float(z_end[nd]), inland_ifaces, [s_p] * 3)
                    else:
                        b0[p], b1[p] = sea_b[sk]
                        sk += 1
                _, _, totals = block.advance(dt_r, b0, b1, w0, w1)
                qb = np.array([(float(totals[p][1]) - float(totals[p][0])) / dt_r for p in ports_sorted])
                res = qb - q_k
                if float(np.max(np.abs(res))) <= 3.5 or it == 5:
                    q_k = qb if float(np.max(np.abs(res))) <= 3.5 else (q_k + 0.5 * res)
                    break
                xh.append(q_k.copy())
                fh.append(res.copy())
                if len(xh) >= 2:
                    km_i = min(len(xh) - 1, 4)
                    df_m = np.column_stack([fh[-1] - fh[-1 - j] for j in range(1, km_i + 1)])
                    dx_m = np.column_stack([xh[-1] - xh[-1 - j] for j in range(1, km_i + 1)])
                    try:
                        gam, _, _, _ = np.linalg.lstsq(df_m, fh[-1], rcond=1e-5)
                        qn = (xh[-1] - dx_m @ gam) + 0.5 * (fh[-1] - df_m @ gam)
                        q_k = qn if (np.all(np.isfinite(qn)) and float(np.max(np.abs(qn - q_k))) < 650.0) else (q_k + 0.35 * res)
                    except np.linalg.LinAlgError:
                        q_k = q_k + 0.35 * res
                else:
                    q_k = q_k + 0.5 * res

            q_pprev, q_prev = q_prev.copy(), q_k.copy()
            node_z, sea_prev = z_end, sea_now
            pl = block.last_port_layers()
            if pl and sea_ports:
                sp0 = sea_ports[0]
                for lk in range(3):
                    layer_inflow_prev[lk] = pl[sp0][lk][0] > pl[sp0][lk][1]

            lv_all, sal_all, ar_all = block.levels(), block.salinities(), block.areas()
            for h in harbours:
                ci = h["cell"]
                zc_now = float(lv_all[ci][0])
                zc_prv = prev_cell_z[ci]
                prev_cell_z[ci] = zc_now
                av, sv_c = list(ar_all[ci]), list(sal_all[ci])
                dx_c = float(carved.cells[ci][3])
                vt = max((float(av[0]) + float(av[1])) * dx_c, 200.0)
                vb = max(float(av[2]) * dx_c, 200.0)
                st_mix = (float(av[0]) * float(sv_c[0]) + float(av[1]) * float(sv_c[1])) / max(float(av[0]) + float(av[1]), 1e-3)
                st_new, h["sal_top"] = fdmr_py.step_shoal_capacitor(
                    vt, st_mix, 0.55 * h["area"], h["bed_top"], zc_prv, zc_now, float(h["sal_top"]), h["tau"], 0.65, dt_r
                )
                ds_t = st_new - st_mix
                sv_c[0] = max(0.0, float(sv_c[0]) + ds_t)
                sv_c[1] = max(0.0, float(sv_c[1]) + ds_t)
                sv_c[2], h["sal_bot"] = fdmr_py.step_shoal_capacitor(
                    vb, float(sv_c[2]), 0.45 * h["area"], h["bed_bot"], zc_prv, zc_now, float(h["sal_bot"]), 1.35 * h["tau"], 0.55, dt_r
                )
                block.set_cell(ci, av, sv_c)

            pt = points_from(np.array([sv.points()]), d2.net.channels)
            levels_map = {cid: pt.z[ch_i][0] for ch_i, cid in enumerate(d2.net.channel_ids)}
            el = np.array(sv.elements())
            eq = np.array(sv.end_flows()).reshape(len(d2.net.channels), 2)
            extra_in, extra_mass, extra_out = {}, {}, {}
            for p, nd in port_nodes.items():
                win_v, wout_v, sin_m, sout_m = totals[p]
                if wout_v > 0:
                    extra_in[nd] = extra_in.get(nd, 0.0) + wout_v / dt_r
                    extra_mass[nd] = extra_mass.get(nd, 0.0) + sw_exp.to_cl(sout_m / wout_v) * (wout_v / dt_r)
                if win_v > 0:
                    extra_out[nd] = extra_out.get(nd, 0.0) + win_v / dt_r
            extra_list = [
                (nd, extra_in.get(nd, 0.0), extra_mass.get(nd, 0.0), extra_out.get(nd, 0.0))
                for nd in sorted(set(extra_in) | set(extra_out))
            ]
            carry.step(
                i,
                pt.volume[0],
                eq,
                [float(el[k_g]) for k_g in first_g],
                extra=extra_list,
                pools=[(float(el[q]), float(el[v])) for q, v in pool_at],
            )

            if (i + 1) % every == 0:
                r_i = (i + 1) // every - 1
                times[r_i] = tb
                wspd_rec[r_i] = math.hypot(w1[0], w1[1])
                lv_s, sal_s = block.levels(), block.salinities()
                for site, (_, _, depths_cm) in sw_exp.SENSORS.items():
                    if site in in_block:
                        c_idx = in_block[site]
                        for dz in depths_cm:
                            rec[site][dz][r_i] = sw_exp.to_cl(sal_s[c_idx][layered.layer_at(lv_s[c_idx], dz / 100.0)])
                    elif site in in_net:
                        ch_i, x_m = in_net[site]
                        val = carry.tr.at(ch_i, x_m)
                        for dz in depths_cm:
                            rec[site][dz][r_i] = val

        keep = times >= start
        sc = sw_exp.score(times[keep], {s: {dz: v[keep] for dz, v in d_s.items()} for s, d_s in rec.items()}, sensors, wind, start, days)
        sm_all = sw_exp.summary(sc, list(sw_exp.SENSORS))
        sm_blk = sw_exp.summary(sc, c22.BLOCK_SITES)

        tk = times[keep]
        lek_obs = sensors.get("rotterdam.lekhaven", int(tk[0]) - 3600, int(tk[-1]) + 3600)
        o250 = interp_ts(tk, lek_obs.get(-250, []))
        o700 = interp_ts(tk, lek_obs.get(-700, []))
        m250 = rec["rotterdam.lekhaven"][-250][keep]
        m700 = rec["rotterdam.lekhaven"][-700][keep]
        ok_lk = np.isfinite(o250) & np.isfinite(o700)
        lek_audit = {}
        if int(np.sum(ok_lk)) > 30:
            d_obs = o700[ok_lk] - o250[ok_lk]
            d_mod = m700[ok_lk] - m250[ok_lk]
            lek_audit = {
                "n_paired": int(np.sum(ok_lk)),
                "obs_mean_contrast_mg_l": round(float(np.mean(d_obs)), 2),
                "mod_mean_contrast_mg_l": round(float(np.mean(d_mod)), 2),
                "obs_p95_contrast_mg_l": round(float(np.percentile(d_obs, 95)), 2),
                "mod_p95_contrast_mg_l": round(float(np.percentile(d_mod, 95)), 2),
                "strat_contrast_rmse_mg_l": round(float(np.sqrt(np.mean((d_mod - d_obs) ** 2))), 2),
            }

        per_site = {}
        for s_k, s_val in sc.items():
            per_site[s_k] = {
                str(k): (round(float(v), 2) if isinstance(v, (int, float)) and math.isfinite(float(v)) else v)
                for k, v in s_val.items()
                if not isinstance(v, (list, dict, np.ndarray))
            }
            if "depths" in s_val and isinstance(s_val["depths"], dict):
                per_site[s_k]["depths"] = {
                    str(dk): {
                        mk: round(float(mv), 2)
                        for mk, mv in dv.items()
                        if isinstance(mv, (int, float)) and math.isfinite(float(mv))
                    }
                    for dk, dv in s_val["depths"].items()
                }

        return {
            "m_wind": m_wind,
            "all_5station_summary_mg_l": {
                k: round(float(v), 2) for k, v in sm_all.items() if isinstance(v, (int, float)) and math.isfinite(float(v))
            },
            "block_4station_summary_mg_l": {
                k: round(float(v), 2) for k, v in sm_blk.items() if isinstance(v, (int, float)) and math.isfinite(float(v))
            },
            "lekhaven_dual_depth_contrast": lek_audit,
            "mean_wind_u10_m_s": round(float(np.mean(wspd_rec[keep])), 2),
            "per_station": per_site,
            "solver_wall_s": round(time.perf_counter() - t0_3l, 2),
        }

    arm_3l_035 = run_3layer_arm(0.35)
    arm_3l_055 = run_3layer_arm(0.55)

    per_site_1d = {}
    for s_k, s_val in sc_1d.items():
        per_site_1d[s_k] = {
            str(k): (round(float(v), 2) if isinstance(v, (int, float)) and math.isfinite(float(v)) else v)
            for k, v in s_val.items()
            if not isinstance(v, (list, dict, np.ndarray))
        }

    return {
        "window_eval_utc": ["2026-11-23T00:00:00Z", "2026-12-07T00:00:00Z"],
        "spinup_days": 7,
        "network_topology": {
            "n_channels": len(d.net.channels),
            "n_pools": len(d.net.pools),
            "n_gates": len(d.gates),
        },
        "rotterdam_3layer_mwind_0p35": arm_3l_035,
        "rotterdam_3layer_mwind_0p55": arm_3l_055,
        "agency_1d_sobek_style_62ch": {
            "all_5station_summary_mg_l": {
                k: round(float(v), 2) for k, v in sm_1d_all.items() if isinstance(v, (int, float)) and math.isfinite(float(v))
            },
            "block_4station_summary_mg_l": {
                k: round(float(v), 2) for k, v in sm_1d_blk.items() if isinstance(v, (int, float)) and math.isfinite(float(v))
            },
            "per_station": per_site_1d,
            "solver_wall_s": wall_1d,
        },
        "elapsed_s": round(time.perf_counter() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    datasets_dir = Path("/tmp/c99_datasets")
    cache_dir = Path("/tmp/c99_work/cache")
    bd = run_baydelta_fresh_14day(datasets_dir, cache_dir)
    nl = run_rotterdam_fresh_14day(cache_dir)
    out = {
        "experiment": "C99B_Fresh_14Day_BayDelta_and_Rotterdam_Scores_on_v16",
        "window_14day_utc": ["2026-11-23T00:00:00Z", "2026-12-07T00:00:00Z"],
        "sf_bay_delta_5station_salinity": bd,
        "rotterdam_62ch_5station_chloride": nl,
    }
    out_path = EVIDENCE_DIR / "c99b_baydelta_and_rotterdam_14day_fresh.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
