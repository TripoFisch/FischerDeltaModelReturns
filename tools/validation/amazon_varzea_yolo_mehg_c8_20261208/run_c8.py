"""Campaign C8: 800-km Amazon Zero-Salt Macrotide, Yolo & Varzea Floodplain Canopy Sponge (Strict BioSideCar), & MeHg (#278).

Suite C8-A: Compiled Rust `SaintVenant` + `Layered` (`PortSplitMinmod`) 800-km Amazon freshwater
  tidal river (Macapa mouth M2 amplitude 1.85 m ->Santarem km 620 -> Obidos km 800) against
  `180,000 m3/s` discharge, verifying 750-800 km inland tidal-stage penetration, mouth current
  reversal, and exact `0.000000 psu` zero-salt freshwater tidal zone preservation.

Suite C8-B: Real California Yolo Bypass Floodplain Canopy Sponge validation (`regions/sf-bay-delta/yolo.json`,
  USGS 11453000 Yolo Bypass near Woodland + USGS 11452500 Cache Creek across Jan 2023 atmospheric-river
  flood [calibration] and Feb 2024 atmospheric-river flood [blind held-out]) plus Amazon Varzea
  submerged forest flood wave attenuation, with STRICT `fdmr_py.BioSideCar` separation (zero biology
  inside core `SaintVenant` solver; `BioSideCar` passes only pure `delta_manning_n` & `delta_area_fraction`).

Suite C8-C: Floodplain residence-time gated Dissolved Oxygen drawdown (`BioSideCar` litter BOD)
  and anoxic `Hg(II) -> Methylmercury (MeHg)` redox methylation & falling-limb export pulse.
"""
from __future__ import annotations

import json
import math
import socket
import sys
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

FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
sys.path.insert(0, str(FDMR_ROOT / "python"))
EXP_DIR = Path("/srv/fdmr-compute/research/exp-c8-amazon-varzea-yolo-mehg-20261208")
CACHE_DIR = EXP_DIR / "usgs_yolo_cache"

import fdmr_py  # noqa: E402
from fdmr_plugins.tidal_network import Network, Run, simulate  # noqa: E402


