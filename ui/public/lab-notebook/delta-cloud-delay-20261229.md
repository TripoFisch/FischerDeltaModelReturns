# Does the inverse correction require a reading from precisely the issue time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-delay-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Removing the last three hours changes little. With six hours gone the method correctly falls back.

## Question

The unit-penalty inverse improved 207 of 233 whole comparisons but could depend on the last meter reading.

## Method

Repeat the identical inverse on the prior 25-hour water maps while removing only the extra method’s most recent 1, 3 and 6 hours of measurements. Keep the original clock guard and 20-hour requirement over the available interval, including a separately labeled full-window delay by sliding the eligibility clock where the data exist. Never shift the model forcing. Leave the six-hour case at zero extra correction if insufficient. Preserve the baseline release analysis and audit fallback.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

The original correction reduced mean relative station error by 0.336%. Removing one hour retained 0.336%, and removing three retained 0.331%. Both versions of the cutoff test agreed at this precision.

At three hours 206 of 233 station periods improved. At six hours no station could supply 20 observed hours out of 25. The fallback reproduces every original score.

## Physics

Earlier tidal transport can link readings to the starting state. A six-hour delay removes support for the analysis.

## Prediction

The one- and three-hour cases win 12 of 15 matched comparisons with DSM2, versus 10 initially. Holding steady still wins 135 of 231 pairs.

## Decision

Keep the coverage rule and test it on arrival-stamped records before operational use.

## Limitations

Artificial reporting delays do not reproduce all actual archive revisions.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-delay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-delay-20261229.json)
