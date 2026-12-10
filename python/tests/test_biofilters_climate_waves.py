"""Comprehensive multi-region verification suite for Waves A-D (#228, #264, #270,
#289, #293, #294, #295, #296, #297).

Runs identically in pure Python (Windows local dev) and with compiled `fdmr_py`
(Linux CI & 32-vCPU RunPod compute).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins import layered as layered_plugin
from fdmr_plugins import mudflat, temperature
from fdmr_plugins.biology import (
    BenthicBedTracker,
    biofilters,
    build_sidecar,
    build_telemetry_packet,
    discover_benthic_habitat,
    evaluate_marsh_biofilter,
    fishing,
)
from fdmr_plugins.transport import shoal
from fdmr_runner import bio_context, network_build
from fdmr_store import Store, Value

REPO_ROOT = Path(__file__).resolve().parents[2]
SF_REGION = REPO_ROOT / "regions" / "sf-bay-delta"
COLUMBIA_REGION = REPO_ROOT / "regions" / "columbia"
RHINE_REGION = REPO_ROOT / "regions" / "rhine-meuse"


def test_wave_a_nightly_provenance_and_form_drag_shoal_laws():
    # #270: nightly.html matches stored-input and saved-forecast provenance without overclaiming
    html = (REPO_ROOT / "ui" / "public" / "nightly.html").read_text(encoding="utf-8")
    assert "using stored readings and saved forecast issues where available" in html
    assert "Each run records which inputs it used." in html
    assert "only what was measured before then" not in html

    # #293: map-derived bend & Borda-Carnot/contraction form losses vanish on straight prismatic reaches
    assert layered_plugin.bend_loss_coeff(75.0, 75.0) == 0.0
    assert layered_plugin.bend_loss_coeff(0.0, 360.0) == 0.0
    assert layered_plugin.bend_loss_coeff(10.0, 280.0) == pytest.approx(1.45)
    assert layered_plugin.area_change_loss_coeff(900.0, 900.0) == 0.0
    assert layered_plugin.area_change_loss_coeff(500.0, 1000.0) == pytest.approx(0.25)
    assert layered_plugin.area_change_loss_coeff(1000.0, 500.0) == pytest.approx(0.25)

    # #289: zero-parameter Grizzly (38 km2, 2.2 m, 3.1 km) vs Honker (19 km2, 1.7 m, 3.6 km) conductance
    w_gzl, w_hon = shoal.shoal_junction_weights([(38.0e6, 2.2, 3100.0), (19.0e6, 1.7, 3600.0)])
    assert w_gzl == pytest.approx(0.7504, abs=1e-3)
    assert w_gzl + w_hon == pytest.approx(1.0)

    # #289: shoal tidal-trapping capacitor conserves salt mass to machine precision (< 1e-14) and preserves uniform salinity
    v_ch, a_sh, bed_sh, z0, z1 = 4.5e6, 38.0e6, -1.5, 0.4, 0.85
    sc0, ss0 = 14.0, 9.2
    v_sh_mean = a_sh * (0.5 * (z0 + z1) - bed_sh)
    m0 = v_ch * sc0 + v_sh_mean * ss0
    sc1, ss1 = shoal.step_shoal_capacitor(v_ch, sc0, a_sh, bed_sh, z0, z1, ss0, 10_800.0, 0.65, 900.0)
    m1 = v_ch * sc1 + v_sh_mean * ss1
    assert abs(m1 - m0) / m0 < 1e-14
    sc_eq, ss_eq = shoal.step_shoal_capacitor(v_ch, 10.0, a_sh, bed_sh, z0, z1, 10.0, 10_800.0, 0.65, 900.0)
    assert sc_eq == pytest.approx(10.0, abs=1e-14) and ss_eq == pytest.approx(10.0, abs=1e-14)
    vc_fd, sc_fd, vs_fd, ss_fd = shoal.step_shoal_fill_drain(5.0e6, 10.0, 8.0e6, 10.0, 1.2e6, 3.0e5)
    assert (vc_fd + vs_fd) == pytest.approx(13.0e6) and sc_fd == pytest.approx(10.0) and ss_fd == pytest.approx(10.0)

    # #289: Ri-braked baroclinic profile reduces to pure exponential at gamma=0 and curbs freshwater toe over-spreading
    s_exp = shoal.step_ri_braked_profile(9000.0, 180.0, 10_000.0, 5000.0, 0.0, 8000.0)
    assert s_exp == pytest.approx(180.0 + (9000.0 - 180.0) * math.exp(-2.0), rel=1e-9)
    s_toe = shoal.step_ri_braked_profile(9000.0, 180.0, 28_000.0, 3500.0, 2.0, 8000.0)
    assert 180.0 <= s_toe < 220.0


def test_wave_b_kpa_thermal_mudflat_regimes_and_overbank_profiles():
    # #297: strict kPa saturation vapour pressure at 20 C (~2.338 kPa, never 17.54 mmHg)
    assert temperature.saturation_vapour_pressure_kpa(20.0) == pytest.approx(2.338, abs=0.005)
    t_no_flat, _, _ = temperature.step_two_layer_flat_thermal(
        15.0, 14.5, 15.0, 4.0, 5.0, flat_area_ratio=0.0, air_temp_c=23.0, wind_10m_m_s=2.0, shortwave_w_m2=780.0, dt_s=3600.0
    )
    t_with_flat, t_bot_calm, t_flat = temperature.step_two_layer_flat_thermal(
        15.0, 14.5, 15.0, 4.0, 5.0, flat_area_ratio=1.6, h_flat_m=0.8, flat_exchange_tau_s=5400.0,
        air_temp_c=23.0, wind_10m_m_s=2.0, shortwave_w_m2=780.0, dt_s=3600.0
    )
    assert t_flat > t_with_flat > t_no_flat + 0.03
    assert t_with_flat - t_bot_calm > 0.4

    # Kraus-Turner wind mixing collapses weak stratification under 15 m/s gale
    tw_top, tw_bot, _ = temperature.step_two_layer_flat_thermal(
        17.5, 14.5, 17.5, 3.0, 3.0, flat_area_ratio=0.0, sal_top_psu=10.0, sal_bot_psu=10.1,
        air_temp_c=16.0, wind_10m_m_s=15.0, shortwave_w_m2=80.0, dt_s=3600.0
    )
    assert abs(tw_top - tw_bot) < (17.5 - 14.5) * 0.65

    # #296: 3-regime mudflat tracker + daytime thermal skin-jump verification + EPS armoring + first-flush
    tracker = mudflat.MudflatExposureTracker(np.array([0.8, 0.25, -1.2]))
    st_low = tracker.step(0.5, 4 * 3600.0, shortwave_w_m2=650.0, skin_temp_c=np.array([27.5, 18.0, 17.2]), adjacent_water_temp_c=17.2)
    assert st_low["regime"].tolist() == [mudflat.EXPOSED_AIR_MUD, mudflat.JUST_SUBMERGED_FILM, mudflat.SUBMERGED_SHALLOW]
    assert st_low["valve_open_fraction"][0] == 0.0 and st_low["valve_open_fraction"][2] == 1.0
    assert st_low["eps_tau_c_multiplier"][0] > 2.2
    assert st_low["wave_resuspension_multiplier"][1] > 2.0
    assert not st_low["sav_habitat_viable"][0] and st_low["sav_habitat_viable"][2]

    # Re-wetting exposed flat releases accumulated porewater first-flush pulse
    st_high = tracker.step(1.4, 3600.0, shortwave_w_m2=400.0)
    assert st_high["first_flush_pulse"][0] > 0.05 and st_high["first_flush_pulse"][2] == 0.0

    # #295: steep canyon gorge vs wide floodplain bench overbank Profile(z) up to +12 m
    off = np.linspace(-300.0, 300.0, 121)
    z_gorge = np.where(np.abs(off) <= 50.0, -4.0, 2.0 + 0.30 * (np.abs(off) - 50.0))
    z_flood = np.where(np.abs(off) <= 50.0, -4.0, 2.0 + 0.015 * (np.abs(off) - 50.0))
    p_gorge = network_build.overbank_profile(off, z_gorge, [-50.0, 50.0], top=2.0)
    p_flood = network_build.overbank_profile(off, z_flood, [-50.0, 50.0], top=2.0)
    assert p_gorge["archetype"] == "steep_gorge"
    assert p_flood["archetype"] == "overbank_floodplain"
    assert p_gorge["z"][-1] == pytest.approx(14.0)
    assert p_flood["w_storage"][-1] > p_flood["w_conveyance"][-1] + 150.0
    assert p_gorge["edge_roughness_n"][-1] > p_gorge["edge_roughness_n"][1]


def test_wave_c_three_region_biofilters_depuration_scour_and_cpc_enso(tmp_path):
    # #294: CPC ENSO background store context reader
    store = Store(tmp_path / "store.sqlite")
    store.put_values("cpc", "oni", "sst_anomaly", "degC", [Value(1_800_000_000, 1.35, None)])
    store.put_values("cpc", "nino34", "sst_anomaly", "degC", [Value(1_800_000_000, 1.42, None)])
    clim = bio_context.latest_climate_context(store, 1_800_100_000, upwelling_anomaly=-0.6, flow_percentile_365d=0.18)
    store.close()
    assert clim["enso_phase"] == "el_nino" and clim["oni_c"] == pytest.approx(1.35)

    # #294: BioSideCar bed-scour hysteresis resets weeds, jumps clean gravel -> 1.0, and tracks 17-d floodplain pulse
    sc = build_sidecar(
        {
            "tau_scour_pa": 11.0,
            "vulnerable_redd_months": [5, 6],
            "organisms": [{"id": "sav", "archetype": "submerged_mat", "initial_state": 0.90}],
        }
    )
    pkt_scour = build_telemetry_packet(peak_bed_shear_pa=19.0, shields_mobilized=True, month=2, climate_oni_c=1.35)
    m_scour = sc.tick(pkt_scour, 1.0)
    assert m_scour["clean_spawning_gravel_state"] == pytest.approx(1.0)
    assert m_scour["redd_scour_hazard"] == 0.0
    assert dict(sc.states())["sav"] <= 0.05 + 1e-9

    pkt_recede = build_telemetry_packet(peak_bed_shear_pa=1.5, continuous_inundation_days=17.5, month=2)
    m_rec = sc.tick(pkt_recede, 4.0)
    assert m_rec["days_since_scour"] == pytest.approx(4.0)
    assert m_rec["floodplain_zooplankton_pulse"] > 0.95

    # Multi-region anti-overfitting check: load all 3 contrasting regional biofilter rosters
    for reg in (SF_REGION, COLUMBIA_REGION, RHINE_REGION):
        bf = biofilters.load_biofilters(reg)
        assert bf is not None and len(bf["guilds"]) >= 2 and "bacteria" in bf["pollutants"]

    # Drought recruitment shifts SF brackish Potamocorbula landward while wet flow suppresses it
    sf_bf = biofilters.load_biofilters(SF_REGION)
    pota_cfg = sf_bf["guilds"]["potamocorbula_amurensis"]
    hab_drought = discover_benthic_habitat(
        salinity_30d_psu=np.array([1.0, 8.0, 22.0]),
        peak_bed_shear_pa=np.array([2.0, 2.5, 12.0]),
        air_exposure_hours_24h=np.array([0.0, 0.5, 0.0]),
        substrate_hard_fraction=np.array([0.1, 0.1, 0.8]),
        guild_cfg=pota_cfg,
        flow_percentile_365d=0.10,
    )
    hab_wet = discover_benthic_habitat(
        salinity_30d_psu=np.array([1.0, 8.0, 22.0]),
        peak_bed_shear_pa=np.array([2.0, 2.5, 12.0]),
        air_exposure_hours_24h=np.array([0.0, 0.5, 0.0]),
        substrate_hard_fraction=np.array([0.1, 0.1, 0.8]),
        guild_cfg=pota_cfg,
        flow_percentile_365d=0.90,
    )
    assert hab_drought["biomass_g_dry_m2"][1] > hab_wet["biomass_g_dry_m2"][1] * 1.5
    assert hab_drought["biomass_g_dry_m2"][2] == 0.0  # scoured channel thalweg (12 Pa > 6.5 Pa) holds no clam carpet!

    # Two-compartment biokinetic uptake & depuration half-lives: bacteria (~1.15 d) vs PFOS (~8.7 d) vs Selenium (~46.2 d) vs MeHg (~138.6 d)
    bed = BenthicBedTracker("potamocorbula", pota_cfg, sf_bf["pollutants"])
    rep_spill = bed.step_all(
        biomass_g_dry_m2=18.0,
        water_temp_c=20.0,
        salinity_psu=12.0,
        ssc_mg_l=40.0,
        do_mg_l=7.8,
        depth_m=2.5,
        air_exposure_hours_24h=0.0,
        water_pollutants={
            "bacteria": (50.0, 20.0),
            "pfos": (4.0, 8.0),
            "selenium": (2.5, 18.0),
            "methylmercury": (0.2, 4.5),
        },
        dt_days=14.0,
    )
    assert rep_spill["bacteria"]["depuration_half_life_days"] == pytest.approx(math.log(2.0) / 0.60, rel=1e-3)
    assert rep_spill["pfos"]["depuration_half_life_days"] == pytest.approx(math.log(2.0) / 0.08, rel=1e-3)
    assert rep_spill["selenium"]["depuration_half_life_days"] == pytest.approx(math.log(2.0) / 0.029, rel=1e-3)
    assert rep_spill["methylmercury"]["depuration_half_life_days"] == pytest.approx(math.log(2.0) / 0.005, rel=1e-3)

    # Flush water clean for 7 days: bacteria clears rapidly while Selenium & MeHg hang on in clam tissue!
    se_peak = rep_spill["selenium"]["tissue_ug_g_dry"]
    bac_peak = rep_spill["bacteria"]["tissue_ug_g_dry"]
    rep_clean = bed.step_all(
        biomass_g_dry_m2=18.0,
        water_temp_c=20.0,
        salinity_psu=12.0,
        ssc_mg_l=25.0,
        do_mg_l=8.0,
        depth_m=2.5,
        air_exposure_hours_24h=0.0,
        water_pollutants={},
        dt_days=7.0,
    )
    assert rep_clean["bacteria"]["tissue_ug_g_dry"] < bac_peak * 0.03
    assert rep_clean["selenium"]["tissue_ug_g_dry"] > se_peak * 0.80

    # #228 & #278: Emergent marsh filters N, P, and SSC when oxygenated, and flips to MeHg export when warm & anoxic
    marsh_oxic = evaluate_marsh_biofilter(
        marsh_area_m2=4.0e6, tidal_prism_m3_per_tide=1.2e6, mean_depth_on_plain_m=0.45,
        vegetation_biomass_state=0.85, water_temp_c=21.0, do_mg_l=6.5, residence_days=1.5,
        inflowing_ssc_mg_l=55.0, inflowing_nitrate_mg_l=1.8, inflowing_phosphate_mg_l=0.25, inflowing_hg_ng_l=12.0,
    )
    marsh_anoxic = evaluate_marsh_biofilter(
        marsh_area_m2=4.0e6, tidal_prism_m3_per_tide=1.2e6, mean_depth_on_plain_m=0.45,
        vegetation_biomass_state=0.85, water_temp_c=24.0, do_mg_l=1.1, residence_days=12.0,
        inflowing_ssc_mg_l=55.0, inflowing_nitrate_mg_l=1.8, inflowing_phosphate_mg_l=0.25, inflowing_hg_ng_l=12.0,
    )
    assert marsh_oxic["sediment_trapped_kg_day"] > 50_000.0
    assert marsh_oxic["nitrate_removed_kg_day"] > 400.0
    assert marsh_anoxic["anoxic_methylation_active"] == 1.0
    assert marsh_anoxic["mehg_exported_mg_day"] > marsh_oxic["mehg_exported_mg_day"] * 100.0


def test_wave_d_multiregion_scour_spawning_legal_zones_and_bite_advisory(tmp_path):
    # Create synthetic JSON daily cycle fields so test runs even without compiled .fdf reader
    for r_id, sal, temp in (("delta", [0.3, 6.0], [15.5, 16.0]), ("river", [0.1, 0.1], [15.0, 15.5]),
                            ("tidal", [0.4, 8.0], [14.5, 15.0]), ("willamette", [0.0, 0.0], [14.0, 14.5])):
        (tmp_path / r_id).mkdir(parents=True, exist_ok=True)
        (tmp_path / r_id / "2026-10-10.json").write_text(
            json.dumps({"salinity": sal, "temperature": temp, "flow": [250.0, 260.0]}), encoding="utf-8"
        )
        (tmp_path / r_id / "2026-03-15.json").write_text(
            json.dumps({"salinity": sal, "temperature": temp, "flow": [420.0, 480.0]}), encoding="utf-8"
        )

    # 1. SF Bay-Delta: contrast post-scour spawner (white_sturgeon / fall_run_chinook) vs non-scour (striped_bass),
    # area-specific legal zones (fall_run_chinook closed in delta vs open in river), and mud-blowout vs receding bite window!
    sf_idx_oct = {
        "cycle": "sf_oct",
        "now": "2026-10-10T00:00Z",
        "reaches": [
            {"id": "delta", "kind": "1d-tidal-network", "time": {"days": ["2026-10-10"]}},
            {"id": "river", "kind": "river-routing", "time": {"days": ["2026-10-10"]}},
        ],
    }
    fx_recede = fishing.forecast(
        SF_REGION,
        tmp_path,
        sf_idx_oct,
        env_context={
            "oni_c": -0.8,  # La Nina cool productive ocean
            "upwelling_anomaly": 0.9,
            "clean_spawning_gravel_state": 0.92,
            "days_since_scour": 6.0,
            "hydrograph_limb": "receding",
            "ssc_mg_l": 35.0,
            "current_speed_m_s": 0.55,
            "do_mg_l": 8.4,
            "tissue_hangover_warnings": [{"guild": "potamocorbula_amurensis", "pollutant": "selenium", "days_to_clear": 38.0}],
        },
    )
    fc_day = fx_recede["species"]["fall_run_chinook"]["days"][0]
    assert not fc_day["legal_zones"]["delta"]["retention_allowed"]
    assert fc_day["legal_zones"]["river"]["retention_allowed"]
    assert fc_day["spawning_and_climate"]["enso_phase"] == "la_nina"
    assert fc_day["spawning_and_climate"]["spawning_state"] == "prime_post_scour_flushed_gravel_receding_limb"
    assert fc_day["bite_advisory"]["bite_state"] == "prime_bite_window"
    assert fc_day["bite_advisory"]["bite_score"] >= 80

    # Mud-blowout peak flood locks out sight-feeding Chinook while benthic scent-feeding White Sturgeon still feeds!
    sf_idx_mar = {
        "cycle": "sf_mar",
        "now": "2026-03-15T00:00Z",
        "reaches": [{"id": "delta", "kind": "1d-tidal-network", "time": {"days": ["2026-03-15"]}}],
    }
    fx_mud = fishing.forecast(
        SF_REGION,
        tmp_path,
        sf_idx_mar,
        env_context={"ssc_mg_l": 190.0, "hydrograph_limb": "receding", "current_speed_m_s": 0.5},
    )
    ws_mud = fx_mud["species"]["white_sturgeon"]["days"][0]
    assert ws_mud["bite_advisory"]["bite_score"] >= 75  # 190 mg/L is prime turbidity for barbel/electroreceptor sturgeon!
    assert not ws_mud["legal_zones"]["delta"]["retention_allowed"]  # catch_and_release_only

    # 2. Columbia River (#264): independent PNW rules (Buoy 10 / lower mainstem vs Willamette legal zones + Spring Chinook mud lockout)
    col_idx_mar = {
        "cycle": "col_mar",
        "now": "2026-03-15T00:00Z",
        "reaches": [
            {"id": "tidal", "kind": "1d-tidal-network", "time": {"days": ["2026-03-15"]}},
            {"id": "willamette", "kind": "river-routing", "time": {"days": ["2026-03-15"]}},
        ],
    }
    col_mud = fishing.forecast(COLUMBIA_REGION, tmp_path, col_idx_mar, env_context={"ssc_mg_l": 185.0})
    assert col_mud["species"]["spring_chinook_columbia"]["days"][0]["bite_advisory"]["bite_state"] == "mud_blowout_lockout"
    assert col_mud["species"]["columbia_white_sturgeon"]["days"][0]["bite_advisory"]["bite_score"] >= 60
    assert not col_mud["species"]["columbia_steelhead_wild"]["days"][0]["legal_zones"]["tidal"]["targeting_allowed"]


def test_wave5_to_wave7_hardening_guards():
    # C54 / #297: NaN weather dropout never poisons water or mudflat temperature state
    t1, t2, tf = temperature.step_two_layer_flat_thermal(
        15.0,
        14.5,
        15.2,
        4.0,
        5.0,
        air_temp_c=float("nan"),
        rel_humidity_frac=float("nan"),
        wind_10m_m_s=float("nan"),
        shortwave_w_m2=float("nan"),
        cloud_frac=float("nan"),
        dt_s=900.0,
    )
    assert math.isfinite(t1) and math.isfinite(t2) and math.isfinite(tf)

    # C52 / #289: Exact closed-form implicit integral + shallow-channel cubic depth attenuation
    s_exact = shoal.step_ri_braked_profile(10_000.0, 180.0, 28_000.0, 3_500.0, 2.0, 8_000.0)
    assert s_exact == pytest.approx(200.192_532_537_797, abs=1e-7)
    s_deep = shoal.step_ri_braked_profile(22_000.0, 180.0, 15_000.0, 5000.0, 2.0, 8000.0, depth_m=18.0, ref_strait_depth_m=18.0)
    s_shal = shoal.step_ri_braked_profile(22_000.0, 180.0, 15_000.0, 5000.0, 2.0, 8000.0, depth_m=7.5, ref_strait_depth_m=18.0)
    assert s_shal < s_deep * 0.45

    # C45 / #298 / Wave 11: If compiled fdmr_py is present, verify NaN wave guard, Albertson jet, Doppler action, & strict Anderson bound
    try:
        import fdmr_py as native
    except ImportError:
        native = None
    if native is not None and hasattr(native, "wave_albertson_ebb_jet_decay"):
        assert native.wave_current_action_factor(11.0, 7.5, float("nan"), -1.0) == 1.0
        u_bar = native.wave_albertson_ebb_jet_decay(1.35, 10_200.0, 1600.0, 10.5, 0.003)
        assert 0.15 < u_bar < 0.85
        f_dop, blocked = native.wave_doppler_action_factor(10.0, 500.0, 0.0, 500.0, -1.0)
        assert (not blocked) and f_dop == pytest.approx(1.156_332_312_5, abs=1e-5)
        aa = native.AndersonAccelerator(3, 0.9, 1e-13)
        cand, used_fb = aa.propose_bounded([1.0], [-10.0], [1.0], 0.7, [0.0], [True])
        assert used_fb and cand[0] > 0.0


def test_transient_branched_salinity_1d_constancy_and_threemile_flux():
    # Uniform salinity S = 10.0 psu across mouth, north, south, and all cells must stay 10.000000000000
    # under rising/falling tides and inter-branch crossover (exact continuity closure!).
    reach = shoal.TransientBranchedSalinity1D()
    reach.s_psu[:] = 10.0
    for k in range(36):
        z_t = 1.15 * math.sin(2.0 * math.pi * k / 12.0) - 0.35 * math.cos(2.0 * math.pi * k / 25.0)
        rep = reach.step(
            900.0,
            z_t,
            10.0,
            420.0 + 90.0 * math.sin(k * 0.2),
            85.0,
            s_north_psu=10.0,
            s_south_psu=10.0,
            enable_tidal_prism=True,
        )
        assert np.max(np.abs(reach.s_psu - 10.0)) < 1e-11
        assert math.isfinite(rep["q_crossover_north_to_south_m3_s"])

