# Do persistent water and air giving the same signal justify less mean reversion?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-reconcile-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Air-supported backgrounds improved all six spring averages but missed lead and station checks.

## Question

Historical water can retain a background anomaly while a new air mass is already replacing it. Let future air support determine how long a sustained departure is plausible.

## Method

Use the same three-vintage median transition and local background as heatwaves-climate, updating the additional water and seasonal persistence terms recursively each lead. Limit the anomaly to common signed magnitude with the three-day smoothed forecast-air anomaly, with its implied equilibrium-water departure, or with the median air departure through each lead. Preserve subday memory by evolving daily states from zero and interpolating, including the age of the last sample. Keep zero on disagreement. No future water or observed air measurements.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Limiting the sustained anomaly by forecast air reduced summer RMSE by 5.39%. Using the implied equilibrium temperature cut it by 5.59%. The median air alternative cut it by 4.41%.

Each variant met four of six full and additional summer comparisons and four of six spring comparisons.

## Physics

Water responds to a persistent heat imbalance. A shared anomaly does not establish the river's inflow temperature.

## Prediction

These simpler persistence tests failed despite lower average spring errors.

## Decision

Do not adopt a permanent thermal offset.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-reconcile-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-reconcile-20261229.json)
