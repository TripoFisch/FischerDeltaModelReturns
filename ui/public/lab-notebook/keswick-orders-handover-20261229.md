# Can the two boundary estimates signal different parts of a release?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-handover-20261229.html) · Scheduled releases · 2026-12-29 · completed

Transferring weight toward the Bend residual corrected most earlier high-flow misses at the expense of overall precision.

## Question

Volume pressure narrows river RMSE but raises the 90th percentile error on earlier launches. Can the downstream-implied boundary identify a rapid managed change?

## Method

Combine equal weights, a weekly lead crossover, and a response restricted to the direction of the river signal with both the forecast-volume path and the previous Bend residual. Keep the time shift and an unshifted sensitivity. Compare all matched daily errors, changes over 103.8764 cubic metres per second, historical high-flow hits, false alarms and timing. Change only issue-side inputs. Preserve raw agency and held controls. All 28 dates, including the six just opened 2026 dates, are development for this follow-up. Keep the previous lock and comparisons intact. No fresh outcomes or provider forecasts. Do not change public behavior on this evidence.

## Measured

Compare the last measurement, previous daily mean and direct matched external forecasts where available. Report prediction support, bias, all-day and week-two MAE and RMSE, day-fourteen RMSE, 90th-percentile absolute error, and misses and false alarms of historical high flow by gauge. Require improved all-day and week-two errors with no final-day or tail increase, no gauge more than 5% worse, and no adverse change under timing or 5% measurement sensitivities. No independent claim without locked new data and no deployment from this research.

## Results

Using an exponential crossover, the earlier model detected 41 of 42 high-flow days instead of 30. Its week-two error fell from 47.46 to 34.16 m³/s but all-day RMSE grew from 54.94 to 61.70.

Across 82 later river days the recent-offset fallback scored 55.96. Equal weighting scored 57.47, the crossover 69.73 and requiring directional agreement 63.89. The crossover detected all five high days with three false alarms.

## Physics

The regulated downstream forecast may encode timing absent from a volume balance. It also contains routing errors.

## Prediction

A better hit count did not generalize to better overall RMSE.

## Decision

Keep the complementary signals visible. Reject these fixed handover rules.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-handover-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-handover-20261229.json)
