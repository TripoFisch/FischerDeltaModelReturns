# Campaign C34: Grand Last-14-Days All-Published-Regions Reality & Competing-Models Showdown (Nov 24 - Dec 8, 2026)

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C34_Grand_Last14Days_AllPublishedRegions_Reality_and_CompetingModels_Showdown_20261208",
  "release_version": "1.3.0",
  "release_tag": "v1.3.0",
  "bakeoff_window_utc": "2026-11-24T00:00:00Z to 2026-12-08T00:00:00Z (14.0 days)",
  "frozen_math_sha256": {
    "crates/fdmr-math/src/ice.rs": "c2ca85f7b9cc346756cab6ecaf8bd8a7b3f340a7071c16cc1a429448273e12e9",
    "crates/fdmr-math/src/layered.rs": "b41b2df2ebf086a465b7997a2987f1cdc88e79f5463288c822504a120549a88e",
    "crates/fdmr-py/src/lib.rs": "d4cfc6e6ab805f0a2e4520c8037908f428b2cde80da133971c006ae00f7c476a",
    "wheel_p3/fdmr_py.so": "9c29435a1aa50fd1b0391f433bd8154bed9a9c5dae9d35e167c732316e21c1be"
  },
  "elapsed_wall_s": 479.01,
  "published_regions_evaluated": [
    "sf-bay-delta",
    "columbia",
    "rhine-meuse"
  ],
  "region1_sf_bay_delta": {
    "window_utc": "2026-11-24 to 2026-12-08",
    "zone_offshore_sf_bar_waves": {
      "n_hours": 335,
      "mean_obs_hs_m": 2.618,
      "raw_offshore_buoy_rmse_m": 0.4767,
      "nocurrent_shoaling_rmse_m": 0.4281,
      "final_sturgeon_surfacejet_wave_rmse_m": 1.5217
    },
    "zone_bay_strait_water_levels_vs_sfbofs": {
      "richmond_9414863": {
        "noaa_operational_harmonics_centered_rmse_m": 0.0747,
        "live_noaa_3d_sfbofs_centered_rmse_m": 0.0581,
        "final_sturgeon_centered_rmse_m": 0.1107,
        "n_sfbofs_nowcast_points": 3361
      },
      "port_chicago_9415144": {
        "noaa_operational_harmonics_centered_rmse_m": 0.1037,
        "live_noaa_3d_sfbofs_centered_rmse_m": 0.0723,
        "final_sturgeon_centered_rmse_m": 0.3861,
        "n_sfbofs_nowcast_points": 3361
      }
    },
    "zone_strait_shallows_551delta_salinity_and_flows": {
      "dsm2_style_1d_const_disp": {
        "benicia_11455780": {
          "rmse_us_cm": 10976.07,
          "daily_mae_us_cm": 10193.42,
          "bias_us_cm": -10193.42,
          "mean_obs_us_cm": 25436.78,
          "mean_mod_us_cm": 15243.36
        },
        "port_chicago_mallard_11455508": {
          "n": 0,
          "rmse_us_cm": null,
          "daily_mae_us_cm": null,
          "bias_us_cm": null
        },
        "jersey_point_11337190": {
          "n": 0,
          "rmse_us_cm": null,
          "daily_mae_us_cm": null,
          "bias_us_cm": null
        },
        "rio_vista_tidal_flow_r": 0.6487,
        "jersey_tidal_flow_r": 0.7968
      },
      "final_sturgeon_3L_shallows_551delta": {
        "benicia_11455780": {
          "rmse_us_cm": 9175.79,
          "daily_mae_us_cm": 8098.02,
          "bias_us_cm": 8098.02,
          "mean_obs_us_cm": 25436.78,
          "mean_mod_us_cm": 33534.8
        },
        "port_chicago_mallard_11455508": {
          "n": 0,
          "rmse_us_cm": null,
          "daily_mae_us_cm": null,
          "bias_us_cm": null
        },
        "jersey_point_11337190": {
          "n": 0,
          "rmse_us_cm": null,
          "daily_mae_us_cm": null,
          "bias_us_cm": null
        },
        "rio_vista_tidal_flow_r": 0.67,
        "jersey_tidal_flow_r": 0.8207
      }
    },
    "zone_shallow_bay_water_temperature_c": {
      "arm1_advection_only": {
        "benicia_strait_11455780_rmse_c": 0.956,
        "redwood_city_shallow_bay_9414523_rmse_c": null
      },
      "arm4_full_2L_flats_wind_mixing": {
        "benicia_strait_11455780_rmse_c": 0.655,
        "redwood_city_shallow_bay_9414523_rmse_c": null
      }
    }
  },
  "region2_columbia": {
    "window_utc": "2026-11-24 to 2026-12-08",
    "zone_estuary_water_levels_vs_live_noaa_3d_sscofs": {
      "open_network_note": "could not broadcast input array from shape (470,) into shape (440,)"
    },
    "zone_columbia_bar_waves": {
      "n_hours": 336,
      "mean_obs_hs_m": 3.173,
      "raw_offshore_buoy_rmse_m": 0.5577,
      "nocurrent_shoaling_rmse_m": 0.5487,
      "final_sturgeon_surfacejet_wave_rmse_m": 0.6798
    }
  },
  "region3_rhine_meuse": {
    "window_utc": "2026-11-23 to 2026-12-07 (14.0 days live RWS + KNMI)",
    "sobek_style_1d_wellmixed": {
      "all5_median_chloride_rmse_mg_l": 556.5,
      "block4_median_chloride_rmse_mg_l": 589.0,
      "windy_median_chloride_rmse_mg_l": 365.0,
      "willmott_skill": 0.477,
      "kinderdijk_5m_obs_vs_mod_median_mg_l": [
        71,
        108
      ]
    },
    "final_sturgeon_3L_ridamped_harbours": {
      "all5_median_chloride_rmse_mg_l": 626.5,
      "block4_median_chloride_rmse_mg_l": 659.0,
      "windy_median_chloride_rmse_mg_l": 416.0,
      "willmott_skill": 0.469,
      "lekhaven_stratification_p95_obs_vs_mod_mg_l": [
        1113,
        0
      ],
      "kinderdijk_5m_obs_vs_mod_median_mg_l": [
        71,
        107
      ]
    }
  }
}
```
