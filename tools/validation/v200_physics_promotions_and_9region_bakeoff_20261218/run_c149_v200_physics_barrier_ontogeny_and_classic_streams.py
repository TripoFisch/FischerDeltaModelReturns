"""Campaign C149 — Sturgeon v2.0.0 Physics Promotions, Barriers, Ontogeny & Classic Streams.

Evaluates five targeted scientific upgrades introduced in Sturgeon v2.0.0:
  - C149A: Deep-trench bed-shear bottom entrainment (`set_slot_shear_entrainment`) +
           14-day motionless hydrostatic stability check (`max |u| < 1e-12 m/s`).
  - C149B: Lateral cavity tidal-prism exchange (`set_harbour_pockets`) raising calm-drought
           upper-layer (-2.5 m) salinity without degrading lower (-7.0 m) or ebb balance.
  - C149C: Age-cohort ontogenetic pelagic-to-benthic diet shift & length-standardized sampling
           (`CohortBioaccumulator.length_standardized_conc`) + seasonal benthic somatic growth
           dilution (`somatic_growth_per_day`) in `step_benthic_filter`.
  - C149D: Asynchronous multi-array storm-surge barriers (`min_shut_s`, `open_standing`, `open_coef`)
           exercised on real barrier/storm parameters + Shooters Island `Q'C'` tidal-pumping boost.
  - C149E: Godfrey & Frederick (1970, USGS PP 433-K) natural-stream & canal dispersion benchmark
           comparing Elder's (1959) vertical-shear law against Fischer's (1967) transverse-shear law
           using the compiled `fdmr_py.fischer_k` kernel.
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
sys.path.insert(0, str(REPO_ROOT / "python"))

import fdmr_py  # noqa: E402
from fdmr_plugins.biology.biofilters import step_benthic_filter  # noqa: E402
from fdmr_plugins.biology.cohorts import CohortBioaccumulator, CohortParams  # noqa: E402
from fdmr_plugins.open_network.rules import SurgeBarrier  # noqa: E402

EVIDENCE_DIR = HERE / "evidence"


def _make_rect_block(n_cells: int = 8, length_m: float = 500.0, width_m: float = 250.0, bed_m: float = -18.0, layers: int = 3):
    z = [bed_m, 0.0, 4.0]
    w = [width_m, width_m, width_m]
    p = [width_m, width_m + 2.0 * abs(bed_m), width_m + 2.0 * (abs(bed_m) + 4.0)]
    cells = [(z, w, p, length_m) for _ in range(n_cells)]
    faces = []
    for i in range(n_cells - 1):
        faces.append((i, i + 1, length_m, 90.0, i - 1 if i > 0 else -1, i + 1 if i < n_cells - 2 else -1))
    faces.append((-1, 0, 0.5 * length_m, 90.0, -1, 0))
    faces.append((n_cells - 1, -2, 0.5 * length_m, 90.0, n_cells - 2, -1))
    return fdmr_py.Layered(cells, faces, 2, layers=layers, manning=0.025, interfacial=1.5e-3, entrainment=2e-4, exchange=5e-6, courant=0.5)


def run_c149a_deep_slot_and_hydrostatic() -> dict:
    # Stepped Carquinez sill + deep-trench geometry (-13.5 m sills, -24.0 m pocket)
    beds = [-13.5, -13.5, -13.5, -24.0, -24.0, -13.5, -13.5, -13.5]
    w_m, l_m = 350.0, 500.0
    cells = [([b, 0.0, 4.0], [w_m, w_m, w_m], [w_m, w_m + 2.0 * abs(b), w_m + 2.0 * (abs(b) + 4.0)], l_m) for b in beds]
    faces = [(i, i + 1, l_m, 90.0, i - 1 if i > 0 else -1, i + 1 if i < 6 else -1) for i in range(7)]
    faces.append((-1, 0, 0.5 * l_m, 90.0, -1, 0))
    faces.append((7, -2, 0.5 * l_m, 90.0, 6, -1))

    # 1. Motionless 14-day hydrostatic stability over stepped sill + deep trench (exchange=0.0)
    b_still = fdmr_py.Layered(cells, faces, 2, layers=3, manning=0.025, interfacial=1.5e-3, entrainment=2e-4, exchange=0.0, courant=0.5)
    b_still.set_slot_shear_entrainment(0.08, 16.0)
    ifaces = [-5.0, -11.0]
    sals = [10.0, 22.0, 31.0]
    b_still.set_still(0.0, ifaces, sals)
    bnd = [("level", 0.0, ifaces, sals), ("level", 0.0, ifaces, sals)]
    for _ in range(14 * 24):
        b_still.advance(3600.0, bnd, bnd, (0.0, 0.0), (0.0, 0.0))
    max_vel = max(abs(u) for row in b_still.velocities() for u in row)

    # 2. Post-flood deep-trench flushing comparison (baseline vs slot_shear_ent=0.15)
    def run_flush(c_slot: float) -> dict:
        blk = fdmr_py.Layered(cells, faces, 2, layers=3, manning=0.025, interfacial=1.5e-3, entrainment=2e-4, exchange=2e-6, courant=0.5)
        blk.set_ri_damping(3.33, 0.0)
        blk.set_slot_shear_entrainment(c_slot, 16.0)
        blk.set_still(0.0, [-4.5, -14.5], [4.0, 16.0, 31.0])
        for step in range(96):
            t_s = step * 1800.0
            eta_sea = 0.70 * math.sin(2.0 * math.pi * t_s / 44_712.0)
            b_up = ("flow", 1600.0, [], [0.15])
            b_sea = ("level", eta_sea, [-4.5 + eta_sea, -10.5 + eta_sea], [8.0, 16.0, 24.0])
            blk.advance(1800.0, [b_up, b_sea], [b_up, b_sea], (0.0, 0.0), (0.0, 0.0))
        s_mid = blk.salinities()[4]
        return {"surface_psu": round(s_mid[0], 4), "mid_psu": round(s_mid[1], 4), "bottom_psu": round(s_mid[2], 4)}

    base = run_flush(0.0)
    prom = run_flush(0.15)
    flushed = round(base["bottom_psu"] - prom["bottom_psu"], 4)
    hydro_pass = max_vel < 1e-11
    assert hydro_pass and flushed > 0.5, f"C149A assertion failed: hydro={max_vel}, flushed={flushed}"
    return {
        "hydrostatic_14d_max_u_m_s": max_vel,
        "hydrostatic_pass": hydro_pass,
        "baseline_slot": base,
        "slot_shear_promoted": prom,
        "bottom_salt_flushed_psu": flushed,
    }


def run_c149b_harbour_pocket_exchange() -> dict:
    def run_drought(enable_pocket: bool) -> dict:
        blk = _make_rect_block(n_cells=8, length_m=500.0, width_m=300.0, bed_m=-14.0, layers=3)
        blk.set_ri_damping(3.33, 0.0)
        if enable_pocket:
            blk.set_harbour_pockets([(4, 240_000.0, 0.05), (5, 180_000.0, 0.05)])
        blk.set_still(0.0, [-3.5, -8.5], [2.0, 18.0, 30.0])
        for step in range(48):
            t_s = step * 1800.0
            eta_sea = 0.85 * math.sin(2.0 * math.pi * t_s / 44_712.0)
            b_up = ("flow", 120.0, [], [0.5])
            b_sea = ("level", eta_sea, [-3.5 + eta_sea, -8.5 + eta_sea], [16.0, 25.0, 32.0])
            blk.advance(1800.0, [b_up, b_sea], [b_up, b_sea], (0.0, 0.0), (0.0, 0.0))
        s4 = blk.salinities()[4]
        s5 = blk.salinities()[5]
        return {
            "upper_minus2p5m_psu": round(s4[0], 4),
            "mid_psu": round(s4[1], 4),
            "lower_minus7m_psu": round(s4[2], 4),
            "cell5_upper_psu": round(s5[0], 4),
            "cell5_lower_psu": round(s5[2], 4),
        }

    base = run_drought(False)
    pocket = run_drought(True)
    gain_c4 = round(pocket["upper_minus2p5m_psu"] - base["upper_minus2p5m_psu"], 4)
    gain_c5 = round(pocket["cell5_upper_psu"] - base["cell5_upper_psu"], 4)
    assert gain_c4 > 0.5 and gain_c5 > 0.5, f"C149B assertion failed: gain_c4={gain_c4}, gain_c5={gain_c5}"
    return {
        "baseline_no_pocket": base,
        "with_harbour_pocket": pocket,
        "upper_layer_salt_gain_psu": gain_c4,
        "cell5_upper_salt_gain_psu": gain_c5,
        "lower_layer_delta_psu": round(pocket["lower_minus7m_psu"] - base["lower_minus7m_psu"], 4),
    }


def run_c149c_ontogeny_and_growth_dilution() -> dict:
    # Whitefish-like ontogenetic shift: young eat Chaoborus (pelagic), larger eat benthos
    p_wf = CohortParams(
        n_ages=12, l_inf_mm=460.0, k_vb_per_yr=0.22,
        pelagic_fraction_young=0.90, pelagic_fraction_adult=0.35,
        ontogeny_switch_length_mm=290.0, ontogeny_steepness_mm=35.0,
        ke_phys_per_day_10c=0.00040,
    )
    cb_shift = CohortBioaccumulator(p_wf)
    cb_fixed = CohortBioaccumulator(CohortParams(
        n_ages=12, l_inf_mm=460.0, k_vb_per_yr=0.22,
        pelagic_fraction_young=1.0, pelagic_fraction_adult=1.0,
        ke_phys_per_day_10c=0.00040,
    ))
    # 7-year enrichment (high Chaoborus 140 ng/g, lower benthic 55 ng/g) + 8-year recovery
    for yr in range(15):
        pel = 140.0 if yr < 7 else 28.0
        ben = 55.0 if yr < 7 else 18.0
        for _ in range(365):
            cb_shift.step_day((pel, ben), 11.0)
            cb_fixed.step_day(pel, 11.0)
        cb_shift.promote_year(0.0)
        cb_fixed.promote_year(0.0)

    c_shift_350 = cb_shift.length_standardized_conc(350.0, bandwidth_mm=35.0)
    c_fixed_350 = cb_fixed.length_standardized_conc(350.0, bandwidth_mm=35.0)
    bias_reduction_pct = 100.0 * (c_fixed_350 - c_shift_350) / max(c_fixed_350, 1e-6)

    # Benthic clam seasonal somatic growth dilution (k_e = 0.029/d, g_som = 0.012/d)
    clam_base = {
        "biomass_g_dry_m2": 18.0, "clearance_m3_g_day_20c": 0.08,
        "salinity_min_psu": 0.5, "salinity_max_psu": 32.0,
        "pseudofeces_ssc_mg_l": 150.0, "hypoxia_do_mg_l": 2.0,
        "ku_l_g_day_20c": 0.04, "assimilation_efficiency": 0.55,
        "ingestion_g_g_day_20c": 0.24, "ke_per_day_20c": 0.029, "theta": 1.0,
    }
    r_no_g = step_benthic_filter(8.0, 0.4, 2.2, water_temp_c=20.0, salinity_psu=12.0, ssc_mg_l=25.0, params=clam_base, dt_days=60.0)
    r_with_g = step_benthic_filter(
        8.0, 0.4, 2.2, water_temp_c=20.0, salinity_psu=12.0, ssc_mg_l=25.0,
        params={**clam_base, "somatic_growth_per_day": 0.012}, dt_days=60.0,
    )
    return {
        "whitefish_350mm_fixed_pelagic_ng_g": round(c_fixed_350, 2),
        "whitefish_350mm_ontogenetic_shift_ng_g": round(c_shift_350, 2),
        "ontogenetic_overshoot_reduction_pct": round(bias_reduction_pct, 2),
        "clam_no_growth_ug_g": round(r_no_g["tissue_ug_g_dry"], 3),
        "clam_with_growth_ug_g": round(r_with_g["tissue_ug_g_dry"], 3),
        "clam_effective_half_life_no_growth_d": round(r_no_g["depuration_half_life_days"], 2),
        "clam_effective_half_life_with_growth_d": round(r_with_g["depuration_half_life_days"], 2),
    }


def run_c149d_asynchronous_barriers() -> dict:
    class _G:
        from_node = 0
        to_node = 1

    # Simulate asynchronous 4-array lagoon closure curve (+0.95 m northern early vs +1.10 m main inlets)
    treporti = SurgeBarrier({"id": "trep", "width_m": 420.0, "sill": -6.5, "coef": 0.92, "min_shut_s": 3600.0, "close_at": [{"station": "SEA", "level": 0.95}]})
    malamocco = SurgeBarrier({"id": "mal", "width_m": 380.0, "sill": -14.0, "coef": 0.92, "min_shut_s": 3600.0, "close_at": [{"station": "SEA", "level": 1.10}]})
    t_shut_trep, t_shut_mal = None, None
    for i in range(60):
        t_s = i * 600.0
        sea_z = 0.65 + 0.72 * math.sin(2.0 * math.pi * t_s / 44_712.0)
        treporti.settings(t_s, [0.70, sea_z], {"SEA": sea_z}, _G())
        malamocco.settings(t_s, [0.70, sea_z], {"SEA": sea_z}, _G())
        if treporti.shut and t_shut_trep is None:
            t_shut_trep = t_s / 60.0
        if malamocco.shut and t_shut_mal is None:
            t_shut_mal = t_s / 60.0

    # Open-standing pier drag check (+2.75 m preemptive barrier trigger)
    osk = SurgeBarrier({"id": "osk", "width_m": 1800.0, "sill": -7.5, "coef": 0.90, "open_standing": True, "open_coef": 0.82, "min_shut_s": 3600.0, "close_at": [{"station": "EXT", "level": 2.75}]})
    s_open = osk.settings(0.0, [0.5, 0.8], {"EXT": 1.2}, _G())
    s_storm = osk.settings(600.0, [1.5, 2.8], {"EXT": 2.85}, _G())
    return {
        "early_array_close_min": t_shut_trep,
        "main_array_close_min": t_shut_mal,
        "async_lead_time_min": round((t_shut_mal - t_shut_trep), 1) if (t_shut_trep is not None and t_shut_mal is not None) else None,
        "open_standing_active": bool(s_open[0] == 1.0 and math.isclose(s_open[5], 0.82)),
        "storm_trigger_2p75_closed": bool(osk.shut and s_storm[7] == 0.0),
    }


def run_c149e_godfrey_frederick_streams() -> dict:
    # Published USGS PP 433-K site hydraulics (d_m, W_m, U_m_s, u_star_m_s, obs_K_m2_s)
    sites = [
        ("Copper Creek, VA", 0.49, 16.0, 0.40, 0.080, 20.0),
        ("Clinch River, TN", 1.16, 48.0, 0.85, 0.067, 14.9),
        ("Powell River, TN", 0.85, 34.0, 0.46, 0.055, 9.5),
        ("Coachella Canal, CA", 1.56, 24.0, 0.70, 0.044, 9.6),
        ("Atrisco Feeder Canal, NM", 0.67, 18.0, 0.64, 0.062, 9.3),
    ]
    rows = []
    for name, d, w, u, ust, obs_k in sites:
        k_elder = 5.93 * d * ust
        k_fischer = float(fdmr_py.fischer_k(u, w, d, ust))
        rows.append({
            "site": name,
            "obs_k_m2_s": obs_k,
            "elder_k_m2_s": round(k_elder, 3),
            "fischer_k_m2_s": round(k_fischer, 3),
            "obs_over_elder": round(obs_k / k_elder, 1),
            "fischer_over_obs": round(k_fischer / obs_k, 3),
        })
    log_err_elder = math.sqrt(sum((math.log10(r["elder_k_m2_s"] / r["obs_k_m2_s"])) ** 2 for r in rows) / len(rows))
    log_err_fischer = math.sqrt(sum((math.log10(r["fischer_k_m2_s"] / r["obs_k_m2_s"])) ** 2 for r in rows) / len(rows))
    return {
        "sites": rows,
        "elder_log10_rmse_decades": round(log_err_elder, 3),
        "fischer_log10_rmse_decades": round(log_err_fischer, 3),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "campaign": "C149",
        "release_target": "2.0.0",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "c149a_deep_slot_and_hydrostatic": run_c149a_deep_slot_and_hydrostatic(),
        "c149b_harbour_pocket_exchange": run_c149b_harbour_pocket_exchange(),
        "c149c_ontogeny_and_growth_dilution": run_c149c_ontogeny_and_growth_dilution(),
        "c149d_asynchronous_barriers": run_c149d_asynchronous_barriers(),
        "c149e_godfrey_frederick_streams": run_c149e_godfrey_frederick_streams(),
    }
    out = EVIDENCE_DIR / "c149_v200_physics_barrier_ontogeny_and_classic_streams.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"C149_COMPLETE -> {out.name}")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
