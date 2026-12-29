# Can historical forecast disagreements guide the background heat correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-delta-memory-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

None of the three history-based alternatives restored Delta temperature skill.

## Question

A variability weight alone may confuse a stable reach with a brief atmospheric lull. The two controls' historical errors can distinguish a persistent anomaly from a seasonal transition.

## Method

At each earlier Delta launch, use the local and harmonic seasonal water forecasts generated from preceding measured daily departures only. Use the prior seasonal-memory coefficients without short-period corrections for this comparison. Estimate the relative squared errors of a daily hold and the seasonal projection after one, three or seven elapsed days. Require five valid earlier pairs within the last 14 days, including water available through launch. Restore the seasonal correction only in proportion to the relative support for the daily hold. Keep the existing three-cycle median forecast when unsupported. Do not borrow gauge receipt times or future days.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change. Additionally report the same checks against the previously tested three-cycle median and against holding still. Keep the full primary comparisons and the available day-14 and cold starts. No post-selection or fresh independent claim.

## Results

Using the prior day's forecast disagreements increased summer RMSE 12.54% against the median weather response. Three and seven days gave 12.81% and 13.88% increases.

At the two selected event blocks the pooled error fell 2.86% to 4.85%. The broader comparison across 66,672 July–November station-days governs.

## Physics

A recent thermal hold can help during an episode while hurting the more frequent changes in water temperature.

## Prediction

The event improvement did not persist on the wider calendar.

## Decision

Do not transfer this weighting to the Delta.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_upper.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-source-delta-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-source-delta-memory-20261229.json)
