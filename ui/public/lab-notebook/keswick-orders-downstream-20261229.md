# Does forecasting a release improve the river beyond the dam?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-downstream-20261229.html) · Scheduled releases · 2026-12-29 · completed

Predicting the release closed much of the previous rain-driven model's error on two difficult 2024 launches. The second week still favored the agency.

## Question

The earlier open-loop estimate missed large regulated changes. Does a causal estimate help at Bend Bridge, Colusa and Wilkins Slough?

## Method

In the original independent rain-and-routing runs, replace the held release with each predicted change for the same fully supported weather issues. Preserve the original weather and measured masks and the historical 470-minute Keswick to Bend wave lag. Compare instantaneous and full-day delay as sensitivities. Compare against the previous model, raw hold and direct NOAA mean, median and deterministic matched days. Include future-measured changes only as a separate diagnostic. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Across seven supported launches and three downstream gauges the previous 263.17 m³/s RMSE fell to 227.27 with the seven-day response and a 470-minute wave delay. The issued agency mean scored 234.81.

On January 30 and February 20 the change was 280.03 to 129.57. The later observed-release diagnostic scored 113.87. NOAA's mean scored 159.05 overall and 95.65 in week two, compared with 135.83 in week two for our estimate.

## Physics

Release changes propagate through the river and can dominate the error attributed to storm runoff.

## Prediction

These are prior development episodes. The response also uses an agency boundary forecast. This does not demonstrate independent forecasting superiority.

## Decision

Retain this boundary experiment for independent storms. Keep the future-measured substitution out of forecasts.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-downstream-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-downstream-20261229.json)
