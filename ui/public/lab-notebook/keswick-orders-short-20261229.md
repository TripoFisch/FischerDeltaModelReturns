# Can the shorter forecast improve the first part of a two-week release estimate?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-short-20261229.html) · Scheduled releases · 2026-12-29 · completed

Replacing the first nine days with deterministic inputs helped some lower-river cases but hurt the Keswick estimate.

## Question

Can the agency's deterministic input be used on its own published days, without a discontinuity or a claim of a longer deterministic forecast?

## Method

Test three supplied trajectories for Shasta and the five local inflows. Use the ensemble mean throughout, replace complete deterministic days then switch, or taper from deterministic to ensemble over its last three supported days. Compare a separate offset-decay continuation after the deterministic horizon. Apply the same frozen drawdown mechanism each time. Report the first nine matched days, day ten transition error, days ten to fourteen and the entire period. Verify all targets and perturbations separately. Identify any downstream wins that are absent upstream or in the second week. All 28 dates, including the six just opened 2026 dates, are development for this follow-up. Keep the previous lock and comparisons intact. No fresh outcomes or provider forecasts. Do not change public behavior on this evidence.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

On earlier river forecasts, the ensemble path scored 54.94 m³/s. Switching after nine days, tapering and carrying a decaying offset scored 56.42, 56.02 and 57.59. At the first day after the switch the offset option gave 50.28 versus 45.80.

Over 82 later river forecasts the same options scored 56.27, 56.08 and 56.71 versus 55.96 for the ensemble path. Continuing the offset helped Wilkins from 90.11 to 83.89 on 68 days. The matched agency estimate was still closer at 79.81.

## Physics

Forecast differences survive the transition and propagate through a delayed river. Their sign differs by station.

## Prediction

No forcing shortcut improved the full river consistently. Only nine deterministic days were issued.

## Decision

Retain separate matched-lead comparisons and reject this automatic source switch.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-short-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-short-20261229.json)
