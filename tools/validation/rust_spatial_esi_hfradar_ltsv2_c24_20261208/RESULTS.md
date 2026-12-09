# Campaign C24: Compiled Rust Spatial-Grid ESI Plumes, Live IOOS HF-Radar & Rust LTS v2

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C24_CompiledRust_SpatialESI_WestCoastHFRadar_and_RustLTSv2_20261208",
  "elapsed_wall_s": 8.92,
  "suite_c24a_rust_spatial_esi_plume_and_hfradar": {
    "n_shoreline_esi_segments": 2053,
    "python_c20_wall_s": 1335.04,
    "compiled_rust_250m_grid_wall_s": 5.3935,
    "speedup_vs_python_c20_x": 247.5,
    "total_parcel_steps": 60242067,
    "throughput_million_parcel_steps_per_s": 11.17,
    "ioos_westcoast_hfradar_validation": {
      "dataset": "ucsdHfrW2_2km",
      "n_valid_vectors": 63,
      "inner_bight_1p5_to_8p5km_mean_speed_obs_vs_mod_ms": [
        0.546,
        0.581
      ],
      "outer_bight_10_to_22km_mean_speed_obs_vs_mod_ms": [
        0.446,
        0.182
      ],
      "offshore_jet_attenuation_ratio_obs_vs_mod": [
        0.816,
        0.314
      ],
      "inner_peak_ebb_westward_hfradar_p95_ms": 0.31
    },
    "arms": {
      "arm1_idealized_straight_wall_3d": {
        "rust_kernel_wall_s": 2.2954,
        "by_buoyancy_class": {
          "surface_oil_3pct_windage": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 0.0,
            "open_ocean_retained_pct": 100.0,
            "dispersion_spread_km": 0.13
          },
          "microplastics_1pct_windage": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 4.28,
            "open_ocean_retained_pct": 95.72,
            "dispersion_spread_km": 3.32
          },
          "neutral_water": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 0.68,
            "open_ocean_retained_pct": 99.32,
            "dispersion_spread_km": 3.34
          },
          "sinking_larvae_sediment": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 41.49,
            "open_ocean_retained_pct": 58.51,
            "dispersion_spread_km": 3.39
          }
        },
        "esi_4tier_beaching": {
          "ESI_3_4_Sandy_Beaches": 2323
        }
      },
      "arm2_real_esi_2053seg_2d_depthavg": {
        "rust_kernel_wall_s": 0.8985,
        "by_buoyancy_class": {
          "surface_oil_3pct_windage": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 100.0,
            "open_ocean_retained_pct": 0.0,
            "dispersion_spread_km": 1.0
          },
          "microplastics_1pct_windage": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 4.86,
            "open_ocean_retained_pct": 95.14,
            "dispersion_spread_km": 1.0
          },
          "neutral_water": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 0.0,
            "open_ocean_retained_pct": 100.0,
            "dispersion_spread_km": 1.19
          },
          "sinking_larvae_sediment": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 0.0,
            "open_ocean_retained_pct": 100.0,
            "dispersion_spread_km": 1.2
          }
        },
        "esi_4tier_beaching": {
          "ESI_3_4_Sandy_Beaches": 5001,
          "ESI_5_7_Gravel_Riprap": 243
        }
      },
      "arm3_real_esi_2053seg_3d_sheared": {
        "rust_kernel_wall_s": 2.1997,
        "by_buoyancy_class": {
          "surface_oil_3pct_windage": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 0.0,
            "open_ocean_retained_pct": 100.0,
            "dispersion_spread_km": 0.13
          },
          "microplastics_1pct_windage": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 7.1,
            "open_ocean_retained_pct": 92.9,
            "dispersion_spread_km": 3.46
          },
          "neutral_water": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 2.0,
            "open_ocean_retained_pct": 98.0,
            "dispersion_spread_km": 3.37
          },
          "sinking_larvae_sediment": {
            "flood_bay_return_pct": 0.0,
            "coastal_beached_pct": 58.03,
            "open_ocean_retained_pct": 41.97,
            "dispersion_spread_km": 2.83
          }
        },
        "esi_4tier_beaching": {
          "ESI_1_2_Exposed_Rocky_Headlands": 22,
          "ESI_3_4_Sandy_Beaches": 3253,
          "ESI_5_7_Gravel_Riprap": 82
        }
      }
    }
  },
  "suite_c24b_compiled_rust_berger_colella_lts_v2": {
    "M_4": {
      "n_total_cells": 504,
      "n_coarse_cells": 480,
      "n_fine_cells": 24,
      "rust_global_fine_wall_s": 0.21958,
      "rust_berger_colella_lts_v2_wall_s": 0.06463,
      "true_rust_wall_speedup_x": 3.4,
      "water_mass_rel_drift": 5.522e-16,
      "salt_mass_rel_drift": 1.113e-15,
      "stage_rmse_vs_global_fine_m": 1.056742,
      "salinity_rmse_vs_global_fine_psu": 0.230999
    },
    "M_8": {
      "n_total_cells": 504,
      "n_coarse_cells": 480,
      "n_fine_cells": 24,
      "rust_global_fine_wall_s": 0.2189,
      "rust_berger_colella_lts_v2_wall_s": 0.03715,
      "true_rust_wall_speedup_x": 5.89,
      "water_mass_rel_drift": 3.635e-16,
      "salt_mass_rel_drift": 1.484e-15,
      "stage_rmse_vs_global_fine_m": 1.915764,
      "salinity_rmse_vs_global_fine_psu": 0.495129
    },
    "M_16": {
      "n_total_cells": 504,
      "n_coarse_cells": 480,
      "n_fine_cells": 24,
      "rust_global_fine_wall_s": 0.21979,
      "rust_berger_colella_lts_v2_wall_s": 0.02498,
      "true_rust_wall_speedup_x": 8.8,
      "water_mass_rel_drift": NaN,
      "salt_mass_rel_drift": NaN,
      "stage_rmse_vs_global_fine_m": NaN,
      "salinity_rmse_vs_global_fine_psu": NaN
    }
  }
}
```
