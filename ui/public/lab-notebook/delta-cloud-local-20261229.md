# Does the channel-mean history explain away a point-meter offset?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-local-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Changing salt only in reaches with a recent measurement helped most cases but hurt several individual periods.

## Question

Some meters disagree with predicted conductivity near the initial time. Is the residual a real reach-wide mass offset or a local sampling discrepancy?

## Method

Reproduce the 25 h prelaunch history, using the original channel mean and a second sample at each physical station from the same verified warm-up. Compare the signed mean of matched residuals, median and difference of means. Require 20 occupied hours out of 25 and no gap longer than three hours. Apply a bounded update only to the observed stretch's own channel, testing means and medians, and a flow-length scale around the actual station where possible. Remove increments already applied by the guarded initial condition. Track concentration times volume, held stations and exact original rankings. This is the conventional comparator for dynamic trial weights.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Inventory is allowed to change only as an explicit, fully reconciled issue-time analysis using stations outside the eight excluded gauges. No assimilation of future data. Require identical zero-control arrays and an independent test before any promotion. Flag changed inputs, incomplete support and extrapolations.

## Results

The channel-mean, point and cell observations gave 420.08, 420.68 and 420.77 µS/cm against 433.93. The median point residual gave 420.56, lowering error in 198 of 233 whole comparisons. All four beat holding 103 of 231 times, versus 96 before.

Channel means won 14 of 15 against QUAL, averaging 586.34 compared with 616.17. The three other trials won 12 of 15 each. Across seven station windows these four trials worsened error by more than 5% on 38, 35, 36 and 34 occasions. The zero treatment reproduced the original.

## Physics

A meter can indicate the recent background within its reach, but extending a local discrepancy to a whole channel can exceed its physical support.

## Prediction

The matched comparison alone would conceal the remaining losses, including on supplemental November gauges.

## Decision

Reject uniform corrections across the measured reach. Keep the three sampling operators for an inverse test.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-local-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-local-20261229.json)
