# Campaign C40: Closed-Loop Flow <-> BioSideCar Scour, Timing & Live CPC El Nino

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C40_TwoWay_FlowToBioSideCar_Scour_Timing_Duration_and_CPC_ENSO_20261208",
  "elapsed_wall_s": 0.64,
  "suite_c40_0_core_zero_contamination_audit": {
    "files_scanned": 8,
    "violations": 0,
    "verdict": "PASS_ZERO_CORE_CONTAMINATION"
  },
  "suite_c40a_twoway_bed_scour_winner_loser_and_stage_feedback": {
    "weed_state_pre_vs_post_scour": [
      0.85,
      0.212
    ],
    "clean_gravel_pre_vs_post_scour": [
      0.2,
      0.18
    ],
    "benthic_soft_prey_pre_vs_post_scour": [
      0.88,
      0.924
    ],
    "gravel_spawner_sturgeon_salmon_gain_pct": 18.6,
    "weed_ambush_bass_cover_change_pct": -62.1,
    "benthic_prey_grazer_shortterm_change_pct": 5.0,
    "twoway_hydraulic_stage_drop_at_420m3s_cm": -42.91,
    "weed_regrowth_hysteresis_lag_to_50pct_days": 102
  },
  "suite_c40b_wrong_timing_and_prolonged_flood_asymmetry": {
    "timing_jan_prespawn_recruitment_change_pct": 87.4,
    "timing_may_wrongtime_redd_scour_recruitment_change_pct": -93.8,
    "duration_18day_optimal_pulse": {
      "days": 18,
      "end_do_mg_l": 6.78,
      "smolt_floodplain_growth_multiplier_x": 2.55,
      "exported_mehg_ng_l": 0.35,
      "non_wetland_riparian_root_survival_pct": 100.0
    },
    "duration_56day_prolonged_anoxic_flood": {
      "days": 56,
      "end_do_mg_l": 4.91,
      "smolt_floodplain_growth_multiplier_x": 1.12,
      "exported_mehg_ng_l": 0.35,
      "non_wetland_riparian_root_survival_pct": 100.0
    }
  },
  "suite_c40c_live_noaa_cpc_oni_enso_background_clock": {
    "n_live_cpc_years_loaded": 32,
    "strong_el_nino_2015_16": {
      "oni_anomaly_c": 2.59,
      "coastal_sst_baseline_shift_c": 2.02,
      "smolt_marine_entry_forage_multiplier": 0.534,
      "spring_thermal_corridor_closure_shift_days": -29.8,
      "overwinter_invasive_macrophyte_carryover_x": 2.42
    },
    "el_nino_2023_24": {
      "oni_anomaly_c": 1.99,
      "coastal_sst_baseline_shift_c": 1.55,
      "smolt_marine_entry_forage_multiplier": 0.642,
      "spring_thermal_corridor_closure_shift_days": -22.9,
      "overwinter_invasive_macrophyte_carryover_x": 2.09
    },
    "la_nina_2021_upwelling": {
      "oni_anomaly_c": -0.99,
      "coastal_sst_baseline_shift_c": -0.77,
      "smolt_marine_entry_forage_multiplier": 1.178,
      "spring_thermal_corridor_closure_shift_days": 11.4,
      "overwinter_invasive_macrophyte_carryover_x": 0.46
    }
  }
}
```
