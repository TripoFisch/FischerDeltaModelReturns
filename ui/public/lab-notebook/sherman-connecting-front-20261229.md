# Does the loss come from smoothing water on the wrong side of the island?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sherman-connecting-front-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The earliest local improvements did not survive widening the comparison.

## Question

The comparison among five connecting reaches confounds local mixing with removal of TVD advection in the main river. Can a selective donor policy keep the short-lead improvement without later salt drift?

## Method

Run three geographically defined end members, high-order elsewhere. Average 283 and 299 in the two marsh outlets only, then average 284 and 300 in the island shadow only, then average 51 in the south channel alone. Repeat as ordered pairs of subcells for the two separated routes. Include a channel-end-only alternative. Assess all six cases and the 17 supplemental sites, five-day and full comparison at common QUAL stations and all leads vs persistence. Preserve mass and the reference release stencil in all unselected channels.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

The zero-change trial reproduced the previous answer. Averaging both marsh outlets raised mean relative conductivity error by 0.018%, the ordered alternative by 0.008% and endpoint-only averaging by 0.115%. Each retained 96 wins against 231 holds and 10 of 15 against matched QUAL.

Smoothing the island shadow increased the average by 0.642%, or 0.315% with ordered subcells. Smoothing just channel 51 reduced Antioch error by 2.15% on average but cost 0.804% overall, with 127 losses exceeding 5% and two fewer wins against holding.

## Physics

A change in advective spreading at a main passage has much larger effects than the same intervention in a side passage.

## Prediction

No alternative improved both local and general accuracy. The best QUAL win counts mask lost skill at other gauges.

## Decision

Reject all selective changes. Inspect actual exchanges and changes in mean salt level.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sherman-connecting-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sherman-connecting-front-20261229.json)