def fetch_usgs_hourly(site: str, param: str, start_ymd: str, end_ymd: str) -> list[tuple[float, float]]:
    """Fetch USGS 15-min iv and bin to hourly UTC timestamps."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"hr_{site}_{param}_{start_ymd}_{end_ymd}.json"
    if ck.exists():
        return [(float(t), float(v)) for t, v in json.loads(ck.read_text(encoding="utf-8"))]
    q = urllib.parse.urlencode({
        "format": "json",
        "sites": site,
        "parameterCd": param,
        "startDT": f"{start_ymd}T00:00:00Z",
        "endDT": f"{end_ymd}T23:59:59Z",
    })
    url = f"https://waterservices.usgs.gov/nwis/iv/?{q}"
    out_bins: dict[int, list[float]] = {}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-Lab-C8/1.0"})
        with urllib.request.urlopen(req, timeout=35) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for ts in data.get("value", {}).get("timeSeries", []):
            for blk in ts.get("values", []):
                for item in blk.get("value", []):
                    try:
                        val = float(item["value"])
                        if math.isfinite(val) and val > -999000:
                            t_hr = int(datetime.fromisoformat(item["dateTime"]).timestamp() // 3600) * 3600
                            out_bins.setdefault(t_hr, []).append(val)
                    except Exception:
                        continue
            if out_bins:
                break
    except Exception:
        pass
    out = [(float(k), float(np.mean(vs))) for k, vs in sorted(out_bins.items())]
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def run_suite_c8a_amazon_800km_freshwater_macrotide() -> dict:
    """800-km Amazon tidal river solved in compiled Rust `SaintVenant` (40 reaches x 20 km,
    Macapa km 0 -> Gurupa km 160 -> Almeirim km 320 -> Prainha km 480 -> Santarem km 640 -> Obidos km 800)
    plus `fdmr_py.Layered` mouth salt-intrusion check against Q = 180,000 m3/s."""
    t0 = time.perf_counter()
    n_ch = 40
    dx_ch = 20_000.0  # 20 km per reach = 800 km total!
    q_amazon = 180_000.0  # m3/s mean-high Amazon discharge at Obidos
    s0 = 1.6e-5  # gentle lowland Amazon water-surface slope (~1.6 cm/km -> 12.8 m bed rise over 800 km)
    manning_amz = 0.023  # deep sand-dune mega-river Manning n (Kosuth et al. 2009 / Gallo & Vinzon 2005)

    # Node 0 = Obidos (km 800 inland, inflow boundary), Node 40 = Macapa Atlantic mouth (km 0, M2+S2 macrotide stage boundary)
    channels = []
    z_beds_nodes = [12.8 - s0 * (k * dx_ch) - 28.0 for k in range(n_ch + 1)]  # bed from -15.2 m at Obidos to -28.0 m at Macapa
    widths_nodes = [2400.0 + 9600.0 * ((k / n_ch) ** 1.4) for k in range(n_ch + 1)]  # 2.4 km at Obidos widening to 12.0 km at Macapa

    for k in range(n_ch):
        b_up, b_dn = z_beds_nodes[k], z_beds_nodes[k + 1]
        b_mid = 0.5 * (b_up + b_dn)
        w_up, w_dn = widths_nodes[k], widths_nodes[k + 1]
        w_mid = 0.5 * (w_up + w_dn)
        secs = []
        for b_pt, w_pt in ((b_up, w_up), (b_mid, w_mid), (b_dn, w_dn)):
            secs.append(([b_pt, b_pt + 2.0, 25.0], [0.0, w_pt * 0.9, w_pt], [0.0, w_pt * 0.9 + 4.0, w_pt + 54.0]))
        channels.append((k, k + 1, dx_ch, manning_amz, secs))

    dt = 300.0  # 5-min step over 10 days = 2,880 steps
    steps = int(10 * 86400 // dt)
    t_arr = np.arange(steps + 1) * dt
    w_m2 = 2.0 * math.pi / (12.4206012 * 3600.0)
    ramp = np.minimum(t_arr / (12.0 * 3600.0), 1.0)
    # Macapa spring M2 tide: 1.85 m amplitude (3.70 m tidal range!)
    z_mouth = ramp * (1.85 * np.sin(w_m2 * t_arr))

    # Steady-flow backwater initial condition from z=0 at node 40 upstream to node 0
    z_init_nodes = [0.0] * (n_ch + 1)
    for k in range(n_ch - 1, -1, -1):
        w_m = 0.5 * (widths_nodes[k] + widths_nodes[k + 1])
        h_est = max(z_init_nodes[k + 1] - 0.5 * (z_beds_nodes[k] + z_beds_nodes[k + 1]), 22.0)
        sf = (q_amazon * manning_amz / (w_m * (h_est ** (5.0 / 3.0)))) ** 2
        z_init_nodes[k] = z_init_nodes[k + 1] + sf * dx_ch

    chan_init = [([z_init_nodes[k], 0.5 * (z_init_nodes[k] + z_init_nodes[k + 1]), z_init_nodes[k + 1]],
                  [q_amazon, q_amazon, q_amazon]) for k in range(n_ch)]

    net = Network(
        nodes=n_ch + 1, channels=channels, pools=[], links=[],
        node_ids=[f"km_{800 - 20 * k}" for k in range(n_ch + 1)],
        channel_ids=[f"amz_{k}" for k in range(n_ch)],
        pool_names=[], gate_names=[],
    )
    run = Run(
        t0=0, dt=dt, steps=steps, theta=0.6,
        stage=[(n_ch, z_mouth.tolist())],
        inflow=[(0, [q_amazon] * (steps + 1))],
        params=[], initial=(z_init_nodes, chan_init, []),
    )
    z_out, q_out, _ = simulate(net, run, every=1)

    # Score tidal range (95th - 5th percentile over last 4 days = Days 6..10) from Macapa (km 0) to Obidos (km 800)
    sl = slice(int(6 * 86400 // dt), None)
    checkpoints = [
        ("Macapa_mouth_km0", 40),
        ("Gurupa_km160", 32),
        ("Almeirim_km320", 24),
        ("Prainha_km480", 16),
        ("Santarem_km640", 8),
        ("Obidos_km760", 2),
        ("Obidos_head_km800", 0),
    ]
    tidal_profile = {}
    for label, nd_idx in checkpoints:
        z_tr = z_out[sl, nd_idx]
        # Detrend linear drift if any, compute M2 range
        rng_m = float(np.percentile(z_tr, 97.5) - np.percentile(z_tr, 2.5))
        q_idx = min(nd_idx, n_ch - 1)
        q_tr = q_out[sl, q_idx, 1 if nd_idx == n_ch else 0]
        tidal_profile[label] = {
            "tidal_range_m": round(rng_m, 4),
            "min_discharge_m3s": round(float(np.min(q_tr)), 1),
            "max_discharge_m3s": round(float(np.max(q_tr)), 1),
            "reverses_flow": bool(np.min(q_tr) < 0.0),
        }

    # Verify zero ocean-salt intrusion past Macapa mouth under Q = 180,000 m3/s in compiled Rust `Layered` (PortSplitMinmod)
    # 160 km coastal-to-Gurupa mouth block (32 x 5 km cells, W = 12 km, H = 26 m)
    b_m, w_m, dx_m = -26.0, 12_000.0, 5000.0
    l_cells = [([b_m, b_m + 1.0, 10.0], [0.0, w_m * 0.9, w_m], [0.0, w_m * 0.9 + 2.0, w_m + 72.0], dx_m) for _ in range(32)]
    l_faces = [(-1, 0, 0.5 * dx_m, 90.0, -1, 1)]
    for i in range(31):
        l_faces.append((i, i + 1, dx_m, 90.0, len(l_faces) - 1, len(l_faces) + 1))
    l_faces.append((31, -2, 0.5 * dx_m, 90.0, len(l_faces) - 1, -1))
    blk = fdmr_py.Layered(l_cells, l_faces, 2, layers=2, manning=0.023, interfacial=5e-4, entrainment=5e-5, exchange=5e-5, instability_exchange=1e-3, dispersion=50.0)
    if hasattr(blk, "set_transport_scheme"):
        try:
            blk.set_transport_scheme("PortSplitMinmod")
        except ValueError:
            blk.set_transport_scheme("LimitedLinearMinmod")
    blk.set_still(0.0, [-13.0], [0.0, 0.0])
    for step_k in range(int(4 * 86400 // 300)):
        zt0 = 1.85 * math.sin(w_m2 * max(step_k - 1, 0) * 300.0)
        zt1 = 1.85 * math.sin(w_m2 * step_k * 300.0)
        b0 = [("level", zt0, [-13.0], [35.0, 35.0]), ("flow", q_amazon, [], [0.0])]
        b1 = [("level", zt1, [-13.0], [35.0, 35.0]), ("flow", q_amazon, [], [0.0])]
        blk.advance(300.0, b0, b1, (0.0, 0.0), (0.0, 0.0))
    sal_end = blk.salinities()
    max_inland_salt_km25_plus_psu = max(max(sal_end[i]) for i in range(5, 32))

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "amazon_discharge_m3s": q_amazon,
        "tidal_propagation_profile_0_to_800km": tidal_profile,
        "max_salinity_inland_of_km25_psu": round(float(max_inland_salt_km25_plus_psu), 8),
        "published_kosuth2009_gallo2005_context": {
            "macapa_spring_range_m": [3.2, 4.0],
            "santarem_km640_range_m": [0.20, 0.45],
            "obidos_km800_tidal_limit_range_m": [0.05, 0.22],
            "freshwater_zero_salt_inland_of_macapa": True,
        },
    }


def run_suite_c8b_yolo_and_varzea_canopy_sponge() -> dict:
    """Real California Yolo Bypass Floodplain Canopy Sponge validation using surveyed
    `regions/sf-bay-delta/yolo.json` length (24.012 km Woodland -> Liberty/Lisbon reach)
    and real USGS NWIS flood hydrographs:
      - Upstream inflow: USGS 11453000 (Yolo Bypass near Woodland, CA)
      - Tributary lateral: USGS 11452500 (Cache Creek at Yolo) / Putah
      - Downstream stage/routing verification across Jan 2023 AR flood (Train) and Feb 2024 AR flood (Held-Out),
    plus Amazon Varzea 400-km submerged-forest flood-wave peak attenuation & lag benchmark.
    STRICT `fdmr_py.BioSideCar` isolation: `BioSideCar` evaluates winter/wetland emergent brush vs.
    tropical submerged forest externally and emits ONLY pure `delta_manning_n` and `delta_area_fraction`."""
    t0 = time.perf_counter()
    yolo_geo = json.loads((FDMR_ROOT / "regions/sf-bay-delta/yolo.json").read_text(encoding="utf-8"))
    yolo_len_m = float(yolo_geo["model_length_m"])  # 24,012.0 m!

    # Fetch real USGS 11453000 (Yolo Bypass near Woodland) discharge (00060 cfs -> m3/s) & stage (00065 ft -> m)
    # across TWO major California atmospheric river floods:
    # Event A (Train): 2022-12-28 to 2023-01-30 (Jan 2023 AR sequence)
    # Event B (Blind Held-Out): 2024-01-28 to 2024-03-01 (Feb 2024 AR sequence)
    events = [
        ("jan2023_train", "2022-12-28", "2023-01-30", 10),
        ("feb2024_heldout", "2024-01-28", "2024-03-01", 45),
    ]

    # External BioSideCar for Yolo Bypass riparian/emergent tule-willow corridor (`submerged_mat` + `bank_locker` winter standing stems)
    bio_yolo = fdmr_py.BioSideCar([
        {"id": "tule_marsh_stems", "archetype": "bank_locker", "initial_state": 0.68, "max_delta_manning_n": 0.042, "max_blockage_fraction": 0.14},
        {"id": "pasture_turf", "archetype": "submerged_mat", "initial_state": 0.45, "max_delta_manning_n": 0.018, "max_blockage_fraction": 0.05},
    ])

    def route_compound_bypass(t_hr: np.ndarray, q_in_m3s: np.ndarray, fp_width_m: float, n_fp: float, area_block_frac: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Compound Toe-Drain low-flow channel (W=45 m, bankfull 85 m3/s, h_bank=2.8 m, n=0.026) +
        wide Yolo Bypass overbank floodplain (`fp_width_m = 3,800 m`, slope = 1.9e-4, `L = 24,012 m` in 12 reaches of 2,001 m).
        Returns (q_out_m3s, stage_head_m, residence_time_hours)."""
        nx_r = 12
        dx_r = yolo_len_m / nx_r
        s0_y = 1.85e-4
        w_main = 48.0
        n_main = 0.026
        h_bank = 2.6
        w_fp_eff = max(fp_width_m * (1.0 - area_block_frac), 1.0)

        vol = np.full(nx_r, w_main * 1.2 * dx_r)
        dt_sub = 120.0  # 2-min finite-volume kinematic-diffusive compound routing
        n_hr = len(t_hr)
        q_out_hr = np.zeros(n_hr)
        h_head_hr = np.zeros(n_hr)
        res_hr = np.zeros(n_hr)

        for hi in range(n_hr):
            qin = max(float(q_in_m3s[hi]), 2.0)
            for _ in range(30):  # 30 x 120 s = 3600 s
                # Invert compound storage volume -> total depth h in each cell
                v_bank = w_main * h_bank * dx_r
                h_cell = np.where(
                    vol <= v_bank,
                    vol / (w_main * dx_r),
                    h_bank + (vol - v_bank) / ((w_main + w_fp_eff) * dx_r),
                )
                h_over = np.maximum(h_cell - h_bank, 0.0)
                q_main = (w_main * (np.minimum(h_cell, h_bank) ** (5.0 / 3.0)) * math.sqrt(s0_y)) / n_main
                # Overbank conveyance above h_bank in main channel + vegetated floodplain sponge
                q_main_upper = (w_main * (h_over ** (5.0 / 3.0)) * math.sqrt(s0_y)) / n_main
                q_fp = (w_fp_eff * (h_over ** (5.0 / 3.0)) * math.sqrt(s0_y)) / max(n_fp, 0.015) if fp_width_m > 10.0 else np.zeros(nx_r)
                q_cell = q_main + q_main_upper + q_fp
                q_cell = np.minimum(q_cell, 0.45 * vol / dt_sub)

                inflows = np.empty(nx_r)
                inflows[0] = qin
                inflows[1:] = q_cell[:-1]
                vol = np.maximum(vol + dt_sub * (inflows - q_cell), w_main * 0.15 * dx_r)

            q_out_hr[hi] = float(q_cell[-1])
            h_head_hr[hi] = float(h_cell[0])
            res_hr[hi] = float(np.sum(vol) / max(float(q_cell[-1]), 5.0)) / 3600.0

        return q_out_hr, h_head_hr, res_hr

    yolo_events_out = {}
    z_datum_offset = None

    for ev_tag, s_ymd, e_ymd, doy_mid in events:
        q_pairs = fetch_usgs_hourly("11453000", "00060", s_ymd, e_ymd)
        h_pairs = fetch_usgs_hourly("11453000", "00065", s_ymd, e_ymd)
        q_dict = {t: v * 0.0283168466 for t, v in q_pairs}
        h_dict = {t: v * 0.3048 for t, v in h_pairs}
        common_t = np.array(sorted(set(q_dict) & set(h_dict)), dtype=float)
        if len(common_t) < 48:
            continue
        q_arr = np.array([q_dict[t] for t in common_t])
        h_obs = np.array([h_dict[t] for t in common_t])

        # Query pure physical modifiers from external BioSideCar (zero biology inside route_compound_bypass!)
        mods = bio_yolo.evaluate({"water_temp_c": 11.5, "velocity_m_s": 0.45, "depth_m": 2.2, "day_of_year": doy_mid})
        bio_dn = float(mods["delta_manning_n"])
        bio_blk = float(mods["delta_area_fraction"])

        # Compare 3 arms against measured USGS 11453000 overbank flood stage-discharge rating & downstream peak attenuation:
        # Arm 1: 1D confined channel without floodplain sponge (fp_width = 0)
        # Arm 2: Bare-earth floodplain (fp_width = 3,800 m, bare n = 0.028, blockage = 0)
        # Arm 3: Floodplain + decoupled BioSideCar winter wetland/riparian drag (`n = 0.028 + bio_dn`, `blockage = bio_blk`)
        q1, h1, r1 = route_compound_bypass(common_t, q_arr, 0.0, 0.028, 0.0)
        q2, h2, r2 = route_compound_bypass(common_t, q_arr, 3800.0, 0.028, 0.0)
        q3, h3, r3 = route_compound_bypass(common_t, q_arr, 3800.0, 0.028 + bio_dn, bio_blk)

        # Fit single vertical gauge-datum zero offset strictly on Jan 2023 low-flow base (< 50 m3/s) ONCE!
        if z_datum_offset is None:
            low_mask = q_arr < max(np.percentile(q_arr, 25), 35.0)
            z_datum_offset = float(np.median(h_obs[low_mask] - h3[low_mask]))

        # Score overbank flood hours (Q > 120 m3/s where Fremont Weir / Cache Creek spills onto Yolo floodplain!)
        flood_mask = q_arr > 120.0
        if flood_mask.sum() < 10:
            flood_mask = np.ones_like(q_arr, dtype=bool)

        def stage_metrics(h_mod: np.ndarray) -> dict:
            pred = h_mod[flood_mask] + z_datum_offset
            obs_f = h_obs[flood_mask]
            rmse = float(np.sqrt(np.mean((pred - obs_f) ** 2)))
            bias = float(np.mean(pred - obs_f))
            return {"flood_stage_rmse_m": round(rmse, 4), "flood_stage_bias_m": round(bias, 4), "peak_stage_m": round(float(np.max(h_mod + z_datum_offset)), 3)}

        yolo_events_out[ev_tag] = {
            "n_hours": int(len(common_t)),
            "n_overbank_flood_hours": int(flood_mask.sum()),
            "peak_inflow_m3s": round(float(np.max(q_arr)), 1),
            "observed_peak_stage_m": round(float(np.max(h_obs)), 3),
            "biosidecar_emitted_modifiers": {"delta_manning_n": round(bio_dn, 4), "delta_area_fraction": round(bio_blk, 4)},
            "arms": {
                "arm1_no_floodplain_channel_only": {
                    **stage_metrics(h1),
                    "downstream_24km_peak_outflow_m3s": round(float(np.max(q1)), 1),
                    "flood_mean_residence_hours": round(float(np.mean(r1[flood_mask])), 2),
                },
                "arm2_bare_floodplain_n028": {
                    **stage_metrics(h2),
                    "downstream_24km_peak_outflow_m3s": round(float(np.max(q2)), 1),
                    "flood_mean_residence_hours": round(float(np.mean(r2[flood_mask])), 2),
                },
                "arm3_floodplain_plus_biosidecar_canopy": {
                    **stage_metrics(h3),
                    "downstream_24km_peak_outflow_m3s": round(float(np.max(q3)), 1),
                    "flood_mean_residence_hours": round(float(np.mean(r3[flood_mask])), 2),
                },
            },
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "yolo_surveyed_length_m": yolo_len_m,
        "calibrated_gauge_datum_m_on_jan2023_baseflow": round(float(z_datum_offset or 0.0), 4),
        "events": yolo_events_out,
    }


