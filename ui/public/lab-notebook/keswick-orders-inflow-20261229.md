# Can issued natural flow stand in for reservoir inflow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-inflow-20261229.html) · Scheduled releases · 2026-12-29 · completed

The natural inflow forecast usually followed reservoir inputs more closely than a held rate. By day fourteen the latest winter reversed the advantage.

## Question

The CNRFC Shasta forecast is full natural flow. How closely does it match the recorded reservoir input?

## Method

Compare issued HEFS mean, median and deterministic natural inflow at SHDC1 with measured SHA76 inflow for complete daily windows. Compare the metered hold, previous day and decaying corrections for the prior offset, using only observations available at launch. Treat this as a proxy comparison due to the quantity difference. Do not credit an external inflow as locally predicted runoff. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Development RMSE against SHA76 was 406.66 m³/s for a hold and 178.26 for the ensemble mean on 301 measured days. On the 193 deterministic days the mean scored 145.85 and the deterministic series 187.51.

On 84 new days the held rate scored 201.42 and the forecast mean 133.03. Aligning to the previous daily value reduced this to 128.13. At day fourteen the mean scored 151.30 against 117.89 for a hold.

## Physics

Full natural flow is a useful proxy for measured input. The quantities differ.

## Prediction

Overall performance transferred, but the last-day comparison blocked acceptance.

## Decision

Keep issued natural inflow as a declared research input. Require longer-lead checks against the true inlet meter.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-inflow-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-inflow-20261229.json)
