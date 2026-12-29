# Can the uncertainty of incoming weather alter a release forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-risk-20261229.html) · Scheduled releases · 2026-12-29 · completed

Running each forecast path separately changed average error slightly and left uncertainty severely understated.

## Question

Does accounting for the probability of large inflows improve the release forecast beyond a single forecast-mean calculation?

## Method

Run the same selected storage response for each available HEFS inflow trajectory. Compare mean and median of resulting release estimates, an upper-quartile response and a probability-weighted blend of the held discharge and active responses. Retain the nominal 80% central coverage, width and interval score including day fourteen. The ensemble is supplied information and cannot be treated as independent forecasting. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

On prior river forecasts the probability-weighted blend scored 52.60 m³/s RMSE versus 54.94 using the mean input. The response mean, median and upper quartile scored 53.55, 62.08 and 57.57.

On the 68 supported new forecasts the blend scored 56.76 versus 50.11 for the mean input. The nominal central 80% range contained 17.6% of measured values and two of five final days.

## Physics

The supplied weather paths vary incoming water while omitting much of the variability in release decisions.

## Prediction

The earlier gain failed to repeat in the second winter. The ensemble is substantially underdispersed.

## Decision

Do not report these bands as calibrated uncertainty. Retain the member-by-member test for comparison.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-risk-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-risk-20261229.json)
