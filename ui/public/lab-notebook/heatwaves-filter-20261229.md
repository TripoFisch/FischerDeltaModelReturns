# Can a slow heat reservoir separate an active surface from delayed cooling?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-filter-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

A second thermal store lowered regional average error but did not protect individual gauges and leads.

## Question

A passive transient can warm the surface quickly while the bulk water retains a previous weather state. A one-state adjustment or time delay alone may miss that contrast.

## Method

Fit passive water anomaly updates only on 2021 and 2022 using previous measured water, a slower state and contemporaneous air anomaly. Require nonnegative coefficients adding to at most one. Build the slower state from the preceding fourteen daily water anomalies by normalized thermal retention with at least ten usable days. Propagate the state with a rolling measured and forecast window, or hold its initial value fixed. Also try the immediately preceding three-day mean updated by the same rule. Replace the original air and retention path with each newly fitted path at fixed half-weight. A missing slow state keeps the extended control. These are thermal response hypotheses without surveyed depths.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

A slowly updated background reduced summer error 4.95%. Keeping that background fixed reduced it 4.96%. A three-day shallow-water proxy reduced it 4.81%.

All three cleared three of six summer and three of six spring panels.

## Physics

A lagged surface reading cannot establish temperature at a different depth or in a specific backwater.

## Prediction

The second state added uncertainty without improving on the simpler air-to-water change.

## Decision

Do not adopt a two-store forecast from these temperature histories alone.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-filter-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-filter-20261229.json)
