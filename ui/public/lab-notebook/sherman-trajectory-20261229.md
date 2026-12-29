# Do incoming plumes travel straight past the tip of the island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-trajectory-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The approach angles consistently helped a little, with no additional wins over DSM2 or a steady reading.

## Question

The bank preference failed. The opposite preference gave a very small benefit but was a negative control. Does the actual channel axis predict either sign independently?

## Method

Return to the mapped centerlines of 50, 51, 283 and 284. Resolve the two active inflows and exits at node 461 on each water step. Compare the total directional alignment for each of the two assignments. Exchange a proportional feasible volume toward the smaller turning angle. Use a 400 m tangent as primary, challenge at 100 and 1,000 m and with a projected momentum direction that uses only hydraulic information. No choice of donor from a salt measurement. Keep both directed preferences as existing diagnostics. Require the new closure to clear all guards, improve at both horizons and retain a common direction of effect across scales.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

The 400 m approach reduced equal-station conductivity RMSE from 433.925 to 433.916 µS/cm. It helped 110 of 233 pairs and worsened 77. Mean relative error fell 0.00354% overall and 0.00479% in week two.

All four choices reduced the regional average. The closest 100 m tangents helped most at 0.00412%. No station window exceeded the 5% loss threshold. The matched wins stayed 10/15 on the stricter comparison and 14/21 across all nominal sites. Holding the latest gauge reading still won most of the 231 tests.

The additional 17 sites also improved very slightly. All active exchanges closed the tracer budget within 4.5 × 10⁻⁸.

## Physics

A flow entering with momentum can prefer a straighter exit. A mapped centerline cannot establish the cross-stream velocity profile.

## Prediction

A response this small has no demonstrated benefit beyond these development windows.

## Decision

Keep the mechanism as a research alternative. Test on other splitting flows before any promotion.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-trajectory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-trajectory-20261229.json)
