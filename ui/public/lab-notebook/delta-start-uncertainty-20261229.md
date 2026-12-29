# Can a forecast survive a one-hour uncertainty in the last reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-start-uncertainty-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Withholding the last hour barely changed forecast skill. It weakened the held-reading benchmark enough to change the apparent win count.

## Question

If the time basis is unknown, either model state or the last-value baseline could be unfairly initialized. Is an observation cutoff buffer or a conservative time-averaged analysis more robust?

## Method

Withhold the final hour from all ambiguous-feed observations at issue in a first arm. Try two alternatives, locating each remaining ambiguous summer observation one hour earlier than the nominal stamp, and smoothing it across the two possible positions. Include a one-hour-later stress with an embargo. Never advance the observation cutoff, even in the earlier label test. Do not shift driver boundaries. Keep the original verification clock and compare again on common summer-clock support in the measurement sensitivity. Use the same issue information for a matching held-reading reference. Report exact continuity and conservative correction failures.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Require evidence for the underlying time basis, retain prior clocks during this study, and check for implicit use of post-cutoff data in the held baseline.

## Results

The one-hour embargo decreased mean relative RMSE 0.0273% overall and 0.0245% in week two. Mean RMSE was 433.89 µS/cm versus 433.93. The median percentage change was indistinguishable from zero. The embargo helped 119 of 233 station periods and hurt 81.

On the original hold the result remained 96 of 231. On matched measurement times and a delayed hold all four challengers won 99 of 231. The closer QUAL count stayed 10 of 15. Error against the control changed by less than 0.2 µS/cm when averaged over those 15 pairs.

Assigning labels an hour earlier worsened the regional score. Smoothing failed in week two. Delaying labels improved relative scores by less than 0.01%. Winter relabeling reproduced the embargo at every time step. The no-change replay reproduced all original outputs.

## Physics

No measurement evidence warrants shifting timestamps. A one-hour embargo is a useful robustness challenge.

## Prediction

The change is tiny and the revised hold is a weaker opponent. Only the unmodified hold should be used for the main comparison.

## Decision

Retain the existing forecast inputs. Challenge reporting delay and latest-reading robustness on their own.

## Limitations

An issue cutoff defined by reading time cannot rule out slower telemetry or later revision.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-start-uncertainty-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-start-uncertainty-20261229.json)
