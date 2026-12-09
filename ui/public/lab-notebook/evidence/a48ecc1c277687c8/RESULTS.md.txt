# Campaign C23: Ice & BioSideCar Guardrail Sweep

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C23_GuardrailSweep_FroudeIceGate_Photoperiod_LittoralWidth_20261208",
  "elapsed_wall_s": 2.46,
  "suite_c23_0_source_p3_zero_contamination_audit": {
    "files_scanned": 12,
    "violations": 0,
    "verdict": "PASS_ZERO_CORE_CONTAMINATION"
  },
  "suite_c23a_froude_ice_bridging_5rivers": {
    "wall_s": 0.078,
    "rivers": {
      "St_John_Fort_Kent_ME": {
        "n_winter_days": 101,
        "mean_open_froude": 0.2599,
        "mean_beltaos_bridged_cover_fr0285": 0.9498,
        "ice_blind_winter_rmse_m": 0.6716,
        "c16_ungated_winter_rmse_m": 0.5688,
        "juxtaposition_fr009_winter_rmse_m": 0.6706,
        "c23_beltaos_consolidation_fr0285_winter_rmse_m": 0.5668,
        "gain_vs_ice_blind_pct": 15.61,
        "gain_vs_c16_ungated_pct": 0.36
      },
      "Aroostook_Washburn_ME": {
        "n_winter_days": 101,
        "mean_open_froude": 0.2727,
        "mean_beltaos_bridged_cover_fr0285": 0.9493,
        "ice_blind_winter_rmse_m": 0.7883,
        "c16_ungated_winter_rmse_m": 0.5421,
        "juxtaposition_fr009_winter_rmse_m": 0.7877,
        "c23_beltaos_consolidation_fr0285_winter_rmse_m": 0.5383,
        "gain_vs_ice_blind_pct": 31.72,
        "gain_vs_c16_ungated_pct": 0.71
      },
      "Piscataquis_DoverFoxcroft_ME_SteepRiffle": {
        "n_winter_days": 101,
        "mean_open_froude": 0.3704,
        "mean_beltaos_bridged_cover_fr0285": 0.626,
        "ice_blind_winter_rmse_m": 0.1372,
        "c16_ungated_winter_rmse_m": 0.3141,
        "juxtaposition_fr009_winter_rmse_m": 0.1372,
        "c23_beltaos_consolidation_fr0285_winter_rmse_m": 0.2083,
        "gain_vs_ice_blind_pct": -51.81,
        "gain_vs_c16_ungated_pct": 33.67
      },
      "Yellowstone_Sidney_MT": {
        "n_winter_days": 101,
        "mean_open_froude": 0.16,
        "mean_beltaos_bridged_cover_fr0285": 0.95,
        "ice_blind_winter_rmse_m": 0.7801,
        "c16_ungated_winter_rmse_m": 0.2705,
        "juxtaposition_fr009_winter_rmse_m": 0.7476,
        "c23_beltaos_consolidation_fr0285_winter_rmse_m": 0.2705,
        "gain_vs_ice_blind_pct": 65.33,
        "gain_vs_c16_ungated_pct": 0.0
      },
      "Red_River_Fargo_ND_WeirPool": {
        "n_winter_days": 101,
        "mean_open_froude": 0.0742,
        "mean_beltaos_bridged_cover_fr0285": 0.95,
        "ice_blind_winter_rmse_m": 0.0671,
        "c16_ungated_winter_rmse_m": 0.0661,
        "juxtaposition_fr009_winter_rmse_m": 0.0661,
        "c23_beltaos_consolidation_fr0285_winter_rmse_m": 0.0661,
        "gain_vs_ice_blind_pct": 1.59,
        "gain_vs_c16_ungated_pct": 0.0
      }
    }
  },
  "suite_c23b_photoperiod_senescence_2021_barrier": {
    "wall_s": 0.035,
    "august_peak_sav_state": 0.9964,
    "december_31_sav_without_photoperiod": 0.9993,
    "december_31_sav_with_photoperiod_38N": 0.2239,
    "c13_without_photoperiod": {
      "BET_all_mae": 168.16,
      "BAC_all_mae": 120.39,
      "BET_novdec_mae": 247.55,
      "BAC_novdec_mae": 145.35
    },
    "c23_with_photoperiod_senescence": {
      "BET_all_mae": 163.55,
      "BAC_all_mae": 113.91,
      "BET_novdec_mae": 212.33,
      "BAC_novdec_mae": 113.81
    }
  },
  "suite_c23c_littoral_width_fraction_stjohns_elwha": {
    "wall_s": 2.24,
    "stjohns_fl_floating_hyacinth": {
      "littoral_width_fraction": 0.22,
      "bare_warm_stage_rmse_m": 0.3281,
      "c17_full_width_100pct_stage_rmse_m": 0.3664,
      "c23_littoral_22pct_parallel_conveyance_rmse_m": 0.3396,
      "harm_reduction_vs_c17_fullwidth_pct": 70.08
    },
    "elwha_alder_lateral_bar_fraction": {
      "observed_usgs_1Mt_arrival_window_days": [
        480,
        760
      ],
      "c15_full_width_100pct_alder_arrival_day": 1543,
      "c23_lateral_bar_20pct_alder_arrival_day": 606,
      "end_year5_lower_reach_bar_retention_m": 0.156
    }
  }
}
```
