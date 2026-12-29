# Can the response of a controlled release help the Delta remember unusually cold water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-delta-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

A thermal rule that helped below dams failed at the existing Delta thermometers.

## Question

The locked upper-river temperature rule improved on both holds in each comparison but the old Delta transfer still warmed the 2023 spring too quickly. Can the same adaptive weight help these downstream thermometers?

## Method

Return to the original heatwaves development calendars only. Use the upper-river weight equal to fourteen times mean squared daily changes divided by this plus squared mean seasonal departure over the preceding 14 days. On top of the original three-cycle median comparison, test damping the full daily mean change toward the measured launch mean, damping the seasonal change only, and returning the slow background anomaly removed by the original relaxation. Preserve the hourly shape using a uniform correction for the first two tests. Use only supported weather stations, applying no adjustment below ten valid days or seven measured differences. Evaluate with the same sites and years as before. No later upstream information is used.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change. Additionally report the same checks against the previously tested three-cycle median and against holding still. Keep the full primary comparisons and the available day-14 and cold starts. No post-selection or fresh independent claim.

## Results

Damping the whole temperature change increased summer error 20.48% against the three-cycle method. Damping only the seasonal increment raised error 14.02%.

The slower background correction increased summer RMSE 3.26% and spring RMSE 1.44%. No variant passed the full summer checks.

## Physics

Water movement and mixing in the Delta need not follow the temperature response of a controlled release.

## Prediction

The previous median forecast was a stronger reference. This attempted transfer produced a broad loss.

## Decision

Reject applying the three outlet rules to these Delta stations.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-delta-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-delta-20261229.json)
