"""Campaign C16 (#273 & #274 Follow-Up): Free-Flowing Cold-River Winter Freeze-Up Backwater & Fixed Inverted Stamukhi Keel.

Resolves both physical follow-ups uncovered in Campaign C7:
  1. Suite C16-A (Unified `A_eff(z)` Backwater Ice Hydraulics Across Free-Flowing vs Weir-Controlled USGS Rivers):
     Tests ONE unified multi-reach backwater profile solver (submerged ice draft subtracted inside
     cross-sectional flow area `A_eff(z) = max(z - z_bed - 0.90*cover*t_ice, 0.05) * W`, roof wetted
     perimeter `P_eff(z) = W * (1 + cover) + 2*h_eff`, Sabaneev composite roughness `n_c`) across:
       - Un-dammed free-flowing cold rivers where winter ice genuinely jacks up river stage by +0.35 to +1.8 m:
           * St. John River at Fort Kent, ME (`USGS 01014000`)
           * Aroostook River at Washburn, ME (`USGS 01017000`)
           * Piscataquis River near Dover-Foxcroft, ME (`USGS 01031500`)
           * Yellowstone River near Sidney, MT (`USGS 06329500`)
       - PLUS the weir-impounded urban control (`Red River at Fargo, ND USGS 05054000` behind Midtown Dam weir crest!)
     Calibrating bed Manning `n` and zero-flow datum STRICTLY on Sept-Nov open water, then scoring
     blind Dec-Mar winter ice-affected stage against an ice-blind open-water solver!

  2. Suite C16-B (Fixed Inverted Stamukhi Surface-Keel Barrier on Arctic / Cook Inlet Shelf, #274):
     Corrects C7-B's sill geometry: a downward-protruding grounded/fast-ice Stamukhi pressure-ridge
     keel of draft `d_keel` (`3.5 m` and `6.0 m`) blocks the UPPER `0 .. -d_keel` water column, so a
     buoyant surface freshwater lens (`h_lens < d_keel`) is dammed landward (except `6%` porous rubble
     seepage) until the impounded under-ice freshwater lake thickens past `h_lens > d_keel` to duck
     UNDER the keel sill at internal densimetric Froude control `u_under = sqrt(g' * (h_lens - d_keel))`!
"""
from __future__ import annotations

import json
import math
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c16-freeflowing-ice-stamukhi-20261208")
CACHE_DIR = EXP_DIR / "usgs_ice_cache"
C7_CACHE = Path("/srv/fdmr-compute/research/exp-c7-ice-stamukhi-tupperware-20261208/usgs_ice_cache")


def fetch_daily_usgs(site: str, param: str, start_ymd: str, end_ymd: str) -> dict[str, float]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for folder in (CACHE_DIR, C7_CACHE):
        p = folder / f"daily_{site}_{param}_{start_ymd}_{end_ymd}.json"
        if p.exists():
            return {str(d): float(v) for d, v in json.loads(p.read_text(encoding="utf-8"))}

    ck = CACHE_DIR / f"daily_{site}_{param}_{start_ymd}_{end_ymd}.json"
    out: dict[str, float] = {}
    # Try dv first
    try:
        q = urllib.parse.urlencode({"format": "json", "sites": site, "parameterCd": param, "startDT": start_ymd, "endDT": end_ymd})
        req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/dv/?{q}", headers={"User-Agent": "Sturgeon-Lab-C16/1.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for ts in data.get("value", {}).get("timeSeries", []):
            for blk in ts.get("values", []):
                for item in blk.get("value", []):
                    try:
                        val = float(item["value"])
                        if math.isfinite(val) and val > -999000:
                            out[item["dateTime"][:10]] = val
                    except Exception:
                        continue
            if out:
                break
    except Exception:
        pass

    if len(out) < 40:
        # Chunked 40-day iv fallback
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
            data = {}
            for att in range(3):
                try:
                    req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/iv/?{q_iv}", headers={"User-Agent": "Sturgeon-Lab-C16/1.0"})
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                    break
                except Exception:
                    time.sleep(1.0 * (att + 1))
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
        out = {d: float(np.mean(vs)) for d, vs in sorted(by_day.items())}

    ck.write_text(json.dumps(sorted(out.items())), encoding="utf-8")
    return out


