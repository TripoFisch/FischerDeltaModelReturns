# Can a storage budget forecast sharp increases in Keswick outflow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-budget-20261229.html) · Scheduled releases · 2026-12-29 · completed

An excess-storage rule with a fixed conservation reference made major errors during the later winter recession.

## Question

How much can a release forecast gain from expected incoming water relative to remaining space at Shasta?

## Method

Keep Keswick and Shasta distinct. Anchor at measured KWK20, estimate the intervening contribution from the recent difference with Shasta release, and forecast changes in available space under the issued inflow mean. Compare a daily spill equivalent, three-day relaxation and seven-day forward volume pressure against holding, a recent slope and a recent average. Initially hold the conservation limit constant. This is a response model for historical discharges only. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Earlier river RMSE was 111.16 m³/s holding the last rate. Immediate excess release scored 323.19 and three-day relaxation 215.46. The seven-day pressure approach improved to 70.37.

Across the 68 supported new forecasts the seven-day estimate scored 185.14 m³/s against a matched hold of 94.24. It raised 21 false high-flow alarms and the immediate response was worse.

## Physics

Space available for water changes as the daily operating reference moves. A fixed limit can mistake a recession for a persistent need to release water.

## Prediction

The earlier gain reversed in the new season.

## Decision

Reject the fixed-limit approach as a release predictor.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-budget-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-budget-20261229.json)
