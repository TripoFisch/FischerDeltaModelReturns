# Does anticipating the first managed response improve low-flow stability?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-readiness-20261229.html) · Scheduled releases · 2026-12-29 · completed

Changing how the model recognized a settled release did not improve the selected ensemble path.

## Question

A pressure model can react to a forecast storm that leaves ample space. Can we recognize an unsettled boundary before the first release change?

## Method

Use the 22 development issues to compare a daily-mean level, recent median, and a three-day median corrected for a recent change against the final measured rate as the reference stage when the forecast does not predict more than 5% change. Also test two physical switches, activated by insufficient storage under the ensemble-median cumulative supply or by rising inflow and storage. Retain the previously selected active ensemble forecast elsewhere. Test early starts, false storm alarms and steady conditions. Freeze the lowest pooled river RMSE option before the transfer. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

The previous-day, three-day median and recent-change options scored 53.04, 53.47 and 53.03 m³/s respectively on earlier forecasts. Their parent ensemble blend scored 52.60.

The chosen recent-change option gave 57.18 versus 56.76 on later launches. A storage trigger scored 72.45 and a rising-water trigger 106.23. The recent-change rule worsened 15 earlier starts and improved seven.

## Physics

A rising pool alone misses responses to releases already underway.

## Prediction

Neither smoothing the starting state nor these physical switches showed a reliable gain.

## Decision

Reject the tested switches. Preserve the parent forecast as a research reference.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-readiness-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-readiness-20261229.json)