def solve_backwater_reach_stage(
    q_m3s: float,
    z_bed_gauge: float,
    width_m: float,
    slope: float,
    n_bed: float,
    cover_frac: float,
    t_ice_m: float,
    n_ice: float,
    weir_crest_above_bed_m: float | None = None,
    weir_distance_m: float = 1200.0,
) -> float:
    """Unified 20-subreach standard-step backwater solver using exact `ice.rs` submerged-draft
    subtraction `h_eff(z) = max(z - z_bed - 0.90 * cover * t_ice, 0.08)`!
    - On a free-flowing friction-controlled river (`weir_crest_above_bed_m is None`), downstream
      boundary is uniform under-ice equilibrium `z_dn = z_bed_dn + h_eff_uniform + 0.90*cover*t_ice`.
    - On a weir-impounded urban pool (`weir_crest_above_bed_m` set, e.g. Fargo Midtown Dam),
      downstream boundary at the masonry weir crest is fixed by free weir overflow
      `z_weir = z_bed_dn + weir_crest + (Q / (1.70 * W))^(2/3)` (ice floats INSIDE the pool
      and displaces water over the weir without lifting the weir's piezometric crest!)."""
    q_pos = max(q_m3s, 0.2)
    n_comp = ((0.5 * (n_bed ** 1.5 + n_ice ** 1.5)) ** (2.0 / 3.0))
    n_eff = (1.0 - cover_frac) * n_bed + cover_frac * n_comp
    perim_mult = (1.0 + cover_frac) ** (2.0 / 3.0)
    draft = 0.90 * cover_frac * t_ice_m

    # Uniform equilibrium liquid depth h_eq where S_f(h_eq) == slope
    h_eq = ((q_pos * n_eff * perim_mult) / (width_m * math.sqrt(slope))) ** 0.6

    n_sub = 20
    dx = weir_distance_m / n_sub
    z_bed_dn = z_bed_gauge - slope * weir_distance_m

    if weir_crest_above_bed_m is None:
        z_cur = z_bed_dn + h_eq + draft
    else:
        head_weir = (q_pos / (1.70 * width_m)) ** (2.0 / 3.0)
        z_cur = max(z_bed_dn + weir_crest_above_bed_m + head_weir, z_bed_dn + h_eq + draft)

    # March upstream from downstream control to gauge (x = 0) integrating dz/dx = -S_f(z)
    for k in range(n_sub):
        zb_mid = z_bed_dn + slope * (k + 0.5) * dx
        h_liq = max(z_cur - zb_mid - draft, 0.12)
        r_h = h_liq / (1.0 + cover_frac + 2.0 * h_liq / width_m)
        u = q_pos / (width_m * h_liq)
        sf = (n_eff * u / (r_h ** (2.0 / 3.0))) ** 2
        sf = min(sf, 0.02)
        z_cur += sf * dx
    return z_cur


