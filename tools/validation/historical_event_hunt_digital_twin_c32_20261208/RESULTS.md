# Campaign C32: Blind Real-World Historical Event Hunt With 32-Core Twin

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C32_Blind_Historical_Event_Hunt_32Core_DigitalTwin_20261208",
  "elapsed_wall_s": 36.22,
  "event1_2021_false_river_drought_barrier": {
    "n_days_real_cdec": 72,
    "diagnosis_latency_s": 0.0697,
    "top_predicted_class": "H3_unmetered_ag_return_drain",
    "posterior_prob_barrier_closure": 0.0362,
    "blind_detected_closure_date": "2021-05-21",
    "documented_dwr_closure_window": "2021-06-03 to 2021-06-15",
    "onset_timing_error_days": 20,
    "bet_bac_combined_rmse_no_barrier_vs_detected_us_cm": [
      301.73,
      255.62
    ]
  },
  "event2_2024_yolo_fremont_weir_spill": {
    "n_days_real_usgs": 51,
    "blind_inferred_weir_crest_local_m": 10.017,
    "withheld_usgs_11453000_overtop_days": 30,
    "blind_twin_detected_overtop_days": 0,
    "first_overtop_date_true_vs_blind_twin": [
      "2024-02-05",
      null
    ],
    "blind_spill_hydrograph_pearson_r_vs_withheld_11453000": 0.6112
  },
  "event3_2024_winter_river_freezeup_jams": {
    "Yellowstone_Sidney_MT_06329500": {
      "n_days": 98,
      "nov_openwater_false_alarms": 0,
      "first_blind_freezeup_detection_date": "2023-12-30",
      "peak_inferred_effective_ice_thickness_m": 0.799,
      "open_water_rating_rmse_m": 0.6505,
      "blind_twin_ice_posterior_stage_rmse_m": 0.1172
    },
    "Aroostook_Washburn_ME_01017000": {
      "n_days": 98,
      "nov_openwater_false_alarms": 0,
      "first_blind_freezeup_detection_date": "2023-12-08",
      "peak_inferred_effective_ice_thickness_m": 0.883,
      "open_water_rating_rmse_m": 0.7207,
      "blind_twin_ice_posterior_stage_rmse_m": 0.148
    }
  }
}
```
