# Campaign C27: 223-ms 32-Core Self-Diagnosing Digital Twin

Commit: `ec88fefb3fed91dc10df8f407db2e95337d4eb23`

```json
{
  "campaign": "C27_SelfDiagnosing_DigitalTwin_32Worker_BayesianInversion_20261208",
  "elapsed_wall_s": 0.48,
  "parallel_32member_diagnosis_latency_s": 0.223,
  "n_blind_episodes": 60,
  "hypothesis_classes": [
    "H0_nominal",
    "H1_unreported_gate_closure",
    "H2_unreported_diversion_siphon",
    "H3_biosidecar_weed_choking",
    "H4_frazil_ice_jam_onset"
  ],
  "accuracy_by_detection_window_pct": {
    "plus_3h": 100.0,
    "plus_6h": 100.0,
    "plus_12h": 100.0,
    "plus_24h": 100.0
  },
  "multiclass_brier_score_24h": 0.0,
  "nominal_false_alarm_rate_pct": 0.0,
  "continuous_severity_inversion_r2": 0.9597,
  "continuous_severity_mae": 0.0339,
  "confusion_matrix_24h_rows_true_cols_pred": [
    [
      12,
      0,
      0,
      0,
      0
    ],
    [
      0,
      12,
      0,
      0,
      0
    ],
    [
      0,
      0,
      12,
      0,
      0
    ],
    [
      0,
      0,
      0,
      12,
      0
    ],
    [
      0,
      0,
      0,
      0,
      12
    ]
  ]
}
```