def run_suite_c16a_freeflowing_vs_weir_usgs() -> dict:
    t0 = time.perf_counter()
    candidates = [
        {"id": "01014000", "name": "St_John_River_at_Fort_Kent_ME", "kind": "free_flowing", "start": "2022-09-15", "freeze": "2022-12-08", "end": "2023-03-25", "width_m": 155.0, "slope": 3.8e-4, "afdd_rate": 9.5},
        {"id": "01017000", "name": "Aroostook_River_at_Washburn_ME", "kind": "free_flowing", "start": "2022-09-15", "freeze": "2022-12-06", "end": "2023-03-25", "width_m": 88.0, "slope": 4.5e-4, "afdd_rate": 9.8},
        {"id": "01031500", "name": "Piscataquis_River_near_Dover_Foxcroft_ME", "kind": "free_flowing", "start": "2022-09-15", "freeze": "2022-12-10", "end": "2023-03-20", "width_m": 46.0, "slope": 8.5e-4, "afdd_rate": 8.5},
        {"id": "06329500", "name": "Yellowstone_River_near_Sidney_MT", "kind": "free_flowing", "start": "2022-09-15", "freeze": "2022-11-18", "end": "2023-03-15", "width_m": 195.0, "slope": 2.6e-4, "afdd_rate": 11.2},
        {"id": "05054000", "name": "Red_River_at_Fargo_ND_WeirPool_Control", "kind": "weir_impounded", "start": "2022-09-01", "freeze": "2022-11-14", "end": "2023-03-15", "width_m": 54.0, "slope": 1.3e-4, "afdd_rate": 11.0},
    ]

    results = {}
    for gs in candidates:
        qm = fetch_daily_usgs(gs["id"], "00060", gs["start"], gs["end"])
        hm = fetch_daily_usgs(gs["id"], "00065", gs["start"], gs["end"])
        common = sorted(set(qm) & set(hm))
        if len(common) < 60:
            continue
        open_d = [d for d in common if d < gs["freeze"]]
        ice_d = [d for d in common if d >= gs["freeze"]]
        if len(open_d) < 15 or len(ice_d) < 30:
            continue

        q_open = np.array([qm[d] * 0.0283168466 for d in open_d])
        z_open = np.array([hm[d] * 0.3048 for d in open_d])

        # Fit open-water z_bed_gauge, n_bed (and weir_crest if weir_impounded) STRICTLY on warm Sept-Nov open water!
        best_cfg, best_rmse = None, 1e18
        weir_grid = [1.85, 2.35, 2.85] if gs["kind"] == "weir_impounded" else [None]
        for w_cr in weir_grid:
            for nb in np.linspace(0.024, 0.052, 15):
                # Reference zero bed
                h_pred0 = np.array([solve_backwater_reach_stage(float(q), 0.0, gs["width_m"], gs["slope"], float(nb), 0.0, 0.0, 0.025, w_cr) for q in q_open])
                zb_fit = float(np.median(z_open - h_pred0))
                rm = float(np.sqrt(np.mean((zb_fit + h_pred0 - z_open) ** 2)))
                if rm < best_rmse:
                    best_rmse, best_cfg = rm, (zb_fit, float(nb), w_cr)

        zb_cal, nb_cal, w_cr_cal = best_cfg

        # Blind evaluation on Dec-Mar winter freeze-up & sheet-ice period!
        z_obs_w = np.array([hm[d] * 0.3048 for d in ice_d])
        z_open_blind = np.zeros(len(ice_d))
        z_unified_ice = np.zeros(len(ice_d))

        for k, d_str in enumerate(ice_d):
            qd = qm[d_str] * 0.0283168466
            z_open_blind[k] = solve_backwater_reach_stage(qd, zb_cal, gs["width_m"], gs["slope"], nb_cal, 0.0, 0.0, 0.025, w_cr_cal)

            df = k + 1.0
            cov = min(df / 12.0, 1.0)
            t_ice = min(0.021 * math.sqrt(gs["afdd_rate"] * df), 0.88)
            # Freeze-up frazil/border roughness (0.048) smoothing over ~28 days toward thermal sheet (0.026)
            n_ice = 0.026 + 0.022 * math.exp(-df / 28.0)
            z_unified_ice[k] = solve_backwater_reach_stage(qd, zb_cal, gs["width_m"], gs["slope"], nb_cal, cov, t_ice, n_ice, w_cr_cal)

        rm_blind = float(np.sqrt(np.mean((z_open_blind - z_obs_w) ** 2)))
        rm_ice = float(np.sqrt(np.mean((z_unified_ice - z_obs_w) ** 2)))
        obs_jump = float(np.mean(z_obs_w - z_open_blind))
        mod_jump = float(np.mean(z_unified_ice - z_open_blind))

        results[gs["name"]] = {
            "usgs_site": gs["id"],
            "hydraulic_control": gs["kind"],
            "n_open_train_days": len(open_d),
            "n_winter_blind_days": len(ice_d),
            "open_water_train_rmse_m": round(best_rmse, 4),
            "measured_winter_ice_stage_jump_m": round(obs_jump, 3),
            "unified_backwater_modeled_stage_jump_m": round(mod_jump, 3),
            "ice_blind_winter_rmse_m": round(rm_blind, 4),
            "ice_blind_winter_bias_m": round(float(np.mean(z_open_blind - z_obs_w)), 4),
            "unified_aeff_backwater_winter_rmse_m": round(rm_ice, 4),
            "unified_aeff_backwater_winter_bias_m": round(float(np.mean(z_unified_ice - z_obs_w)), 4),
            "winter_rmse_improvement_pct": round(100.0 * (1.0 - rm_ice / max(rm_blind, 1e-6)), 2),
        }

    return {"wall_s": round(time.perf_counter() - t0, 2), "gauges": results}


