# Daily heat and hours of exposure

## Time and location

Robinson Riffle (FRA) is upstream of the Thermalito Afterbay return. The initial discharge estimate adds fish barrier (TFB) and hatchery (ORF) flow. The hatchery thermometer is a proxy for one upstream influence. The [previous geometry and field references](../bay_feather_energy_20261229/methods.md) explain the reach scales and the limits of Sentinel-2 water masks here. The assumed active areas are 0.175, 0.35 and 0.70 square kilometres. They are scenarios. The active water depth of 0.6 m in the storage experiment is also an assumption.

A dated GEFS forecast supplies three air temperatures for each day. That cycle began 20 hours before the launch. All product and index modification times are checked. The water archive uses the exact JSON observation times, comparing day ends at 08 UTC on the primary fixed clock. Require 18 valid hourly readings for each daily mean and a final reading within the last three slots at issue. Rebuild each launch with all later water removed. An alternative clock treats the timestamps as civil labels before the autumn change, withholds the hour that could come from later and leaves a gap at the repeat. An independent stress withholds every last hour. Reading delivery times are unknown.

## Predictions

The physical method adds to the starting water temperature the forecast change in air times a gain between zero and one. The gain is 1 − exp(−KA/CQ) with atmospheric conductance K of 20 W/m² per °C, area A, volumetric heat capacity C of 4.186 MJ/m³ per °C and flow Q in m³/s. The constant-flow sensitivity uses 600 cubic feet per second. An alternative exactly integrates a mixed volume at fixed discharge and records the daily average. A missing or nonpositive measured flow retains the previous daily mean.

Inlet and riffle trends use their three-day change times 1 − exp(−lead/3) for the coming days. Another path relaxes the most recent change in the riffle minus inlet temperature. The fitted seasonal inlet signal uses a quadratic through 2023 hatchery temperatures on the 96 start dates. Its last two weeks extrapolate. For radiation use the [earlier latitude calculation](../bay_feather_energy_20261229/energy_feather.py), multiplied by either 0.75 or 0.16 times the square root of the three-sample air range with 0.75 as a ceiling. Assume 90% absorption and divide the difference in W/m² by K to obtain an equivalent atmospheric change. Reverse this perturbation as a sign check.

Nonnegative least squares fits groups of input changes on 2023 alone. Penalize squared coefficients at 0.05 times sample size, without a constant term. Constrain individual weather and upstream coefficients to one and physical heat multipliers to two. These bounds make the response interpretable but impose no overall heat conservation on a regression.

## Forecast comparisons

The first four disjoint starts, August 3 and every two weeks through September 14, match the [earlier results](../bay_feather_energy_20261229/README.md). The late group begins September 28. Seven 14-day windows starting August 3 form a separate disjoint test. Exclude one of those windows at a time to check sensitivity. The equal-date result gives each observed day one vote after first averaging its individual squared errors. The main result counts each forecast opportunity at the matching lead and date.

Repeat the last complete daily profile about each predicted mean. If the last day is incomplete, use a flat temperature. Compare a flat profile, the mean of complete centred profiles from the previous week and that mean scaled by the ratio of projected and initial air ranges, adding 2°C to both and restricting the ratio to 0.5–2. The hourly hold control stays constant. Count means above 17.5°C, at least six hours above it, and a run of six consecutive warm hours within one day. Require all 24 target readings. The thermal screen measures exposure at the thermometer and cannot establish a biological effect. The ±0.3°C and ±5% scenarios explore sensitivity without asserting instrument tolerances.

Add each 2023 residual to forecasts at the same lead to estimate crossing probabilities. The Brier score is mean squared error against a zero or one crossing. The central 80% interval uses signed errors at the 10th and 90th percentiles. Its score is width plus ten times distance outside the interval. Lower scores are better. The development errors share many target dates with each other and come from the same year as the model fit. Their observed coverage in later years is the relevant test.
