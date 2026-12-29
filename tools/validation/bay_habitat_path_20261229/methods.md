# How to read the temperature experiments

The [earlier spawning-season study](../bay_spawn_exposure_20261229/methods.md) documents the thermal context, species references, source codes and forecasters. These are historical forecasts evaluated on water measurements. The June and July exposure screens are research comparisons only. Thresholds do not certify safe conditions or identify an organism's tolerance.

## Paired stations and screens

The Sacramento stations run from Keswick (KWK) through Clear Creek (CCR), Balls Ferry (BSF), Bend Bridge (BND) and Red Bluff (RDB). The Feather records include Robinson Riffle (FRA) in the low-flow channel and FTA, FOW and Gridley (GRL) downstream. Only Bend and Gridley have the same-site flow pairs used here. Treat excess above 17.5°C or 20.5°C, or below 11°C, as a crossing. The seasonal 25th and 75th percentiles are 133.75 and 261.26 m³/s at Bend, 81.17 and 109.00 m³/s at Gridley. They use May 26 through July 31 days in 2021 and 2022. They are local seasonal comparisons and have no general biological meaning.

Each launch starts at 08 UTC. The daily values average the next 24 hours with at least 18 reported values. A full-duration count requires complete observations. Daily record end dates are at 08 UTC on the named date. The earlier JSON convention is fixed standard time. We reread all hourly records from the retained California series, verify identical days and flags and check the previous weather source timestamps and archived forecast matrices. The earlier experiments also considered an hour of clock uncertainty and tested removal of future measurements. Delivery time and possible later gauge revisions remain unknown.

The 0.3°C and 5% margins are hypothetical stresses. For the separate date-level audit a clear crossing also requires a complete unflagged day. Allowing one uncertain hour changes whether a day had at least six warm hours only at exactly five or six. We retain the original counts. Under the stricter check, Robinson Riffle still had 63 missed six-hour forecasts in 2024 and 107 in 2026. Multiple forecasts can refer to the same measured day.

## Forecast methods

Hold the last reading or the last daily mean as references. The earlier selected forecast is the branch blend with a daily harmonic cycle. The two test reaches use Keswick to Bend and FTA to Gridley. The temperature difference is a same-day estimate of net heating between stations. It includes possible mixing and flow operations. It is not a measurement of one identified water parcel.

Take the ratio of latest daily mean discharge to forecast discharge, bounded to 0.5–2.0. The inverse rule scales net heating by this ratio. The square-root rule reduces its sensitivity to represent increasing cross-section area with flow. The exchange rule assumes an exponential move toward equilibrium with one characteristic time at reference flow. Its multiplier is the fraction of equilibrium approached at the new transit time divided by that at the original one. These are deliberately simplified scenarios. A missing ratio or upstream forecast leaves the original temperature in place.

Scale the spread of hourly temperatures around each predicted daily mean by the square root of the same ratio. The range3 variant smooths the ratio over three trailing forecast days and uses one for earlier samples. Both combines this range with the exchange adjustment. Every hourly profile preserves the corresponding predicted daily mean. The joint comparisons also require both observed flow and temperature and all control flow predictions.

The [Gridley forecast study](../bay_gridley_boundary_20261229/methods.md) documents the separate NOAA GRIC1 discharge product. Use the May 26, June 9 and July 1 launches only. We verify source timestamps, totals, points and the full hourly lead range using the earlier decoder. There was no matching Gridley column in the chosen 2023 files. An outage in June 2026 removes the second date from the common temperature and flow mask. The earlier reference already knows water measurements through launch. This tests application-level coupling after NOAA's nominal issue, with no independent agency competition claim.

## Uncertainty

Preserve complete 2023 errors in temperature and log-discharge ratio over 14 days. Keep each pair together or deliberately shuffle flow pairings with a fixed seed. Other scenarios recenter prior errors, reflect their signs, restrict to the nearest half of historical launches or vary timing by two days about each unshifted forecast. The nearest launches use the initial daily temperature, last reading relative to the mean and projected trend. Timing shifts only predicted temperature. Repeated endpoint values prevent extrapolation beyond the available period.

The central 80% interval covers empirical percentiles 10–90. The interval score adds ten times distance outside to its width. The continuous ranked probability score averages the members' absolute errors and subtracts half their mean pairwise absolute difference. Brier scores average squared event-probability errors. A probability of at least 50% triggers an alert. Lower scores are preferable. Width alone says little about calibration. All these residual trajectories originate in one earlier season with overlapping starts.