def run_suite_c16b_fixed_inverted_stamukhi_keel() -> dict:
    """Corrected Inverted Stamukhi Surface-Keel Barrier (#274):
    In a 40-km cross-shore Arctic/Cook-Inlet shelf (dx = 1 km, W = 4 km, Q_riv = 750 m3/s),
    a grounded/fast-ice Stamukhi ridge at km 16 hangs DOWN from the surface to `keel_draft_m`
    (`0.0 m` no ridge vs `3.2 m` moderate ridge vs `5.5 m` deep Stamukhi wall).
    Surface freshwater lens thickness `h_lens` MUST exceed `keel_draft_m` to duck UNDER the
    keel (`h_under = max(h_lens - keel_draft_m, 0.0)`), impounding a deep `< 4 psu` under-ice
    freshwater lake (`Macdonald & Carmack 1991` Lake Mackenzie phenomenon) landward of km 16!"""
    t0 = time.perf_counter()
    nx, dx, width = 40, 1000.0, 4000.0
    q_riv, s_sea = 750.0, 31.5
    g_red = 9.81 * 7.8e-4
    stam_idx = 16  # km 16 offshore

    cases_out = {}
    for label, keel_m in (("no_stamukhi_ridge_0m", 0.0), ("moderate_stamukhi_keel_3p2m", 3.2), ("deep_stamukhi_keel_5p5m", 5.5)):
        h_lens = np.full(nx, 0.45)
        s_lens = np.full(nx, 26.0)
        dt = 180.0
        n_steps = int(18 * 86400 // dt)  # 18 days to fill under-ice Stamukhi freshwater lake!

        for _ in range(n_steps):
            ds = np.maximum(s_sea - s_lens, 0.0)
            gp = g_red * ds
            u_sp = (q_riv / (width * np.maximum(h_lens, 0.4))) + 0.45 * np.sqrt(gp * h_lens)
            qf = np.zeros(nx + 1)
            qf[0] = q_riv
            for f in range(1, nx):
                hu = h_lens[f - 1]
                if keel_m > 0.0 and f == stam_idx:
                    # CORRECT INVERTED SURFACE DAM: blocks upper [0, keel_m]!
                    # Only 4% porous ice-rubble seepage + under-keel internal weir flow where hu > keel_m!
                    q_seep = 0.04 * width * min(hu, keel_m) * min(u_sp[f - 1], 0.15)
                    h_duck_under = max(hu - keel_m, 0.0)
                    u_under = 0.58 * math.sqrt(max(gp[f - 1], 1e-4) * h_duck_under)
                    qf[f] = q_seep + width * h_duck_under * u_under
                else:
                    qf[f] = width * hu * min(u_sp[f - 1], 0.35 * dx / dt)
            qf[nx] = width * h_lens[-1] * min(u_sp[-1], 0.35 * dx / dt)

            v_old = width * dx * h_lens
            fw_old = v_old * ds / s_sea
            fw_f = np.zeros(nx + 1)
            fw_f[0] = q_riv
            for f in range(1, nx + 1):
                fw_f[f] = qf[f] * max(s_sea - s_lens[f - 1], 0.0) / s_sea

            w_ent = 1.2e-5
            fw_new = np.maximum(fw_old + dt * (fw_f[:-1] - fw_f[1:]) - dt * (0.05 * w_ent / np.maximum(h_lens, 0.5)) * fw_old, 1e-3)
            v_new = np.clip(v_old + dt * (qf[:-1] - qf[1:]) + dt * 0.15 * w_ent * width * dx, width * dx * 0.25, width * dx * 11.0)
            h_lens = v_new / (width * dx)
            s_lens = np.clip(s_sea * (1.0 - fw_new / v_new), 0.3, s_sea)

        cases_out[label] = {
            "keel_draft_m": keel_m,
            "landward_lake_km12_lens_depth_m": round(float(h_lens[12]), 3),
            "landward_lake_km12_salinity_psu": round(float(s_lens[12]), 2),
            "seaward_shelf_km22_lens_depth_m": round(float(h_lens[22]), 3),
            "seaward_shelf_km22_salinity_psu": round(float(s_lens[22]), 2),
            "across_ridge_thickness_step_m": round(float(h_lens[14] - h_lens[18]), 3),
            "across_ridge_salinity_front_psu": round(float(s_lens[18] - s_lens[14]), 2),
        }

    return {"wall_s": round(time.perf_counter() - t0, 3), "cases": cases_out}


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C16: FREE-FLOWING WINTER ICE BACKWATER & FIXED INVERTED STAMUKHI KEEL ===", flush=True)
    s16a = run_suite_c16a_freeflowing_vs_weir_usgs()
    s16b = run_suite_c16b_fixed_inverted_stamukhi_keel()

    summary = {
        "campaign": "C16_FreeFlowing_ColdRiver_IceBackwater_and_InvertedStamukhi_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c16a_freeflowing_vs_weir_usgs_winter_stage": s16a,
        "suite_c16b_fixed_inverted_stamukhi_surface_keel": s16b,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C16 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
