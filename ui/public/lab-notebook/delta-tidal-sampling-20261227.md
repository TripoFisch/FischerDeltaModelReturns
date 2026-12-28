# Counting occupied time at each salinity gauge

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-sampling-20261227.html) · Delta salinity · 2026-12-27 · completed

Independent time coverage left all 336 complete-event predictions unchanged. On 58 sparse station-days average absolute error fell from 747.50 to 730.66 µS/cm.

## Question

Can an individual gauge cover a tidal day fairly even when other gauges record more often?

## Method

Compare the original conductivity initialization with a change only to the minimum coverage rule. Count occupied hours on each gauge separately over the last 25 hours through origin. Require the configured minimum fraction, keep the original sample means, innovation caps, base, gain, and all other inputs. Compare against the previous hourly-weighted trial and holding a reading at most six hours old. Test mixed cadence, bursts, sparse and future-only data.

## Measured

Use all 112 withheld gauge-days from each September 3, October 3 and November 2 conditional replay and the same 58 from November 19, 2026. Report daily mean absolute error in µS/cm by case, withheld site, days 1–2, 3–5, 6–10, 11–14 and day 14. Require identical water, free predictions and preanalysis state, no missing pairs, and absolute mass residual fraction below one part per million.

## Results

Independent time coverage left all 336 complete-event predictions unchanged. On 58 sparse station-days average absolute error fell from 747.50 to 730.66 µS/cm.

Across all 394 daily pairs error fell from 567.75 to 565.27, against 571.71 for holding a reading. Holding steady still won on root mean square error. Collinsville and the earliest and latest days worsened.

## Physics

A second sensor reporting more often should not disqualify a complete hourly record. The correction preserves the original averages and all four transport budgets.

## Prediction

The test passed the historical screen. All improvement comes from a single sparse archive.

## Decision

Keep the time-coverage rule as a prospective research candidate. Derive the sample clock generically before wider testing.

## Limitations

Reused seasonal boundaries, partial last day, no independent new storm. The largest group loss was 2.20 percent.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the time-coverage rule as a prospective research candidate. Derive the sample clock generically before wider testing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-tidal-sampling-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-tidal-sampling-20261227.json)
