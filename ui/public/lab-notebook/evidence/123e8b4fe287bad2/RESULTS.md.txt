# Campaign C39: Adjacent Terrain & Land-Type Profiles vs Blind AI on Odd Floods

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C39_Adjacent_Terrain_LandProfiles_GorgeHillside_AmazonFlood_vs_BlindAI_20261208",
  "elapsed_wall_s": 389.68,
  "suite_c39a_deep_valley_hillside_boulder_conifer_climb": {
    "low_flow_3m_inbank": {
      "top_width_m": 102.7,
      "q_total_m3s": 802.5,
      "u_core_ms": 2.736,
      "u_edge_ms": 1.961,
      "core_to_edge_velocity_ratio": 1.4,
      "longitudinal_dispersion_kx_m2s": 10.4,
      "spill_tail_p95_to_p50_ratio": 1.02
    },
    "extreme_10m_smooth_canyon_extrapolation": {
      "top_width_m": 120.6,
      "q_total_m3s": 5981.8,
      "u_core_ms": 5.707,
      "u_edge_ms": 4.376,
      "core_to_edge_velocity_ratio": 1.3,
      "longitudinal_dispersion_kx_m2s": 124.4,
      "spill_tail_p95_to_p50_ratio": 1.06
    },
    "extreme_10m_hillside_boulder_conifer_profile": {
      "top_width_m": 121.4,
      "q_total_m3s": 4109.5,
      "u_core_ms": 4.161,
      "u_edge_ms": 1.211,
      "core_to_edge_velocity_ratio": 3.44,
      "longitudinal_dispersion_kx_m2s": 574.9,
      "spill_tail_p95_to_p50_ratio": 1.16
    },
    "top_width_growth_3m_to_10m_pct": 18.2,
    "dispersion_jump_vs_smooth_wall_x": 4.62,
    "core_slowdown_from_hillside_vortices_pct": 27.09
  },
  "suite_c39b_amazon_varzea_42km_jungle_flood_stage": {
    "low_water_14m": {
      "top_width_m": 3830.0,
      "q_total_m3s": 87401.4,
      "u_core_ms": 1.838,
      "u_edge_ms": 1.146,
      "core_to_edge_velocity_ratio": 1.6,
      "longitudinal_dispersion_kx_m2s": 2542.7,
      "spill_tail_p95_to_p50_ratio": 1.43
    },
    "flood_stage_24p5m_vertical_wall_error": {
      "top_width_m": 4302.5,
      "q_total_m3s": 229528.6,
      "u_core_ms": 2.641,
      "u_edge_ms": 1.664,
      "core_to_edge_velocity_ratio": 1.59,
      "longitudinal_dispersion_kx_m2s": 7777.3,
      "spill_tail_p95_to_p50_ratio": 1.63
    },
    "flood_stage_24p5m_varzea_flooded_jungle": {
      "top_width_m": 46032.5,
      "q_total_m3s": 205200.9,
      "u_core_ms": 2.437,
      "u_edge_ms": 0.102,
      "core_to_edge_velocity_ratio": 23.85,
      "longitudinal_dispersion_kx_m2s": 81490.6,
      "spill_tail_p95_to_p50_ratio": 6.45
    },
    "width_expansion_factor_x": 12.02,
    "wave_celerity_damping_vs_wall_pct": 91.64,
    "varzea_washload_silt_trapped_pct": 67.93,
    "falling_limb_hypoxic_mehg_amplification_x": 9.4
  },
  "suite_c39c_real_usgs_unseen_odd_flood_vs_blind_ai": {
    "n_total_real_usgs_days": 942,
    "n_inbank_train_days_lt_p75": 706,
    "n_unseen_odd_overbank_flood_days_ge_p90": 95,
    "inbank_train_rmse_blind_ai_vs_physics_m": [
      0.1438,
      0.1785
    ],
    "unseen_odd_flood_rmse_blind_ai_m": 2.0922,
    "unseen_odd_flood_rmse_physics_plus_landprofile_m": 1.3807,
    "odd_flood_error_reduction_vs_blind_ai_pct": 34.01,
    "worst_peak_hallucination_blind_ai_vs_physics_m": [
      5.795,
      1.847
    ]
  }
}
```