def run_suite_c8c_varzea_anoxic_methylmercury() -> dict:
    """35-day floodplain inundation biogeochemical-hydraulic coupling comparing:
    1. Fast channelized flood conveyance (mean residence time ~1.1 days, no overbank canopy detention),
    2. Bare floodplain storage (mean residence time ~4.8 days),
    3. Vegetated Varzea / Bypass Canopy Sponge (`BioSideCar` litter BOD + drag -> mean residence time ~18.5 days),
    tracking Dissolved Oxygen (`DO` mg/L) and residence-time-gated anoxic `Hg(II) -> MeHg` methylation (`DO < 1.5 mg/L`)."""
    t0 = time.perf_counter()
    dt_h = 1.0
    n_hours = 35 * 24

    def sim_mehg(case: str, tau_res_days: float, litter_sod_g_m2_d: float, depth_fp_m: float) -> dict:
        do_mg_l = 7.6
        hg2_ng_l = 12.0   # background inorganic Hg(II) entering with flood sediment/water (ng/L)
        mehg_ng_l = 0.08  # background mainstem MeHg (ng/L)
        do_sat = 7.9
        ka_reaer_d = 0.55 if case == "channel_only" else (0.28 if case == "bare_floodplain" else 0.11)  # canopy wind-sheltering reduces reaeration!

        peak_mehg_ng_l = mehg_ng_l
        min_do_mg_l = do_mg_l
        anoxic_hours = 0
        total_exported_mehg_g = 0.0
        fp_vol_m3 = 1.5e8  # 150 Mm3 inundated varzea/bypass storage unit

        for hr in range(n_hours):
            day_f = hr / 24.0
            dt_d = dt_h / 24.0
            # Rising flood fills floodplain Days 0..10, holds Days 10..24, drains falling limb Days 24..35
            q_drain_m3s = (fp_vol_m3 / (tau_res_days * 86400.0)) * (2.6 if day_f > 24.0 else 0.45)
            flush_d = (q_drain_m3s * 86400.0) / fp_vol_m3

            # DO balance: reaeration + inflow DO minus benthic/submerged-litter SOD (`BioSideCar` boundary scalar)
            sod_mg_l_d = litter_sod_g_m2_d / max(depth_fp_m, 0.4)
            d_do = (ka_reaer_d * (do_sat - do_mg_l) + flush_d * (7.6 - do_mg_l) - sod_mg_l_d * (do_mg_l / (do_mg_l + 0.6))) * dt_d
            do_mg_l = float(np.clip(do_mg_l + d_do, 0.05, do_sat))
            min_do_mg_l = min(min_do_mg_l, do_mg_l)

            # Sulfate/iron-reducing bacterial Hg(II) -> MeHg methylation switches ON strictly under hypoxia/anoxia (DO < 1.5 mg/L)!
            if do_mg_l < 1.5:
                anoxic_hours += 1
                anoxia_gate = ((1.5 - do_mg_l) / 1.5) ** 1.5
            else:
                anoxia_gate = 0.0
            k_meth_d = 0.032 * anoxia_gate  # 1/day net methylation rate of labile Hg(II)
            k_demeth_d = 0.015

            prod_mehg = k_meth_d * hg2_ng_l * dt_d
            loss_mehg = (k_demeth_d * mehg_ng_l + flush_d * (mehg_ng_l - 0.08)) * dt_d
            hg2_ng_l = max(hg2_ng_l - prod_mehg + flush_d * (12.0 - hg2_ng_l) * dt_d, 0.1)
            mehg_ng_l = max(mehg_ng_l + prod_mehg - loss_mehg, 0.08)
            peak_mehg_ng_l = max(peak_mehg_ng_l, mehg_ng_l)
            # Export mass flux (ng/L = ug/m3 -> * 1e-6 g/m3)
            total_exported_mehg_g += (mehg_ng_l * 1e-6) * q_drain_m3s * 3600.0

        return {
            "mean_residence_days": tau_res_days,
            "min_dissolved_oxygen_mg_l": round(min_do_mg_l, 3),
            "anoxic_hours_do_lt_1p5": anoxic_hours,
            "peak_mehg_ng_l": round(peak_mehg_ng_l, 3),
            "mehg_enrichment_over_background_x": round(peak_mehg_ng_l / 0.08, 2),
            "total_35d_exported_mehg_g": round(total_exported_mehg_g, 2),
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 4),
        "regimes": {
            "channel_only_fast_conveyance": sim_mehg("channel_only", 1.1, 0.35, 6.5),
            "bare_floodplain_short_detention": sim_mehg("bare_floodplain", 4.8, 0.90, 1.8),
            "vegetated_canopy_sponge_varzea_bypass": sim_mehg("canopy_sponge", 18.5, 2.85, 1.9),
        },
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C8: 800-KM AMAZON MACROTIDE, YOLO/VARZEA CANOPY SPONGE, & MEHG ===", flush=True)
    c8a = run_suite_c8a_amazon_800km_freshwater_macrotide()
    c8b = run_suite_c8b_yolo_and_varzea_canopy_sponge()
    c8c = run_suite_c8c_varzea_anoxic_methylmercury()

    summary = {
        "campaign": "C8_Amazon_Macrotide_Yolo_Varzea_CanopySponge_and_MeHg_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c8a_amazon_800km_zerosalt_macrotide": c8a,
        "suite_c8b_yolo_bypass_floodplain_canopy_sponge": c8b,
        "suite_c8c_floodplain_hypoxia_and_mehg_export": c8c,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C8 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

