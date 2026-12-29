# Can a weather change move the water without double-counting the earlier air?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-innovation-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

The change from launch weather mattered more than retaining all the heat.

## Question

The water already contains heat from the air near issue. Heating it again by the same departure could amplify a persistent seasonal bias.

## Method

Retain the frozen smoothed prediction. Apply the missing part of the original half weight, one half times one minus water retention to the elapsed days, to weather innovations carried by the same water balance. Define innovations by subtracting (1) the issue-day air departure held constant, (2) that departure decayed once per day by the frozen 2021 to 2022 lag-one air correlation, and (3) that departure decayed by the station water retention instead. For each variant smooth the innovations from day six. Report both event blocks and all losses.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Subtracting the unchanging launch-air departure reduced summer RMSE by 5.88%. Using the older air persistence reduced it by 4.51%.

Using each gauge's water residence proxy improved summer RMSE by 6.09% and spring by 4.16%. Only four of six groups passed in each calendar.

## Physics

Weather over the water at launch overlaps with information in its starting temperature. Thermal retention does not identify water travel time.

## Prediction

Gains were larger than for pulse age alone. Individual panels still regressed.

## Decision

Retain the existing forecast. Test changes that both the current and preceding forecast support.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-innovation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-innovation-20261229.json)
