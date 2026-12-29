# Can other thermometers distinguish a regional heat event from one hot site?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-shared-20261229.html) · Bay-Delta water temperature · 2026-12-29 · completed

Other thermometers helped identify common heating without resolving every local response.

## Question

A delayed shared departure may express weather exposure or a common water source. Adjacent readings need not measure water that travels between the sensors.

## Method

Fit a constrained three-input balance on the same 2021 and 2022 daily history using local lagged water departure, the same lag of a leave-one-out regional median departure and the air input. Use downstream group thermometers only within their own existing group and require three supported peers. Compare propagation with all synchronized peer temperatures, a fixed earlier group departure, and a common departure formed across both groups with at least six peers. Keep the original extended estimate on missing support. Use fixed half-weight for the new path and keep snapshots aligned. This is a hypothesis about shared storage and weather, without claims about hydraulic connections.

## Measured

Compare on at least 18 common hours per station-day, always comparing the same hours. Require lower full and second-week RMSE and MAE, no increase in day-14 RMSE or whole 90th percentile absolute error, no station RMSE more than 5% worse. Check separately in each year, group and season, against seasonal, five-day and extended forecasts. Also repeat on the earlier additional summer starts. Keep the original fallbacks. No selection per place or year. An adverse panel precludes replacement. Retain all measurements. No biological, interval or live change.

## Results

Using peers in the same area reduced summer RMSE 5.02%. Keeping their initial values fixed reduced it 4.95%. Region-wide exchange reduced it 4.82%.

Both within-area variants passed four of six summer panels. None passed more than three of six spring panels.

## Physics

A simultaneous regional shift may reflect shared weather and does not establish the direction of water exchange.

## Prediction

No peer model met the full requirements.

## Decision

Do not infer hydraulic exchange or promote from these measurements.

## Limitations

Fixed historical reconstruction with Sturgeon 2.1.3 research helpers and the earlier bay_hybrid_20261228 inputs. Cover the same 12 gauges in the rivers and interior, 22 daily starts May 26 to June 16 and 142 July 1 to November 19 of 2023, 2024 and 2026. Issue at 08 UTC. Water observations through issue by measurement time only, first receipt unknown. NOAA GEFS control initialized 20 hours before the water issue, archived publication metadata no later than issue. Keep each forecast intact and never update a trajectory from later observations. No new reserve dates, 2025 temperatures, weather downloads or operational changes. No comparable rival water-temperature forecast. Dates overlap, were previously studied and are not independent confirmation.

All tests use overlapping retrospective issues. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B ledger_hw.py and compare the evidence and support counts. The forecast arrays in scratch are reproducible derivatives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heatwaves-shared-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heatwaves-shared-20261229.json)
