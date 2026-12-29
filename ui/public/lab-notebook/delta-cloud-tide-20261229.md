# Does the inverse model mistake phase mismatch for a missing body of salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tide-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The persistent salt offset carries most of the useful signal. Using just the tidal oscillation increases error.

## Question

A sequence of signed innovations can come from a poorly placed tide. Does using only the offset lead to a distinct result?

## Method

Use the fixed unit penalty. Separate the 25-hour mean at each station from its anomaly. Compare offset-only, anomaly-only and a residual after removing the linear prediction from the centered first difference of the prelaunch point concentration. Include a stationary mean response as an independent alternative. Never use target observations to define a harmonic or lag.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Keeping only the prior point mean lowers average relative error 0.332%. Using only the fluctuation raises it 0.030%. Removing the fitted timing component lowers it 0.327%.

A time average of section-mean errors reduces overall error 0.353% and week-two error 0.244%. It wins 12 of 15 against DSM2 and 96 of 231 against holding. A separate three-percent verification shift and a quarter-hour clock test produced no large site losses for this variant.

## Physics

Separating a baseline from the tidal component transfers a useful question from the heat experiments. Here only the time average is stable enough to carry forward.

## Prediction

The level estimate passes the development comparisons, yet the extra gain over the inverse using all of the signal is very small.

## Decision

Keep a background-only trial in combined tests. Drop the oscillation-only correction.

## Limitations

A fixed historical replay is not a demonstration of forecast skill.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tide-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-tide-20261229.json)
