# Does weather at the boundary affect salt inland?

A small stage change propagated into conductivity forecasts. The mean station-start error fell **0.83%** over the full network and **1.29%** among the eight held-out sites. The improvement survived different weighting choices, but individual starts and stations sometimes worsened.

## What changed

We repeated each of the [six paired Delta runs](../delta_pressure_network_20261231/README.md) from the original hydraulic and conductivity state. Only the incoming tide forecast changed. The direct treatment uses pressure from one initialized ECMWF IFS weather run supplied through [Open-Meteo](https://open-meteo.com/en/docs/single-runs-api). The unmodified tide recipe is the control. Earlier observations and upstream concentrations remain identical. Neither treatment re-assimilates observations after issue.

Each reproduced water trajectory matched the earlier full digest. The transport driver advances its state in place, so each run received its own verified copy. The experiment captured all 43 forecast trajectories at quarter-hour spacing and [sealed their identities](ec-lock.json) before opening the existing verification arrays. These are conditional replays of known historical periods. The held gauges were excluded from the original state analysis. This distinction does not turn a historical replay into an operational forecast.

Conductivity is reported in µS/cm. Each comparison requires at least 24 readings and coverage of 80% of distinct hours after issue. The six windows span 336 hours except the November 19 window, which ends after 332 hours. All counts use common clocks.

| Cohort | Qualified pairs | Matched readings | Original RMS | Pressure RMS | Improved pairs |
|---|---:|---:|---:|---:|---:|
| Eight excluded gauges | 48 of 48 | 59,814 | 842.21 | 831.34 | 34 |
| Remaining gauges | 182 of 210 | 233,723 | 343.40 | 341.59 | 98 |
| All | 230 of 258 | 293,537 | 447.50 | 443.80 | 132 |

Forty-two stations have at least one supported start. Averaging starts within stations first gave 431.78 → 428.24 µS/cm. Averaging stations within each issue first gave 462.36 → 459.30 µS/cm. The pooled pair mean of errors after subtracting the local bias fell from 326.19 to 321.68 µS/cm.

## What got worse?

Seven of eight held-out sites improved when averaged over the six starts. Antioch improved 2.84%, Emmaton 2.36%, Collinsville 2.14% and Bacon Island 1.50%. Port Chicago worsened by 0.21%. In the entire panel, 15 pairs improved by more than 5% and nine worsened by more than 5%. No gauge lost by that much twice. The two held-out losses above 5% were Bacon Island on October 3 and Port Chicago on November 19.

Mean conductivity error increased 0.74% in August and 1.23% on November 19, despite the latter's stage improvement. The local salt pathway still matters. Raw differences by station and launch appear in [the paired rows](conductivity.csv). See [the complete summary](quality.json) for both weighting checks and unsupported starts.

## Water and material accounting

Both arms began with identical conductivity-volume inventory. Across 12 continuations the largest normalized discrepancy was below 4.65 × 10⁻⁸ of inventory and 1.58 × 10⁻⁹ of throughput. The end inventory changed from −2.69% to +3.16% relative to the control across the cases. Inputs and withdrawals can change as the water changes, even with identical source concentrations. Multiplying conductivity by water volume gives the transport bookkeeping quantity. It does not establish kilograms of dissolved salt.

The pressure trial has no common-forcing DSM2 comparison. This is a downstream sensitivity and conservation test. Retain the original production calculation while the [separately sealed future issue](../delta_pressure_lock_20261231/README.md) matures.

## Reproduction

Run in the earlier registered historical environment. Keep the private observation files out of the initial calculation.

1. `python ec_replay.py CASE STORE INPUTS WEATHER NETWORK WORK` regenerates the two exact earlier hydraulic states for one case. Repeat for `aug19 sep03 oct03 oct18 nov02 nov19`. NETWORK holds the pressure-network run receipts. WEATHER holds the archived single-cycle forecasts.
2. Use `seal` in the CASE position to register all six private paired traces together. Only proceed when hashes match the original issue records.
3. `python ec_score.py INPUTS WORK RESULTS` reads the original truth arrays only after the concentration seal. Compare the source digests, paired rows, conservation budgets and coverage.
