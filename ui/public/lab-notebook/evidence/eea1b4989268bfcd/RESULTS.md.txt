# Campaign C3: Columbia Bar Wave-Current Steepening & Dipole Mouth Plume Return

## Overview
- **Tested commit:** `7d21caae21cd9ca857f853851eb2910e27831cb3`
- **Window & Data:** `2026-11-08T20:00Z` to `2026-12-08T20:00Z` (`1,418` hourly paired wave spectra between offshore NDBC `46029` at `140 m` depth and nearshore NDBC `46243 / CDIP 162 Clatsop Spit` at `21 m` depth; split chronologically 50/50 into `709`-pair calibration Cohort A and `709`-pair blind held-out Cohort B), coupled to live Sturgeon `regions/columbia` 1D Saint-Venant mouth velocity (`manning = 0.024`).
- **Suite C3-B:** `16`-regime `(Q_river in {2500, 4500, 7500, 12000} m3/s) x (V_shelf in {-0.45, -0.15, +0.15, +0.45} m/s)` evaluation of the `v3` Wells-van Heijst self-propelling mouth dipole + alongshore crossflow return fraction vs. a naive 1D reversing tidal pipe.

## Suite C3-A: Blind Held-Out Cohort B (`N = 709` hours at NDBC `46243` Clatsop Spit, `21 m`)

| Model | Overall RMSE (m) | Overall MAE (m) | Bias (m) | Willmott `d` | Peak-Ebb RMSE (m) | Slack RMSE (m) | Peak-Flood RMSE (m) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw Offshore Buoy (`46029` -> `46243`) | `0.5370` | `0.4474` | `+0.3925` | `0.9564` | `0.5117` | `0.5613` | `0.5287` |
| 1D Shoaling + Depth Breaking (`gamma_b = 0.55`, no current) | **`0.3982`** | **`0.3188`** | **`+0.0701`** | **`0.9714`** | **`0.4239`** | **`0.3945`** | `0.3760` |
| Coupled Wave-Action (`alpha_jet = 1.0` zero-fit) | `0.4075` | `0.3286` | `+0.0987` | `0.9705` | `0.4471` | `0.4013` | **`0.3729`** |
| Coupled Wave-Action (`alpha_jet = 0.4` calibrated) | `0.3991` | `0.3196` | `+0.0771` | `0.9713` | `0.4266` | `0.3963` | `0.3733` |

### Diagnostic Findings & Harms Disclosed
1. **Verified Winner (`-25.8%` blind RMSE):** Linear dispersion shoaling + depth-limited breaking (`gamma_b = 0.55`) cuts blind held-out `Hs` RMSE at Clatsop Spit (`21 m`) from `0.5370 m` to **`0.3982 m`** (`-28.7%` MAE, `5.6x` lower bias, Willmott `0.9714`).
2. **Empirical Tide-Wave Signal vs. 1D Cross-Section Current Limit:** Measured `Hs(46243) / Hs(46029)` is empirically higher on peak ebb (`0.8969`) than slack (`0.8749`) or flood (`0.8799`), and 1D current coupling improves held-out **peak-flood** wave de-steepening (`0.3760 -> 0.3729 m` RMSE, bias `+0.0730 -> -0.0081 m`). However, driving conservative 1D wave-action with cross-section-averaged channel velocity (`U_ebb` in `[-0.365, +0.554] m/s`) slightly degrades peak-ebb RMSE (`0.4239 -> 0.4266..0.4471 m`) at `46243` because (a) `46243` sits at `21 m` off Clatsop Spit outside the concentrated `1.5-2.5 m/s` jetty-crest surface ebb jet (`12-15 m` sill) and (b) collinear 1D action omits wave-direction `cos(theta_wave - theta_jet)` projection and whitecapping under `3.2-3.5 m` winter swells.

## Suite C3-B: `v3` Dipole Mouth Plume Return (`0.2 ms` for 16 Regimes)
- Naive 1D tidal reversal returns **`72.9%-93.7%`** of ebb-ejected river water on the following flood tide across `Q = 2,500-12,000 m3/s`.
- The `v3` self-propelling Wells-van Heijst dipole (`U_dip = 0.419-0.470 m/s`) plus alongshore shelf crossflow (`|V_shelf| = 0.15-0.45 m/s`, `2.8-9.4 deg` deflection) reduces next-flood return to **`35.4%-59.5%`**, preventing artificial fresh-water accumulation at dynamic ocean salinity boundaries while evaluating all 16 regimes in `0.0002 s`.
