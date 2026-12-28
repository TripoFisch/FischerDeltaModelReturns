# Can temperatures elsewhere in the Delta predict marsh cooling?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-thermal-transfer-20261228.html) · Biological sidecar and ecological modifiers · 2026-12-28 · completed

Adding the regional seasonal change to the previous 25-hour mean reduced day-14 RMS temperature error from holding at 2.117 to 1.371 °C at First Mallard and 1.774 to 0.998 at Second.

## Question

Will sharing the seasonal change in heat across water bodies improve daily and hourly temperature forecasts at both reserve branches?

## Method

Use daily starts at 08 UTC, anchored changes evaluated at each of the next 336 hours relative to the latest thermometer reading or to the mean fitted value at the latest 25 hourly sample times. Compare against both unadjusted baselines, lead days 1 to 14, weeks, bands and whole window on exact times with at least 18 shared hours per day. Report RMS, MAE, bias and 90th percentile of absolute daily errors. Also compare non-overlapping complete starts chosen chronologically at least fourteen days apart. Use a post-issue sentinel and an analytic annual cycle.

## Measured

Require improvement of at least 0.1 °C in daily RMS vs both simple methods overall, second week and day 14, reduced MAE at each branch, no supported lead band over five percent worse and both non-overlapping starts improving. Require independent seasonal and receipt evidence before deployment.

## Results

Adding the regional seasonal change to the previous 25-hour mean reduced day-14 RMS temperature error from holding at 2.117 to 1.371 °C at First Mallard and 1.774 to 0.998 at Second.

Both disjoint fortnight starts improved. At First Mallard on days 3–5, the adjusted mean lost 0.848 versus 0.798 °C for holding.

## Physics

A shared seasonal change can help even where the target lacks a full year's measurements.

## Prediction

Both trials reduced second-week error but failed at least one short-lead comparison.

## Decision

Keep these two station estimates for comparison only.

## Limitations

The 25 daily issues overlap and cover a single autumn. No start qualifies by receipt times. No full matching forecast sequence from DSM2 or the current solver.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Keep these two station estimates for comparison only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-thermal-transfer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-thermal-transfer-20261228.json)
