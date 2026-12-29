# Does the arriving air warm water relative to its own starting temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-equilibrium-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Moving the launch reference from air toward water cut summer error by 7.04%.

## Question

Weather-only changes recovered skill in late summer but carried too much of the initial weather into the last day of some spring forecasts.

## Method

Apply the missing half-weight from heatwaves-innovation to the three-day smoothed forcing. Subtract an estimate of the forcing already in the water before heat exchange. Compare a fixed measured water anomaly with and without the equilibrium heat-loss factor (one minus retention divided by gain), a forcing that moves from the launch air to the launch water as the initial water departs, and a reference equal to the smoothed seasonal prediction's daily departure. Use the respective seasonal curves and the same initial water means, clocks and checks.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Holding the measured water departure fixed reduced summer RMSE 4.80%. Scaling it to equilibrium reduced it 5.44%. Using seasonal water forecasts reduced it 5.33%.

The transition method helped most on average but passed five of six summer and four of six spring panels. The cooling block worsened from 0.954 to 0.973°C.

## Physics

Starting air and water both carry thermal information. The rate at which they decorrelate remains uncertain.

## Prediction

A better annual average obscures excess heat retained during cooling.

## Decision

Test prior forecast agreement and measured heat tendencies before any model change.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-equilibrium-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-equilibrium-20261229.json)
