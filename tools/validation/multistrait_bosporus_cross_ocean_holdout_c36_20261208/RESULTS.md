# Campaign C36: 5-Strait Anti-Overtuning Holdout (Bosporus, Puget Sound, NY Narrows, Golden Gate)

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C36_MultiStrait_IstanbulBosporus_Puget_NYNarrows_ZeroMathRetune_Holdout_20261208",
  "elapsed_wall_s": 8.47,
  "suite_c36a_istanbul_bosporus_zero_tide_twosill_exchange": {
    "wall_s": 5.67,
    "tuning_parameters_changed_from_sf_rotterdam": 0,
    "published_field_benchmarks_jarosz2011_gregg2002": {
      "upper_southward_flow_obs_range_m3s": [
        16000.0,
        21500.0
      ],
      "lower_northward_undercurrent_obs_range_m3s": [
        8000.0,
        12000.0
      ],
      "interface_north_sill_obs_m": [
        -44.0,
        -36.0
      ],
      "interface_south_sill_obs_m": [
        -18.0,
        -12.0
      ],
      "hydraulic_control_composite_G2_threshold": 1.0
    },
    "nominal_two_layer_exchange": {
      "black_sea_setup_m": 0.33,
      "wind_north_ms": 0.0,
      "upper_southward_blacksea_flow_m3s": 44000.6,
      "lower_northward_mediterranean_undercurrent_m3s": 5900.6,
      "net_barotropic_southward_flow_m3s": 38100.0,
      "interface_depth_north_km28_m": -44.05,
      "interface_depth_narrows_km12_m": -33.31,
      "interface_depth_south_sill_km3_m": -25.26,
      "upper_salinity_north_to_south_psu": [
        17.8,
        17.83
      ],
      "lower_salinity_south_to_north_psu": [
        37.99,
        37.99
      ],
      "upper_speed_narrows_ms": 1.785,
      "lower_speed_south_sill_ms": 0.855,
      "composite_froude_G2_south_sill": 0.86,
      "composite_froude_G2_rumeli_narrows": 0.643
    },
    "lodos_southerly_storm_orkoz_response": {
      "black_sea_setup_m": 0.1,
      "wind_north_ms": 14.0,
      "upper_southward_blacksea_flow_m3s": 15608.9,
      "lower_northward_mediterranean_undercurrent_m3s": 14494.8,
      "net_barotropic_southward_flow_m3s": 1114.1,
      "interface_depth_north_km28_m": -43.16,
      "interface_depth_narrows_km12_m": -37.91,
      "interface_depth_south_sill_km3_m": -18.39,
      "upper_salinity_north_to_south_psu": [
        17.8,
        17.82
      ],
      "lower_salinity_south_to_north_psu": [
        38.0,
        38.0
      ],
      "upper_speed_narrows_ms": 0.563,
      "lower_speed_south_sill_ms": 0.834,
      "composite_froude_G2_south_sill": 0.392,
      "composite_froude_G2_rumeli_narrows": 0.159
    }
  },
  "suite_c36b_cross_ocean_ports_multistrait_holdout": {
    "straits": {
      "Golden_Gate_CA_SFB1201_TrainRef": {
        "aspect_ratio_H_over_W": 0.02,
        "computed_alpha_dip_from_env": 0.416,
        "bins_evaluated": [
          {
            "bin": 18,
            "depth_m": 2.5,
            "obs_rms_ms": 0.921
          },
          {
            "bin": 10,
            "depth_m": 14.0,
            "obs_rms_ms": 0.947
          },
          {
            "bin": 3,
            "depth_m": 26.0,
            "obs_rms_ms": 0.74
          }
        ],
        "rmse_2d_uniform_ms": 0.0921,
        "rmse_open_log_nodip_ms": 0.0424,
        "rmse_gg_overtuned_constant042_ms": 0.0446,
        "rmse_c36_aspect_ratio_env_law_ms": 0.0445
      },
      "Puget_Sound_Admiralty_WA_PUG1501_Blind": {
        "aspect_ratio_H_over_W": 0.0113,
        "computed_alpha_dip_from_env": 0.2539,
        "bins_evaluated": [
          {
            "bin": 6,
            "depth_m": 2.7,
            "obs_rms_ms": 0.9492
          },
          {
            "bin": 1,
            "depth_m": 7.6,
            "obs_rms_ms": 0.7378
          }
        ],
        "rmse_2d_uniform_ms": 0.1057,
        "rmse_open_log_nodip_ms": 0.1302,
        "rmse_gg_overtuned_constant042_ms": 0.1185,
        "rmse_c36_aspect_ratio_env_law_ms": 0.122
      },
      "New_York_Verrazzano_Narrows_NYH1905_Blind": {
        "aspect_ratio_H_over_W": 0.01273,
        "computed_alpha_dip_from_env": 0.2895,
        "bins_evaluated": [
          {
            "bin": 6,
            "depth_m": 4.3,
            "obs_rms_ms": 0.4802
          },
          {
            "bin": 1,
            "depth_m": 7.0,
            "obs_rms_ms": 0.3764
          }
        ],
        "rmse_2d_uniform_ms": 0.0519,
        "rmse_open_log_nodip_ms": 0.0585,
        "rmse_gg_overtuned_constant042_ms": 0.0577,
        "rmse_c36_aspect_ratio_env_law_ms": 0.0578
      }
    },
    "wide_mouth_chesapeake_asymptote_check": {
      "W_m": 16000.0,
      "H_m": 16.0,
      "computed_alpha_dip": 0.0145,
      "gg_hardcoded_surface_artificial_slowdown_pct": -11.4,
      "env_aspect_law_surface_slowdown_pct": -0.3
    }
  }
}
```
