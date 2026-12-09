# Campaign C25: Seamless Day 1-14 HEFS Inflow & Csanady Spin-Down Ensembles

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C25_Seamless_Day1to14_HEFS_Inflow_and_Csanady_SpinDown_Ensembles_20261208",
  "elapsed_wall_s": 39.9,
  "suite_c25a_columbia_4station_hefs_reliability": {
    "wall_s": 0.81,
    "stations": {
      "astoria_9439040": {
        "day1": {
          "noaa_harmonic_rmse_m": 0.1448,
          "c25_hefs_csanady_rmse_m": 0.0746,
          "c25_crps_m": 0.0523,
          "c25_cov90": 0.8681,
          "rmse_gain_vs_noaa_pct": 48.46
        },
        "day3": {
          "noaa_harmonic_rmse_m": 0.1628,
          "c25_hefs_csanady_rmse_m": 0.1592,
          "c25_crps_m": 0.1048,
          "c25_cov90": 0.7222,
          "rmse_gain_vs_noaa_pct": 2.2
        },
        "day7": {
          "noaa_harmonic_rmse_m": 0.1533,
          "c25_hefs_csanady_rmse_m": 0.1511,
          "c25_crps_m": 0.0971,
          "c25_cov90": 0.8056,
          "rmse_gain_vs_noaa_pct": 1.44
        },
        "day14": {
          "noaa_harmonic_rmse_m": 0.1725,
          "c25_hefs_csanady_rmse_m": 0.1403,
          "c25_crps_m": 0.0881,
          "c25_cov90": 0.8611,
          "rmse_gain_vs_noaa_pct": 18.67
        }
      },
      "wauna_9439099": {
        "day1": {
          "noaa_harmonic_rmse_m": 0.1772,
          "c25_hefs_csanady_rmse_m": 0.103,
          "c25_crps_m": 0.0633,
          "c25_cov90": 0.8819,
          "rmse_gain_vs_noaa_pct": 41.89
        },
        "day3": {
          "noaa_harmonic_rmse_m": 0.2038,
          "c25_hefs_csanady_rmse_m": 0.1935,
          "c25_crps_m": 0.1198,
          "c25_cov90": 0.7917,
          "rmse_gain_vs_noaa_pct": 5.02
        },
        "day7": {
          "noaa_harmonic_rmse_m": 0.2472,
          "c25_hefs_csanady_rmse_m": 0.2368,
          "c25_crps_m": 0.152,
          "c25_cov90": 0.7431,
          "rmse_gain_vs_noaa_pct": 4.18
        },
        "day14": {
          "noaa_harmonic_rmse_m": 0.2693,
          "c25_hefs_csanady_rmse_m": 0.1901,
          "c25_crps_m": 0.1239,
          "c25_cov90": 0.8333,
          "rmse_gain_vs_noaa_pct": 29.4
        }
      },
      "longview_9440422": {
        "day1": {
          "noaa_harmonic_rmse_m": 0.3475,
          "c25_hefs_csanady_rmse_m": 0.1223,
          "c25_crps_m": 0.0705,
          "c25_cov90": 0.9306,
          "rmse_gain_vs_noaa_pct": 64.81
        },
        "day3": {
          "noaa_harmonic_rmse_m": 0.3611,
          "c25_hefs_csanady_rmse_m": 0.2611,
          "c25_crps_m": 0.1792,
          "c25_cov90": 0.7431,
          "rmse_gain_vs_noaa_pct": 27.7
        },
        "day7": {
          "noaa_harmonic_rmse_m": 0.4148,
          "c25_hefs_csanady_rmse_m": 0.3271,
          "c25_crps_m": 0.2328,
          "c25_cov90": 0.5625,
          "rmse_gain_vs_noaa_pct": 21.14
        },
        "day14": {
          "noaa_harmonic_rmse_m": 0.5709,
          "c25_hefs_csanady_rmse_m": 0.4185,
          "c25_crps_m": 0.2816,
          "c25_cov90": 0.5486,
          "rmse_gain_vs_noaa_pct": 26.7
        }
      },
      "sthelens_9439201": {
        "day1": {
          "noaa_harmonic_rmse_m": 0.1781,
          "c25_hefs_csanady_rmse_m": 0.0973,
          "c25_crps_m": 0.0695,
          "c25_cov90": 0.9722,
          "rmse_gain_vs_noaa_pct": 45.38
        },
        "day3": {
          "noaa_harmonic_rmse_m": 0.2164,
          "c25_hefs_csanady_rmse_m": 0.2177,
          "c25_crps_m": 0.1375,
          "c25_cov90": 0.9444,
          "rmse_gain_vs_noaa_pct": -0.6
        },
        "day7": {
          "noaa_harmonic_rmse_m": 0.3483,
          "c25_hefs_csanady_rmse_m": 0.2689,
          "c25_crps_m": 0.1776,
          "c25_cov90": 0.9444,
          "rmse_gain_vs_noaa_pct": 22.8
        },
        "day14": {
          "noaa_harmonic_rmse_m": 0.4801,
          "c25_hefs_csanady_rmse_m": 0.2476,
          "c25_crps_m": 0.1624,
          "c25_cov90": 0.9861,
          "rmse_gain_vs_noaa_pct": 48.42
        }
      }
    }
  },
  "suite_c25b_sfdelta_seamless_day1_to_14": {
    "parallel_32worker_wall_s": 38.62,
    "total_wall_s": 39.08,
    "stations": {
      "port_chicago_mallard_11455508": {
        "day1": {
          "tidal_persistence_rmse_us_cm": 696.66,
          "unassimilated_2L_rmse_us_cm": 9747.25,
          "c25_ens_mean_rmse_us_cm": 4525.74,
          "c25_crps_us_cm": 3731.61,
          "c25_cov90": 0.0,
          "gain_vs_persistence_pct": -549.63,
          "gain_vs_unassimilated_pct": 53.57
        },
        "day3": {
          "tidal_persistence_rmse_us_cm": 952.58,
          "unassimilated_2L_rmse_us_cm": 10902.93,
          "c25_ens_mean_rmse_us_cm": 7788.12,
          "c25_crps_us_cm": 7170.32,
          "c25_cov90": 0.0,
          "gain_vs_persistence_pct": -717.58,
          "gain_vs_unassimilated_pct": 28.57
        },
        "day7": {
          "tidal_persistence_rmse_us_cm": 1946.59,
          "unassimilated_2L_rmse_us_cm": 14402.47,
          "c25_ens_mean_rmse_us_cm": 14253.18,
          "c25_crps_us_cm": 13565.48,
          "c25_cov90": 0.0,
          "gain_vs_persistence_pct": -632.21,
          "gain_vs_unassimilated_pct": 1.04
        },
        "day14": {
          "tidal_persistence_rmse_us_cm": 13587.45,
          "unassimilated_2L_rmse_us_cm": 860.89,
          "c25_ens_mean_rmse_us_cm": 975.19,
          "c25_crps_us_cm": 759.87,
          "c25_cov90": 0.0938,
          "gain_vs_persistence_pct": 92.82,
          "gain_vs_unassimilated_pct": -13.28
        },
        "all_14d": {
          "tidal_persistence_rmse_us_cm": 7478.27,
          "unassimilated_2L_rmse_us_cm": 9776.66,
          "c25_ens_mean_rmse_us_cm": 8657.25,
          "c25_crps_us_cm": 6859.76,
          "c25_cov90": 0.0283,
          "gain_vs_persistence_pct": -15.77,
          "gain_vs_unassimilated_pct": 11.45
        }
      },
      "jersey_point_11337190": {
        "day1": {
          "tidal_persistence_rmse_us_cm": 180.03,
          "unassimilated_2L_rmse_us_cm": 3463.56,
          "c25_ens_mean_rmse_us_cm": 1393.15,
          "c25_crps_us_cm": 803.6,
          "c25_cov90": 0.1042,
          "gain_vs_persistence_pct": -673.83,
          "gain_vs_unassimilated_pct": 59.78
        },
        "day3": {
          "tidal_persistence_rmse_us_cm": 272.85,
          "unassimilated_2L_rmse_us_cm": 2915.0,
          "c25_ens_mean_rmse_us_cm": 1104.23,
          "c25_crps_us_cm": 737.42,
          "c25_cov90": 0.1771,
          "gain_vs_persistence_pct": -304.7,
          "gain_vs_unassimilated_pct": 62.12
        },
        "day7": {
          "tidal_persistence_rmse_us_cm": 921.23,
          "unassimilated_2L_rmse_us_cm": 1059.06,
          "c25_ens_mean_rmse_us_cm": 1308.58,
          "c25_crps_us_cm": 896.12,
          "c25_cov90": 0.2604,
          "gain_vs_persistence_pct": -42.05,
          "gain_vs_unassimilated_pct": -23.56
        },
        "day14": {
          "tidal_persistence_rmse_us_cm": 1324.29,
          "unassimilated_2L_rmse_us_cm": 521.96,
          "c25_ens_mean_rmse_us_cm": 821.51,
          "c25_crps_us_cm": 764.18,
          "c25_cov90": 0.0,
          "gain_vs_persistence_pct": 37.97,
          "gain_vs_unassimilated_pct": -57.39
        },
        "all_14d": {
          "tidal_persistence_rmse_us_cm": 951.95,
          "unassimilated_2L_rmse_us_cm": 1778.41,
          "c25_ens_mean_rmse_us_cm": 1125.51,
          "c25_crps_us_cm": 791.96,
          "c25_cov90": 0.1443,
          "gain_vs_persistence_pct": -18.23,
          "gain_vs_unassimilated_pct": 36.71
        }
      }
    }
  }
}
```
