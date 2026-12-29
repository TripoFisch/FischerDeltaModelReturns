# Can a missing day be bypassed without inventing a river reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-gaps-20261229.html) · Scheduled releases · 2026-12-29 · completed

One launch lacked a complete previous river day. Falling back to the last measured river during that gap restored all available forecasts without replacing any observations.

## Question

An upstream telemetry gap blocks an otherwise usable release forecast. Which safe fallback maintains support?

## Method

Retain every observed target and the frozen drawdown and meter-offset methods. When a path is unavailable compare holding the measured river, using the reservoir-outlet estimate directly, and shifting that estimate by a median of at least two complete recent river and outlet pairs from the last week. Test all three against the same held river opportunities. Report fully observed days separately. For the downstream history, test a strict last-seven-day requirement, removal of irrelevantly old slots outside the four-day lag kernel, a held gauge fallback, and direct agency fallback. Keep gauges with no admissible prior unavailable. All 28 dates, including the six just opened 2026 dates, are development for this follow-up. Keep the previous lock and comparisons intact. No fresh outcomes or provider forecasts. Do not change public behavior on this evidence.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

On the five supported later launches, error fell from a matched hold of 94.24 to 50.11 m³/s over 68 days. Holding during the missing launch gave 50.63 versus 88.58 across all 82. Direct outlet and recent-offset fallbacks scored 55.05 and 55.96.

Removing irrelevant upstream history requirements increased downstream support from 55 to 68 forecasts per station. Native fallback reached 82. Its Colusa and Wilkins RMSE of 164.36 and 83.03 exceeded corresponding agency errors of 153.94 and 73.78.

## Physics

A telemetry gap prevents one particular offset estimate. It does not imply zero release.

## Prediction

The full-support improvement is a follow-up on already examined launches. It still fails on downstream transfer.

## Decision

Retain the explicit held fallback for future testing with a new outage. Continue to report missing source measurements.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-gaps-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-gaps-20261229.json)
