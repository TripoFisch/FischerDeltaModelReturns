# Does tributary travel reduce the false release signal?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-travel-20261229.html) · Scheduled releases · 2026-12-29 · completed

A small delay for the four tributaries helped on one panel and hurt on the other. Fitting individual travel times did little more.

## Question

Subtracting simultaneous tributary forecasts at Bend assumes instantaneous transport. Could tributary timing be confused with a release?

## Method

Fit one-day and same-day conservative weights for Clear, Cow, Cottonwood and Battle creeks from approved winter daily USGS measurements through 2022. Retain the historical upstream wave lag and compare no lag, half that lag for each creek, the fitted weights and a training fit with all five travel weights free. Handle the remaining local catchment separately. Use the first complete predicted day as the boundary for changing local rates. Compare both downstream discharge and the resulting implied release against their own measured gauges. Also propagate changes to Colusa and Wilkins. Compare against matched native agency and river holds. All 28 dates, including the six just opened 2026 dates, are development for this follow-up. Keep the previous lock and comparisons intact. No fresh outcomes or provider forecasts. Do not change public behavior on this evidence.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Across 497 approved historical winter day pairs the free fit allocated about 37% of Keswick flow to the following day, near the fixed 33%. Clear Creek reached the one-day limit, two creeks reached zero and Cow Creek was near 6%.

On 305 earlier Bend measurements the half-lag option changed 218.43 to 219.27 m³/s RMSE. Across 82 later measurements it changed 192.74 to 191.73. The free fit scored 192.26. Its reverse estimate scored 78.39 against 78.24 without local delays.

## Physics

An unresolved lateral inflow and the aggregation to daily data can make an apparent travel coefficient hit a fitting bound.

## Prediction

The modest advantage at Bend was not consistent across panels or lower gauges.

## Decision

Do not adopt the fitted creek delays. Resolve the pulse shape with subdaily observations before fitting a travel model.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-travel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-travel-20261229.json)
