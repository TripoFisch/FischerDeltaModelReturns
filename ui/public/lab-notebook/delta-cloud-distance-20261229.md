# Does the distance moved by the tide matter more than the reach label?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-distance-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A long travel footprint improved some large errors at the expense of many smaller ones.

## Question

A fixed stretch can be short relative to an ebb excursion and long relative to a sluggish marsh. Can local tidal range set the spatial extent of a starting correction?

## Method

Build water-only distances between native cell centers on the channel graph. Use the median cumulative forward and reverse excursions estimated from the prior 25 hours of actual modeled discharge and wetted section at each gauge. Compare a symmetric Gaussian footprint with separate peak-to-trough and gross turnover scales, plus a short-range no-junction option. Exclude disconnected storage and use a bounded overlapping weighted average. Preserve the zero-change control and verify recovered station footprints.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Inventory is allowed to change only as an explicit, fully reconciled issue-time analysis using stations outside the eight excluded gauges. No assimilation of future data. Require identical zero-control arrays and an independent test before any promotion. Flag changed inputs, incomplete support and extrapolations.

## Results

The tidal-excursion rule gave 409.58 µS/cm and won 126 of 231 against holding. The gross travel rule averaged 432.31 and won 97. Restricting the influence to one channel gave 420.93 and won 103. The control was 433.93 and won 96.

Using gross distance, average relative error increased by 55.75% while mean absolute-unit RMSE fell slightly. It won only eight of 15 QUAL comparisons. The three alternatives violated the site limit in 351, 547 and 34 station windows. Restored maximum losses exceeded 250% for the two cross-channel alternatives.

## Physics

Gross distance counts water repeatedly traveling back and forth. It does not establish which branch received it.

## Prediction

Distance alone spreads the influence too far. Aggregate error in physical units can hide severe losses at fresher sites.

## Decision

Reject the three distance-only influence rules.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-distance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-distance-20261229.json)
