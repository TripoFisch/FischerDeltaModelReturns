# Can the inferred correction respect the instrument’s spatial footprint?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-channels-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Using a whole channel instead of a point does little to change the average gain in this initialization test.

## Question

The inverse calculation observes a cell even when a station samples an interpolated value or a surrounding channel.

## Method

Keep the unit penalty and exact timestamp mask. Test the actual local cell innovation, the channel-average innovation and a reach-mean observation operator with the corresponding channel-average innovation. Contrast the original point mapped to one cell. Demand a numerical transpose check. Examine any mismatch in the native interpolated point sampler separately.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

The point, containing-cell, mean-to-point and mean-to-channel cases lowered average relative error by 0.336%, 0.335%, 0.335% and 0.337%. Each won 12 of 15 on the matched five-site comparison, 16 of 21 on the wider one and 96 of 231 against holding.

The mean-to-channel estimate averaged 607.14 versus 607.27 µS/cm for the point analysis. Corresponding week-two gains were 0.219% and 0.215%. The small ordering does not establish an advantage.

## Physics

A channel mean and point measurement need different spatial weights. The transpose and cell volumes were checked separately.

## Prediction

All three alternatives pass the original exposure checks. None changes the number of held-reading wins.

## Decision

Keep location metadata and sensitivity calculations. Do not relabel a gauge as a whole section.

## Limitations

Network information at a gauge remains coarser than its sampling volume.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-channels-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-channels-20261229.json)
