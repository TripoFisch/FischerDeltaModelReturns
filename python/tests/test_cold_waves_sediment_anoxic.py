"""End-to-end Python verification for:
- #275: Frazil oil/particulate encapsulation & cryogenic dissolved solute exclusion
- #274: Under-ice 2-layer coastal river plume, upside-down Ekman drift, stamukhi keel barrier & breakup paddles
- #263: Linear wave dispersion, shoaling, and Battjes-Janssen depth-limited breaking (gamma_b = 0.55)
- #277: Two-speed dam-removal sediment pulse (fast fines vs. slow MPM coarse bedload) + x-biology coupling
- #278: Shelf-expelled/hypersaline estuarine regimes, BioSideCar lunar/seasonal/STST & floodplain litter DO drawdown,
        and hypoxia-triggered Hg -> MeHg transformation kinetics.
"""

from __future__ import annotations

import fdmr_py
from fdmr_plugins.biology import sidecar


def test_cold_regions_encapsulation_solute_exclusion_and_under_ice_plumes():
    # #275: Dissolved solute exclusion conserves column mass while amplifying under-ice concentration
    ex = fdmr_py.ice_solute_exclusion(12.0, 2.0, 1.0, 1.0)
    assert ex["exclusion_factor"] > 1.8
    assert ex["liquid_conc"] > 21.5
    assert abs(ex["column_mass_per_m2"] - 24.0) < 1e-12

    # #275: Floating oil scavenges in FallFreezeUp, freezes weathering in WinterLocked, melts over weeks in SpringBreakup
    free, enc = fdmr_py.ice_step_encapsulated_inventory(
        100.0, 0.0, True, 0.0, "fall_freeze_up", 0.8, 0.0, 8.0 * 3600.0
    )
    assert enc > 70.0 and abs((free + enc) - 100.0) < 1e-12
    v_lock, dt_lock = fdmr_py.ice_parcel_kinematics(True, "winter_locked", 1.0, 0.9, 0.4, 3600.0)
    assert v_lock == 0.0 and dt_lock == 0.0
    free2, enc2 = fdmr_py.ice_step_encapsulated_inventory(
        free, enc, True, 0.0, "spring_breakup", 0.5, 4.0, 14.0 * 86400.0
    )
    assert free2 > free + 0.5 * enc and abs((free2 + enc2) - 100.0) < 1e-12

    # #274: Zero-wind winter pancake, upside-down Ekman, stamukhi 15 m keel barrier, and breakup paddles
    kz_open = fdmr_py.ice_plume_vertical_diffusivity(0.0, 11.0)
    kz_lock = fdmr_py.ice_plume_vertical_diffusivity(1.0, 11.0)
    kz_pad = fdmr_py.ice_plume_vertical_diffusivity(0.45, 11.0)
    assert kz_lock < 1e-5 < kz_open and kz_pad > 1.5 * kz_open

    mx, my = fdmr_py.ice_upside_down_ekman(0.0, 0.75, 1.35e-4)
    assert mx < 0.0 and abs(my) < 1e-15

    q_blk, _ = fdmr_py.ice_stamukhi_barrier_exchange(4.0, 15.0, 1500.0)
    q_ovr, _ = fdmr_py.ice_stamukhi_barrier_exchange(16.5, 15.0, 1500.0)
    assert q_blk == 0.0 and q_ovr > 50.0

    col = fdmr_py.ice_step_plume_column(1.0e7, 3.5, 20.0, 0.9, 1.5, 32.0, 3600.0, 1.0, 12.0, 400.0)
    assert col["stamukhi_underflow_m3_s"] == 0.0
    assert col["u_upper_m_s"] < 0.9


def test_coastal_bar_wave_shoaling_and_depth_limited_breaking():
    # #263: Moderate swell shoals (Ks > 1.1); severe storm wave breaks at gamma_b * h = 0.55 * 8 = 4.4 m
    hs_mod, ks_mod, brk_mod = fdmr_py.wave_shoal_significant_height(1.2, 14.0, 128.0, 10.0)
    assert ks_mod > 1.10 and not brk_mod and hs_mod > 1.32

    hs_brk, _, brk_storm = fdmr_py.wave_shoal_significant_height(6.5, 15.0, 128.0, 8.0)
    assert brk_storm and abs(hs_brk - 0.55 * 8.0) < 1e-12

    series = fdmr_py.wave_shoal_series([1.2, 6.5], [14.0, 15.0], 128.0, [10.0, 8.0])
    assert len(series["hs_m"]) == 2 and series["is_breaking"] == [0.0, 1.0]


