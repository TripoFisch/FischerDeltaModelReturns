# Do archived Keswick schedule values agree with measured discharge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-events-20261229.html) · Scheduled releases · 2026-12-29 · completed

A manual change resembles reservoir outflow much more closely than a one-day-delayed change. The archive still cannot establish when each order first became available.

## Question

Sensor 7 is a manual schedule record with effective times. Does it resemble the actual flow at the reservoir and the river gauge?

## Method

Compare the last known effective change held for each hour with metered KES23 outlet flow and KWK20 discharge on common support. Compare direct steps, a gradual first six hours, and a one-day lag as timing diagnostics. Because a revision or initial publication time is missing for the schedule data, keep every schedule substitution separate from forecasts. Use the earlier 22 issues as development. Freeze before the six new upper-river launches at 12 UTC each Saturday January 17 through February 21, 2026. The last target ends March 8 at 08 UTC, before the daylight transition. Do not access any 2025 records or protected windows. Permit daily inputs only when both their effective day has ended and their observation label has passed, then add a daily processing allowance. Repeat with an extra day's delay and a one-hour observation embargo.

## Measured

No forecast score from the manual series. Preserve all mismatches, duplicate entries, temporal gaps and unbiased denominators. If the last effective value is more than fourteen days old mark it unavailable.

## Results

Over 648 matched wet-period hours, direct steps, six-hour transitions and one-day lags differed from reservoir outflow by about 14.0, 14.1 and 75.9 m³/s RMSE. The same direct steps differed from river discharge by 69.5 m³/s.

On the 1,451 later matched hours, direct steps had 5.24 m³/s RMSE at the outlet and 6.85 at the river. The one-day lag reached 27.33 and 28.89 respectively.

## Physics

An effective change is consistent with release timing. Its relationship with the river meter varies between periods.

## Prediction

Effective records are ineligible as forecast inputs without a publication clock.

## Decision

Retain the recorded events as retrospective evidence only.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-events-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-events-20261229.json)
