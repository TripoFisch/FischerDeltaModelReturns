# Would a separate release-to-river conversion improve forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-mapping-20261229.html) · Scheduled releases · 2026-12-29 · completed

A recent difference between outlet and river restored much of the information lost by using the reservoir meter alone.

## Question

A large managed pulse can pass through a different measurement model at KWK. Can a fixed, recent or flow-sensitive correction improve river projections?

## Method

Compare the previously selected storage-pressure forecast with three alternatives. First forecast the measured outlet rate using KES23 and compare directly with KWK20. Then add the median of the preceding three paired daily differences. Finally apply the fitted historical multiplicative and additive correction, with residual anchored at issue and decaying over one week. Score the outlet and river separately and preserve every raw reading. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Earlier river RMSE was 68.05 m³/s using the projected outlet directly, 54.49 with the recent three-day difference and 61.74 with the earlier winter scale and a fading initial offset. At the reservoir meter the direct path scored 51.37 versus 98.93 held.

On 68 later shared river days the recent difference scored 49.83 against 50.11 with direct river initialization and 94.24 held. Final-day error was 68.00 versus 66.01 with river initialization. The outlet-only path covered 82 river days at 55.20.

## Physics

Intervening inflow and meter differences are variable. A recent state can help, but it cannot predict their future evolution.

## Prediction

Overall RMSE gains over river initialization are small and reverse at the last lead.

## Decision

Use the outlet as a candidate fallback where recent river support is missing. Do not overwrite the measured river.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-mapping-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-mapping-20261229.json)