def test_two_speed_dam_removal_sediment_and_biology_boundary():
    # #277: 20M kg reservoir deposit behind intact dam -> remove dam -> fast washload vs slow MPM coarse wave
    chain = fdmr_py.TwoSpeedSedimentChain(
        [
            (0.0, 8.0e6, 12.0e6, 1.0),
            (0.0, 0.0, 5.0e4, None),
            (0.0, 0.0, 5.0e4, None),
            (0.0, 0.0, 5.0e4, None),
            (0.0, 0.0, 5.0e4, None),
        ]
    )
    hyd = [(4000.0, 42.0, 2.4, 260.0, 0.038)] + [(4000.0, 75.0, 1.9, 260.0, 0.033)] * 4

    # Intact dam blocks 100% of coarse bedload
    d_intact = chain.step(3600.0, hyd)
    assert d_intact[0]["coarse_out_kg_s"] == 0.0

    # Remove dam: fines race to coast and cut light, coarse aggrades Reach 1 while conserving both fractions
    chain.set_dam_intact_fraction(0, 0.0)
    for _ in range(96):
        diag = chain.step(900.0, hyd)
    tot = chain.totals()
    assert tot["coastal_exported_fines_kg"] > 4.0e6
    assert diag[1]["bed_aggradation_m"] > 0.0
    assert abs(tot["total_fines_mass_kg"] - 8.0e6) / 8.0e6 < 1e-12
    assert abs(tot["total_coarse_mass_kg"] - 12.2e6) / 12.2e6 < 1e-12


def test_floodplain_biocar_lunar_seasonal_clocks_and_anoxic_mercury_methylation():
    # #278 + BioSideCar temporal boundary:
    roster = {
        "organisms": [
            {
                "id": "floodplain_forest_and_migrator",
                "archetype": "bank_locker",
                "initial_state": 1.0,
                "max_delta_manning_n": 0.095,
                "litter_sod_g_o2_m2_day": 6.5,
                "stst_swim_speed_m_s": 0.02,
                "stst_months": [3, 6],
                "stst_spring_tide_min": 0.4,
                "active_hours": [20.0, 4.0],
            }
        ]
    }
    sc = sidecar.build_sidecar(roster)
    # Boreal April (month=4), full-moon spring tide (lunar_phase=0.5), midnight (hour=1.0), flood tide
    mods = sc.evaluate(
        {
            "water_temp_c": 28.0,
            "velocity_m_s": 0.05,
            "depth_m": 1.4,
            "month": 4,
            "lunar_phase": 0.5,
            "hour_of_day": 1.0,
            "is_flood_tide": True,
        }
    )
    assert mods["delta_manning_n"] > 0.09
    assert mods["benthic_do_demand_mg_l_day"] > 5.0
    assert abs(mods["vertical_migration_m_s"] - 0.02) < 1e-12

    # Floodplain DO drops < 1.5 mg/L, triggering rapid Hg -> MeHg conversion while conserving total Hg mass
    do_fp = fdmr_py.bio_step_dissolved_oxygen(
        7.4, 28.0, 0.04, 1.4, mods["benthic_do_demand_mg_l_day"], 3.0 * 86400.0
    )
    do_main = fdmr_py.bio_step_dissolved_oxygen(7.4, 27.0, 1.5, 9.0, 0.2, 3.0 * 86400.0)
    assert do_fp < 1.5 and do_main > 6.5

    kept_fp, mehg_fp = fdmr_py.fate_step_anoxic_transformation([(28.0, do_fp, 86400.0)] * 14)
    kept_main, mehg_main = fdmr_py.fate_step_anoxic_transformation([(27.0, do_main, 86400.0)] * 14)
    assert abs(kept_fp - 1.0) < 1e-12 and abs(kept_main - 1.0) < 1e-12
    assert mehg_main < 0.005 and mehg_fp > 0.20

    # Estuarine regime classifier distinguishes shelf-expelled megaplume and hypersaline inverse estuary
    reg_exp, fr_exp, _ = fdmr_py.classify_estuarine_regime(220_000.0, 100_000.0, 15.0, 0.02, 28.0, 35.5, 27.0)
    reg_inv, _, drho_inv = fdmr_py.classify_estuarine_regime(5.0, 4_000.0, 6.0, 43.0, 26.0, 35.0, 26.0)
    assert reg_exp == "shelf_expelled_plume" and fr_exp >= 1.0
    assert reg_inv == "hypersaline_inverse" and drho_inv > 5.0

    # #288: BioSideCar scales 2D Flooded spatial cover into pure numerical drag_per_m outside core solver
    drags = sidecar.scale_flooded_vegetation_drag(sc, [0.0, 0.5, 1.0], {"water_temp_c": 22.0}, 0.045)
    assert drags == [0.0, 0.0225, 0.045]
