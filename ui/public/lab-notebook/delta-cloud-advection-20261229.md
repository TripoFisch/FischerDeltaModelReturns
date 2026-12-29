# Can a dye cloud follow the water that actually touched a gauge before launch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-advection-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Following the water since it passed a station improved the mean but left too many local losses.

## Question

A station observed the water passing at that time, not a fixed section. Would moving those observations with measured-direction model currents improve the initial salt distribution?

## Method

Use the previous 25 hours of native model water at five-minute resolution only. Tag the water at each usable non-excluded gauge with its point innovation and transport the tags forward using a conservative linear approximation to native mixing. Estimate at each cell the recent contact probability, time since contact and signed mean innovation. Do not inject a fresh series into any trial forecast. Compare a contact-weighted increment, a half-strength change and a section-only assimilation control at issue. Include constant tracer and zero-tag controls. Log the treatment of reservoirs, external exchange, inactive water and substeps.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Inventory is allowed to change only as an explicit, fully reconciled issue-time analysis using stations outside the eight excluded gauges. No assimilation of future data. Require identical zero-control arrays and an independent test before any promotion. Flag changed inputs, incomplete support and extrapolations.

## Results

Full and half contact-weighted updates gave mean errors of 412.82 and 422.33 µS/cm, against 433.93. Relative changes averaged −7.69% and −4.20%. Respectively 205 and 206 of 233 whole comparisons improved, and the model beat holding 108 and 104 times out of 231.

The full estimate averaged 570.84 versus 616.17 for QUAL and won 13 of 15. The smaller estimate won 12 at 587.91. Individual station windows exceeding the 5% loss limit totaled 87 and 32. Mean week-two relative changes were −4.65% and −2.55%.

## Physics

A passive tag shows where an observed discrepancy could travel. It can also spread a station-specific timing mismatch to water whose concentration was already well estimated.

## Prediction

The direction of the aggregate response is encouraging but neither magnitude passes individual protections.

## Decision

Use the flow history to infer a prior state instead of imposing every recent difference in full.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-advection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-advection-20261229.json)
