# Campaign C28: Golden Gate -> Shallows -> Carquinez 3L -> 18-Branch Delta

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C28_GoldenGate_SanPablo_Carquinez3L_FullDeltaPrism_Coupled_20261208",
  "elapsed_wall_s": 252.49,
  "surveyed_flooded_island_areas_m2": {
    "franks_tract": 13590000.0,
    "clifton_court": 8900000.0,
    "mildred": 4050000.0,
    "little_franks_tract": 1350000.0
  },
  "windows": {
    "winA_oct2024": {
      "arm1_1d_gg_to_551delta_const_disp": {
        "mean_anderson_iters": 2.894,
        "port_chicago_stage_centered_rmse_m": 0.3628,
        "tidal_prism_flow_verification": {
          "rio_vista_11455420": {
            "obs_tidal_q_std_m3s": 86.0,
            "mod_tidal_q_std_m3s": 3018.8,
            "prism_capture_ratio": 35.108,
            "pearson_r": 0.045
          },
          "jersey_point_11337190": {
            "obs_tidal_q_std_m3s": 106.7,
            "mod_tidal_q_std_m3s": 2396.0,
            "prism_capture_ratio": 22.464,
            "pearson_r": 0.0118
          }
        },
        "blind_benicia_11455780": {
          "rmse_us_cm": 18169.62,
          "daily_mae_us_cm": 17435.72,
          "bias_us_cm": -17435.72,
          "mean_obs_us_cm": 25066.78,
          "mean_mod_us_cm": 7631.06
        },
        "blind_port_chicago_mallard_11455508": {
          "rmse_us_cm": 5186.73,
          "daily_mae_us_cm": 4107.71,
          "bias_us_cm": -3743.35,
          "mean_obs_us_cm": 7158.42,
          "mean_mod_us_cm": 3415.07
        },
        "blind_jersey_point_11337190": {
          "rmse_us_cm": 341.47,
          "daily_mae_us_cm": 244.92,
          "bias_us_cm": 244.92,
          "mean_obs_us_cm": 566.42,
          "mean_mod_us_cm": 811.34
        },
        "three_station_mean_rmse_us_cm": 7899.27
      },
      "arm2_c28_3L_gg_sanpablo_carquinez_551delta": {
        "mean_anderson_iters": 2.968,
        "port_chicago_stage_centered_rmse_m": 0.3431,
        "tidal_prism_flow_verification": {
          "rio_vista_11455420": {
            "obs_tidal_q_std_m3s": 86.0,
            "mod_tidal_q_std_m3s": 3290.8,
            "prism_capture_ratio": 38.271,
            "pearson_r": 0.0402
          },
          "jersey_point_11337190": {
            "obs_tidal_q_std_m3s": 106.7,
            "mod_tidal_q_std_m3s": 2617.1,
            "prism_capture_ratio": 24.536,
            "pearson_r": 0.0105
          }
        },
        "blind_benicia_11455780": {
          "rmse_us_cm": 9393.11,
          "daily_mae_us_cm": 7061.67,
          "bias_us_cm": 6235.81,
          "mean_obs_us_cm": 25066.78,
          "mean_mod_us_cm": 31302.59
        },
        "blind_port_chicago_mallard_11455508": {
          "rmse_us_cm": 18300.54,
          "daily_mae_us_cm": 17614.43,
          "bias_us_cm": 17614.43,
          "mean_obs_us_cm": 7158.42,
          "mean_mod_us_cm": 24772.85
        },
        "blind_jersey_point_11337190": {
          "rmse_us_cm": 13941.81,
          "daily_mae_us_cm": 12322.33,
          "bias_us_cm": 12322.33,
          "mean_obs_us_cm": 566.42,
          "mean_mod_us_cm": 12888.75
        },
        "three_station_mean_rmse_us_cm": 13878.49
      }
    },
    "winB_nov2024_storm": {
      "arm1_1d_gg_to_551delta_const_disp": {
        "mean_anderson_iters": 2.889,
        "port_chicago_stage_centered_rmse_m": 0.3903,
        "tidal_prism_flow_verification": {
          "rio_vista_11455420": {
            "obs_tidal_q_std_m3s": 462.4,
            "mod_tidal_q_std_m3s": 3071.1,
            "prism_capture_ratio": 6.642,
            "pearson_r": 0.1009
          },
          "jersey_point_11337190": {
            "obs_tidal_q_std_m3s": 59.4,
            "mod_tidal_q_std_m3s": 2442.8,
            "prism_capture_ratio": 41.102,
            "pearson_r": 0.0391
          }
        },
        "blind_benicia_11455780": {
          "rmse_us_cm": 12993.53,
          "daily_mae_us_cm": 11926.16,
          "bias_us_cm": -11926.16,
          "mean_obs_us_cm": 28240.74,
          "mean_mod_us_cm": 16314.58
        },
        "blind_port_chicago_mallard_11455508": {
          "rmse_us_cm": 4849.24,
          "daily_mae_us_cm": 3496.8,
          "bias_us_cm": -3238.04,
          "mean_obs_us_cm": 12070.38,
          "mean_mod_us_cm": 8832.34
        },
        "blind_jersey_point_11337190": {
          "rmse_us_cm": 1185.78,
          "daily_mae_us_cm": 745.89,
          "bias_us_cm": 73.3,
          "mean_obs_us_cm": 1575.25,
          "mean_mod_us_cm": 1648.55
        },
        "three_station_mean_rmse_us_cm": 6342.85
      },
      "arm2_c28_3L_gg_sanpablo_carquinez_551delta": {
        "mean_anderson_iters": 3.046,
        "port_chicago_stage_centered_rmse_m": 0.3877,
        "tidal_prism_flow_verification": {
          "rio_vista_11455420": {
            "obs_tidal_q_std_m3s": 462.4,
            "mod_tidal_q_std_m3s": 3420.7,
            "prism_capture_ratio": 7.398,
            "pearson_r": 0.0924
          },
          "jersey_point_11337190": {
            "obs_tidal_q_std_m3s": 59.4,
            "mod_tidal_q_std_m3s": 2810.5,
            "prism_capture_ratio": 47.289,
            "pearson_r": 0.0327
          }
        },
        "blind_benicia_11455780": {
          "rmse_us_cm": 5908.83,
          "daily_mae_us_cm": 3969.53,
          "bias_us_cm": 2968.45,
          "mean_obs_us_cm": 28240.74,
          "mean_mod_us_cm": 31209.19
        },
        "blind_port_chicago_mallard_11455508": {
          "rmse_us_cm": 8255.08,
          "daily_mae_us_cm": 6641.9,
          "bias_us_cm": 6620.25,
          "mean_obs_us_cm": 12070.38,
          "mean_mod_us_cm": 18690.63
        },
        "blind_jersey_point_11337190": {
          "rmse_us_cm": 2630.64,
          "daily_mae_us_cm": 1593.98,
          "bias_us_cm": 1400.4,
          "mean_obs_us_cm": 1575.25,
          "mean_mod_us_cm": 2975.65
        },
        "three_station_mean_rmse_us_cm": 5598.18
      }
    }
  }
}
```
