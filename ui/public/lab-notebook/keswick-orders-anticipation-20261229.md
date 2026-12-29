# Does a changing conservation limit improve the release response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-anticipation-20261229.html) · Scheduled releases · 2026-12-29 · completed

Predicting available space and allowing drawdown improved Keswick discharge RMSE in both periods. Some ordinary errors grew.

## Question

Do reservoir operations anticipate several days of incoming water as well as additional reserved space?

## Method

Combine fixed 3-, 7- and 14-day prospective volume windows with projected conservation changes. Bound the rise by a historically observed daily change and allow recession when space recovers. Compare a fixed rule and a rule conditioned on recent drawdown and wetness. Test plan-level pressure without ever reading the later schedule. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Across 303 earlier daily predictions the selected seven-day drawdown response scored 54.94 m³/s versus 111.16 held. Comparable three- and fourteen-day approaches scored 72.13 and 67.36. The 90th percentile error rose from 35.55 to 60.29.

On 68 new paired days the seven-day rule reduced RMSE from 94.24 to 50.11, week two from 116.89 to 48.77 and day fourteen from 117.94 to 66.01. It missed one of five measured high-flow days.

## Physics

Incoming water and changing storage space help explain a managed recession. A daily volume budget cannot establish the timing of individual instructions.

## Prediction

Mean performance transferred, but earlier tail error, limited rapid-rise support and downstream losses remain.

## Decision

Keep this frozen response as a research comparator. Require another flood-rise season before changing the model.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-anticipation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-anticipation-20261229.json)
