# Can the reported rapid-change count survive rounding?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-resolution-20261229.html) · Scheduled releases · 2026-12-29 · completed

The rapid-rise count is numerically unstable because the forecast ramp bound and the event threshold were taken from the same historical percentile.

## Question

The maximum fitted daily rise and the reported event threshold differ by less than one ten-thousandth of a cubic metre per second. Does using them together create spurious changes in the hit count?

## Method

Preserve the exact fitted threshold and the preregistered 103.8764 cubic metres per second follow-up threshold. Compare both with a threshold rounded to whole cubic metres per second and independent changes of 5% up and down. Compare rise and fall counts, daily change RMSE, steady episodes and signed timing with and without the first score day. Use the original forecast paths without threshold fitting. All 28 dates, including the six just opened 2026 dates, are development for this follow-up. Keep the previous lock and comparisons intact. No fresh outcomes or provider forecasts. Do not change public behavior on this evidence.

## Measured

No claim of robust event detection when the number of hits changes under reporting precision or small measurement perturbations. Preserve continuous scores and original classifications even where a classifier fails.

## Results

At 103.87638736422899 m³/s per day the seven-day drawdown path counted three earlier hits, one miss and three false alarms. At 103.8764 it counted zero hits, four misses and zero alarms. A 5% lower threshold counted four hits and four false alarms.

The earlier daily-change RMSE improved from 33.81 to 25.94 m³/s in the development panel. None of the later observations supplied a similarly large rise. The original and rounded counts remain recorded separately.

## Physics

A modeled change can sit against a numerical limit while the real release continues to rise.

## Prediction

No robust rapid-rise detection claim follows from the apparent threshold hits.

## Decision

Report continuous errors and both thresholds. Use an independently justified event definition in a future study.

## Limitations

Sturgeon 2.1.3 retrospective study. Initial dates are the 22 prior November 2024, January–February 2023, December 2023 and January–February 2024 issues. All are development here. Historical flow or storage fits stop in 2022. No 2025 or protected periods. Keep nominal forecast issue at 12 UTC, observations through 10 UTC and 20 hours for source publication, then 14 complete forecast days starting 08 UTC. Compare controls on matching gauge, day, quantity and issue only. No future observations, later release schedules or revised forcing enter any scored forecast. Archived files cannot establish individual operational receipt. No change to production.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_orders.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/keswick-orders-resolution-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/keswick-orders-resolution-20261229.json)
