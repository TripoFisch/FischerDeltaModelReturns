# Can the changing top of conservation storage be anticipated?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-wetness-20261229.html) · Scheduled releases · 2026-12-29 · completed

Allowing storage space to respond to recent and forecast inflow tracked the changing conservation reference substantially better.

## Question

A fixed capacity misses the stored space reserved for wet weather. Is the historical wetness-index update useful for anticipating changes to the storage target?

## Method

Compare holding the most recent SHA94 with carrying its recent change, a historical day-of-season curve and a bounded fitted wetness response. Fit on autumn and winter daily CDEC records ending in 2018 through 2022. Use the published 0.95 accumulation factor, date, measured storage limit and issued Shasta natural inflow. Use a 14-day antecedent proxy in every season to avoid a previous-year dependency during transfer. Project the change in the storage limit from the last admissible value. Preserve absolute storage, units and alternate label cutoffs. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

Compare matched daily and late absolute and root mean square errors in acre-feet. Preserve the effective-day versus observation timestamp distinction. Reject a rule that advances the effective date, relies on future observed inflows, or assumes an operating constraint absent from the record.

## Results

Development RMSE in acre-feet was 161,285 holding the reference, 90,003 carrying its recent change, 90,119 using the seasonal curve and 80,848 with wetness.

On 82 later measurements, the corresponding errors were 217,484, 221,880, 156,020 and 133,793 acre-feet. At day fourteen, wetness reduced the held-reference error from 309,819 to 185,827.

## Physics

A short antecedent-inflow calculation can recover part of the change in the recorded seasonal reference. The real operating calculation has additional memory.

## Prediction

Both panels favored the wetness estimate for this intermediate quantity. Its residual errors remain substantial.

## Decision

Retain the wetness proxy for further operating-state forecasts. Continue to test the resulting river discharge separately.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-wetness-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-wetness-20261229.json)
