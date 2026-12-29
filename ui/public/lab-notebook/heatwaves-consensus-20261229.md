# How much launch weather should escape to the next fortnight?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-consensus-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

The median of three forecasts cut summer error by 7.15% and passed both summer calendars. It failed two spring panels.

## Question

Replacing old water with an evolving air reference reduced seasonal average errors but hurt a short 2023 spring and one 2026 late lead. Differences between archived forecasts could identify uncertain air changes.

## Method

Keep the transition equation. Reject unsupported extra change with these preselected rules. Compare the same-sign smaller change from two successive forecasts, the median of the last three same-target changes, and a scale equal to absolute mean divided by root mean square of the same three changes. Each forecast starts from its own launch-air departure. Use the latest water departure and the appropriate lead from each forecast. Require all contributing vintages, use no extra heat input if unavailable, and never use later forecast cycles. Apply the common three-day smoother before combining. The original smoothed forecast remains intact before adding the correction.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

All three variants passed all six comparisons on the full and additional summer starts. The median cut pooled RMSE from 0.890 to 0.826°C, compared with 1.308°C holding the latest reading.

Spring error fell 4.36% overall, while 2023 worsened from 0.626 to 0.642°C in the interior and 0.785 to 0.795°C at the river gauges. The cooling block rose from 0.954 to 0.975°C.

## Physics

Forecast agreement can reduce a single cycle's timing error. Related air forecasts can still miss the same weather.

## Prediction

This is a summer research gain with adverse results in spring and a cold spell.

## Decision

Retain for comparisons with uncertainty and thermal duration. No replacement.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-consensus-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-consensus-20261229.json)
