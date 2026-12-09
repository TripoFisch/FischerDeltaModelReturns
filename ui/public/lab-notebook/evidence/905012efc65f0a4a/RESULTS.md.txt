# Campaign C26: Zero-Retune Blind 3-Estuary Generalization Tournament

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C26_ZeroRetune_Blind_3Estuary_Generalization_Tournament_20261208",
  "elapsed_wall_s": 35.14,
  "tuning_parameters_fitted": 0,
  "suite_c26a_delaware_bay_to_trenton_stage_and_drought_salt": {
    "wall_s": 14.56,
    "mean_trenton_drought_q_m3s": 90.3,
    "stage_reedy_point_8551910_centered_rmse_m": 0.3598,
    "stage_philadelphia_8545240_centered_rmse_m": 0.9264,
    "stage_philadelphia_noaa_harmonic_rmse_m": 0.1331,
    "tidal_amplification_std_lewes_to_philly_obs_vs_mod": [
      1.422,
      2.474
    ],
    "drought_salinity_intrusion_zero_retune": {
      "frozen_1d_const_disp": {
        "reedy_island_01482800_rmse_us_cm": 3210.4,
        "chester_pa_01477050_rmse_us_cm": 3341.6,
        "chester_pa_mean_obs_vs_mod_us_cm": [
          1653.6,
          4895.7
        ]
      },
      "frozen_2L_portsplit_ridamped": {
        "reedy_island_01482800_rmse_us_cm": 2871.2,
        "chester_pa_01477050_rmse_us_cm": 1265.6,
        "chester_pa_mean_obs_vs_mod_us_cm": [
          1653.6,
          2633.4
        ]
      }
    }
  },
  "suite_c26b_cook_inlet_alaska_macrotidal_and_winter_ice": {
    "wall_s": 2.38,
    "seasons": {
      "summer_open_water_jul2024": {
        "frozen_open_water_n020": {
          "nikiski_9455760_obs_range_p95_p05_m": 6.965,
          "nikiski_9455760_rmse_m": 2.1854,
          "nikiski_9455760_rel_rmse_pct_of_range": 27.16,
          "anchorage_9455920_obs_max_range_m": 10.667,
          "anchorage_9455920_rmse_m": 5.4055,
          "anchorage_9455920_rel_rmse_pct_of_range": 50.68
        }
      },
      "winter_macrotidal_ice_jan2024": {
        "frozen_open_water_n020": {
          "nikiski_9455760_obs_range_p95_p05_m": 6.258,
          "nikiski_9455760_rmse_m": 2.0406,
          "nikiski_9455760_rel_rmse_pct_of_range": 27.59
        },
        "frozen_ice_roof_sabaneev": {
          "nikiski_9455760_obs_range_p95_p05_m": 6.258,
          "nikiski_9455760_rmse_m": 1.899,
          "nikiski_9455760_rel_rmse_pct_of_range": 25.68
        }
      }
    }
  },
  "suite_c26c_upper_chesapeake_susquehanna_surge_and_biosidecar": {
    "wall_s": 18.19,
    "susquehanna_flats_biosidecar_state": 0.7352,
    "tolchester_8573364_noaa_harmonic_rmse_m": 0.1932,
    "tolchester_8573364_zero_retune_sturgeon_rmse_m": 0.3874,
    "rmse_gain_vs_noaa_harmonics_pct": -100.46
  }
}
```
