# Can predicted discharge stay within credible historical error bounds?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-limits-20261229.html) · Scheduled releases · 2026-12-29 · completed

Two release events account for most of the early reduction in squared error. That gain survives the numerical checks, but it does not establish rapid-rise performance.

## Question

Do a few rare storms dominate the apparent release gain, and would that gain survive plausible gauge uncertainty?

## Method

Measure concentration by issue, leave one issue out, compare the 10th to 90th percentile envelope under cases from the supplied inflow ensemble, and test ±5% observed and input flow scenarios separately. Use 95th percentiles from approved 2018–22 river discharge at the Keswick gauge and the prior fixed 2018–22 mainstem thresholds, and use measured rates to estimate the frequency of days with rapid rises. Include non-overlap support. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

The seven-day response improved two earlier launches, worsened one and left 19 essentially unchanged. It still improved pooled RMSE after dropping any one launch. On 150 nonoverlapping matched days the error fell from 157.34 to 61.36 m³/s.

On the new nonoverlapping subset, 27 matched days gave 121.81 versus 43.90 m³/s. The second daily delay and one-hour embargo gave 50.18 and 50.31 on the broader new panel. No comparably large daily rise occurred.

## Physics

Flood peaks and many quiet days are different operating conditions. Overlapping forecasts repeat measurements.

## Prediction

The overall gain survives the tested measurement changes. Tail and timing evidence is inadequate for adoption.

## Decision

Keep both matched and distinct-day counts. Seek additional rising events before inferring alert skill.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-limits-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-limits-20261229.json)
