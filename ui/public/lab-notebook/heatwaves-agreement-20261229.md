# Can a second air forecast identify a lasting change without admitting erratic weather?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-agreement-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Two forecasts agreeing on an air change protected more summer panels but missed several in spring.

## Question

Two earlier forecasts for the same valid time can support a change of heat input even when a single long forecast is noisy.

## Method

Use current and previous archived air departures for the same targets, after subtracting each forecast's own issue-day departure propagated with the historical lag-one air correlation. Add recovered heat with the same weight as heatwaves-innovation. Test three consensuses, first the common sign and smaller magnitude, second the average, third the average multiplied by the absolute sum divided by the sum of absolute values, zero if both vanish. No additional forcing for day 14 or when the preceding issue is unavailable. Retain the original smoothed forecast on all dates and add only this agreed change. Compare the earlier annual and episode panels.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Taking the smaller agreeing air change cut summer error by 3.63%. The mean and agreement-weighted mean cut it by 4.35% and 4.32%.

Five of six summer and four of six spring panels passed with the smaller agreed change.

## Physics

Two cycles can distinguish a repeated signal from a single transient forecast, but their errors are correlated.

## Prediction

The repeated signal helped overall, without consistent protection across periods.

## Decision

Keep as a diagnostic and test a transition from current air toward measured water.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-agreement-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-agreement-20261229.json)
