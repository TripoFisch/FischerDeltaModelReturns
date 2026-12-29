# Can we recover the implicit upstream release in a downstream flow forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-balance-20261229.html) · Scheduled releases · 2026-12-29 · completed

The release implied by the Bend forecast often recognized high flow but could not reliably replace direct prediction of the upper boundary.

## Question

Many local tributary forecasts are issued simultaneously with the regulated forecast at Bend. Does subtracting those contributions produce a useful shared-source release reference?

## Method

Subtract the issued contributions of Cow, Cottonwood, Battle, Clear Creek and the remaining local catchment from the forecast regulated flow at Bend. Compare same-day, held initial residual and partial travel correction against measured KWK20. Reverse this calculation to combine the new release with those same external tributary forecasts and compare Bend with the native agency forecast. Keep routed and unadjusted alternatives. No independent-provider claim for any shared-source forecast. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Across earlier launches the simultaneous, first-value-anchored and travel-adjusted residuals gave 81.46, 98.58 and 80.68 m³/s RMSE respectively. The adjusted estimate recognized 41 of 42 measured high-flow days with no false alarms.

Across 82 later predictions it scored 78.24 versus 88.58 held. It raised eight false alarms and its final-day error grew to 113.81 against 107.67 held. Recombining the volume response with agency tributaries reduced Bend error from 221.54 to 208.44 on its 68 matched later forecasts.

## Physics

The residual combines upstream release, local flow errors, lag and the agency's own routing.

## Prediction

High-flow sensitivity and late accuracy change in opposite directions.

## Decision

Keep the inverse estimate as a shared-source comparison and test tributary timing separately.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-balance-20261229.json)
