# Does a river gauge exactly equal the reported dam outflow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-bias-20261229.html) · Scheduled releases · 2026-12-29 · completed

A fixed conversion between river and reservoir readings does little to reconcile them.

## Question

In the wet winter the reservoir report and the river measurement differed by 25.68 m³/s on average even at matched hours. Can timing or a systematic level difference explain that?

## Method

Pair hourly and daily KES23, KWK20 and any historic approved USGS measurements already present in the earlier archives. Inspect ±6-hour shifts and full daily support. Fit the earlier 2018–22 daily relationship between approved Keswick river discharge and reservoir outflow. Keep all outliers and report the fraction of changes smaller than ±5% of the reading. No new USGS requests. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Use historical days with complete reporting for the regression only. No retroactive correction of either input or verification sensor. Report uncertainty and seasonal consistency. Keep all other data at their original clock.

## Results

On 764 paired winter days through 2022, mean absolute discrepancy changed from 3.59 to 3.60 m³/s after fitting. Only 37.9% of 87 complete wet-period days were within 5% in the later comparison, versus 95% of 60 new winter days.

On 64 approved early USGS comparison days, the river and outlet errors were 0.68 and 6.31 m³/s RMSE respectively. Testing offsets of up to six hours found no consistent better shift across seasons.

## Physics

The gap includes differences in measurement location and water movement. Meter failure was not established.

## Prediction

The fitted scale does not reliably improve agreement across seasons.

## Decision

Preserve both series and reject a universal correction.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-bias-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-bias-20261229.json)
