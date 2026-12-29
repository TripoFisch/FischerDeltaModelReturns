# Can earlier weather errors warn of a later cooling miss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-vintage-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Correcting earlier weather drift helped the cold spell and sacrificed much of the warm-spell gain.

## Question

Late-summer cooling in 2026 remained difficult for the thermal response. Both the regional air forecast and the water transfer may be at fault.

## Method

At a given lead, subtract the contemporaneous proxy from an earlier forecast for the same air day. Use only complete pairs whose verification day ended strictly before issue, never a newly issued forecast for the target. Compare the median error over up to 14 completed target days, the mean, and the median shrunken toward zero by the median absolute deviation of the earlier errors scaled by 1.4826 divided by the square root of the number of days. Require four matched errors per lead. Subtract that estimated drift from each future air anomaly. Recompute both smooth and heatwaves-equilibrium transition with the unchanged launch air. No data outside these issue years.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

The mean adjustment with the air-to-water transition cut the 2026 cooling error from 0.954 to 0.814°C. The warm-period error barely moved from 1.237 to 1.231°C.

Correcting only the extended weather forecast increased summer RMSE by 0.35% to 0.71%. Shrinking the median adjustment in the transition reduced it by 6.29%, with five of six summer panels passing.

## Physics

Earlier errors can persist when weather regimes last. A previous bias can be misleading during a transition.

## Prediction

A strong cold-event gain does not carry across the whole calendar.

## Decision

Keep the drift estimate experimental. Do not switch it on only for the known cold event.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-vintage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-vintage-20261229.json)
