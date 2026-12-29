# What uncertainty is missing from the discharge ensemble?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-dispersion-20261229.html) · Scheduled releases · 2026-12-29 · completed

Adding gauge and historical flow variation widened the forecasts, but the intervals still missed more than half the later measurements.

## Question

The natural-inflow ensemble misses most measured river values. Is the absent variation from meter noise, operating changes or directional bias?

## Method

Compare the raw 10th through 90th percentiles of the incoming-weather ensemble with three causal alternatives. First allow a 5% meter sensitivity around those bounds. Then add empirical 2018–22 winter distributions of same-lead daily flow changes, in absolute and relative units. Finally combine centered inflow spread with historical changes conditioned on whether the start was above the historical 95th percentile winter outlet flow. Keep group support, conditional coverage, width, interval score and final-day misses. No 2023 or later outcomes for fitting. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Require central 80% empirical coverage within five percentage points overall and at day fourteen, and a lower proper interval score than the raw band on both development and challenge. Reject a candidate that gains coverage only by wider, lower-skill bands.

## Results

On the earlier panel, the raw central 80% band covered 8.3%. Allowing 5% for the meter raised it to 63.0%. Adding absolute or relative winter flow changes gave 68.0% or 72.6%.

On 68 later pairs, relative changes raised coverage from 17.6% to 42.6% and improved the interval score from 369.8 to 243.4. Three of five final days were covered. The conditional band covered 85.7% of just 14 days because elevated starts had insufficient training support.

## Physics

Release decisions and local observations add variability beyond upstream weather spread.

## Prediction

The proper score improves, but coverage is insufficient. A restricted interval is not comparable with all 68 measurements.

## Decision

Reject these bands as public error bars. Acquire more historical elevated starts.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-dispersion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-dispersion-20261229.json)
