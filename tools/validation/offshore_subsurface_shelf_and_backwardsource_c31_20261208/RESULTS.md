# Campaign C31: Offshore Subsurface Profiles, Outer-Shelf Radar Blend & Backward Source Tracing

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C31_Offshore_Subsurface_OuterShelfBlend_and_BackwardAdjointAttribution_20261208",
  "elapsed_wall_s": 4.06,
  "suite_c31a_subsurface_multibin_adcp_and_upwelling": {
    "ports_multibin_adcp_profile": {
      "bin_18_z_2.5m": {
        "n": 360,
        "z_m": -2.5,
        "obs_rms_speed_ms": 0.921,
        "obs_residual_ms": 0.044,
        "mod_2d_rms_ms": 0.99,
        "mod_3d_rms_ms": 1.1071,
        "mod_2d_residual_ms": -0.025,
        "mod_3d_residual_ms": -0.1575
      },
      "bin_10_z_14.0m": {
        "n": 360,
        "z_m": -14.0,
        "obs_rms_speed_ms": 0.947,
        "obs_residual_ms": -0.0444,
        "mod_2d_rms_ms": 0.99,
        "mod_3d_rms_ms": 1.0441,
        "mod_2d_residual_ms": -0.025,
        "mod_3d_residual_ms": -0.0825
      },
      "bin_3_z_26.0m": {
        "n": 336,
        "z_m": -26.0,
        "obs_rms_speed_ms": 0.74,
        "obs_residual_ms": 0.11,
        "mod_2d_rms_ms": 0.99,
        "mod_3d_rms_ms": 0.9041,
        "mod_2d_residual_ms": -0.025,
        "mod_3d_residual_ms": 0.1074
      }
    },
    "vertical_speed_profile_rmse_2d_vs_3d_ms": [
      0.1518,
      0.1538
    ],
    "vertical_speed_rmse_reduction_pct": -1.36,
    "residual_profile_rmse_2d_vs_3d_ms": [
      0.0882,
      0.1184
    ],
    "offshore_buoys_live_stdmet": {
      "farallones_46026": {
        "n_obs": 316,
        "mean_sst_c": 17.75,
        "mean_air_c": 12.9,
        "mean_wind_ms": 4.24
      },
      "columbia_bar_46029": {
        "n_obs": 371,
        "mean_sst_c": 13.07,
        "mean_air_c": 11.74,
        "mean_wind_ms": 6.82
      }
    },
    "offshore_0_to_50m_ekman_thermocline_layers": {
      "depth_0m": {
        "ekman_speed_ms": 0.0121,
        "veering_angle_right_of_wind_deg": 45.0,
        "modeled_subsurface_temp_c": 17.43
      },
      "depth_10m": {
        "ekman_speed_ms": 0.0082,
        "veering_angle_right_of_wind_deg": 67.1,
        "modeled_subsurface_temp_c": 16.44
      },
      "depth_25m": {
        "ekman_speed_ms": 0.0046,
        "veering_angle_right_of_wind_deg": 100.2,
        "modeled_subsurface_temp_c": 12.26
      },
      "depth_50m": {
        "ekman_speed_ms": 0.0018,
        "veering_angle_right_of_wind_deg": 155.3,
        "modeled_subsurface_temp_c": 9.4
      }
    }
  },
  "suite_c31b_outer_shelf_hfradar_blend": {
    "c24_tidal_dipole_only": {
      "inner_bight_1p5_8p5km_obs_vs_mod_ms": [
        0.546,
        0.518
      ],
      "outer_bight_10_22km_obs_vs_mod_ms": [
        0.446,
        0.156
      ],
      "offshore_attenuation_ratio_obs_vs_mod": [
        0.817,
        0.301
      ],
      "two_ring_speed_rmse_ms": 0.2058
    },
    "c31_dipole_plus_shelf_current_blend": {
      "inner_bight_1p5_8p5km_obs_vs_mod_ms": [
        0.546,
        0.526
      ],
      "outer_bight_10_22km_obs_vs_mod_ms": [
        0.446,
        0.378
      ],
      "offshore_attenuation_ratio_obs_vs_mod": [
        0.817,
        0.719
      ],
      "two_ring_speed_rmse_ms": 0.0499
    },
    "outer_bight_rmse_reduction_pct": 75.75
  },
  "suite_c31c_backward_adjoint_source_attribution": {
    "wall_s": 1.12,
    "n_blind_scenarios": 12,
    "total_adjoint_trajectories": 12000,
    "naive_2d_backtrace_top1_accuracy_pct": 41.67,
    "c31_3d_sheared_shelf_backtrace_top1_accuracy_pct": 41.67,
    "mean_posterior_prob_on_true_source": 0.4352
  }
}
```
