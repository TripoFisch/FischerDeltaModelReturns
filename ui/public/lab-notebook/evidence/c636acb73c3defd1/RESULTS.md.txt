# Campaign C35: Golden Gate Velocity-Dip Diagnostic & Multi-Time Backtrace

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C35_Strait_VelocityDip_HeadlandEddy_and_MultiTime_BackwardAttribution_20261208",
  "elapsed_wall_s": 1.33,
  "suite_c35a_strait_velocity_dip_and_headland_eddy": {
    "bins": {
      "bin_18_z_2.5m": {
        "obs_rms_ms": 0.921,
        "c31_log_rms_ms": 1.1071,
        "c35_dip_rms_ms": 0.9705,
        "obs_residual_ms": 0.044,
        "c31_baroclinic_only_res_ms": -0.1575,
        "c35_headland_eddy_baroclinic_res_ms": 0.0181
      },
      "bin_10_z_14.0m": {
        "obs_rms_ms": 0.947,
        "c31_log_rms_ms": 1.0441,
        "c35_dip_rms_ms": 0.9607,
        "obs_residual_ms": -0.0444,
        "c31_baroclinic_only_res_ms": -0.0825,
        "c35_headland_eddy_baroclinic_res_ms": -0.0511
      },
      "bin_3_z_26.0m": {
        "obs_rms_ms": 0.74,
        "c31_log_rms_ms": 0.9041,
        "c35_dip_rms_ms": 0.8528,
        "obs_residual_ms": 0.11,
        "c31_baroclinic_only_res_ms": 0.1074,
        "c35_headland_eddy_baroclinic_res_ms": 0.0381
      }
    },
    "speed_profile_rmse_2d_vs_c31_vs_c35_ms": [
      0.1518,
      0.1538,
      0.0715
    ],
    "speed_rmse_gain_vs_2d_pct": 52.86,
    "speed_rmse_gain_vs_c31_log_pct": 53.49,
    "residual_profile_rmse_2d_vs_c31_vs_c35_ms": [
      0.0882,
      0.1184,
      0.0443
    ],
    "residual_rmse_gain_vs_c31_pct": 62.6
  },
  "suite_c35b_multitime_arrival_sequence_backtrace": {
    "wall_s": 1.334,
    "n_blind_scenarios": 12,
    "total_adjoint_trajectories": 36000,
    "c31_single_12h_snapshot_top1_accuracy_pct": 50.0,
    "c35_multitime_sequence_top1_accuracy_pct": 50.0,
    "mean_posterior_prob_on_true_source": 0.546
  }
}
```
