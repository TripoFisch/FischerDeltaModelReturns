# Is the small gain from discarding the final hour robust?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-issue-robustness-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Discarding some of the latest data produced a small and inconsistent change.

## Question

An imposed reporting delay reduced mean relative error by roughly 0.03%. Is there a real improvement, or only sensitivity to the last observation?

## Method

Test half-hour and two-hour embargoes, time-bin decimation and a weighted robust estimate of the last hour under the original station labels. Keep the exact original held-last value as primary. Compare a second hold on the same information as each scenario. Stress input scale in both directions and a single latest-data gap. Require agreement across schedules and dates. Never alter verification readings, rerun the prior analysis and check all matched stations. Make explicit any loss in support, especially when a short window no longer satisfies a coverage check.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. A later last reading is valid information. Do not discard it operationally from this reused-date test alone.

## Results

Two hours of embargo lowered the mean relative RMSE by 0.060% overall and 0.049% in week two. It helped five of six dates with unchanged wins of 96 of 231 over either hold and 10 of 15 over matched QUAL. A half-hour embargo instead cost 0.002% and lost two wins against its own last reading.

Hourly thinning improved the primary average 0.010% on three dates. Half-hour thinning and weighting the last hour worsened it by 0.013% and 0.002%. A single missing record changed the average by less than 0.001%.

An artificial 3% increase in input readings worsened the regional result by 0.504% with 43 station vetoes. Reducing by 3% helped by 0.477% yet still produced five vetoes.

## Physics

The direction depends on cadence and assumed scale. This experiment supplies no evidence of real sensor bias.

## Prediction

A short outage makes much less difference than plausible scale stresses and does not reliably improve forecasts.

## Decision

Keep all valid measurements at issue. Do not subtract a calibration offset or deliberately delay a reading.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-issue-robustness-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-issue-robustness-20261229.json)
