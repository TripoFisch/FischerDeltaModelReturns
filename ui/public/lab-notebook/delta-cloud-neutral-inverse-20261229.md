# Is the inverse gain simply the result of adding salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-neutral-inverse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Conserving the initial salt inventory is possible. The best broad check among those constraints uses paired additions and withdrawals.

## Question

The inverse trial can carry an extra total inventory. Does the gain survive neutral adjustments?

## Method

Keep the solution at one station day. Compare paired-inventory balancing and a volume-weighted shift on the exposed region. Also solve the adjoint problem in the subspace conserving total initial salt by removing the terminal volume response in the inverse normal equations, preserving the protected restart and checking final concentration positivity. Explicitly record the contribution of any subsequent correction for existing initialization.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Pairing the smaller of total uptake and removal improved 181 of 233 full periods and lowered mean relative error 0.243%. Strict wins stay at 10 of 15. Holding steady wins 135 of 231.

Spreading a uniform compensating shift across the exposed region caused 32 large losses. Constraining the inverse before applying a final neutral correction caused six.

## Physics

A correction to an initial state is an inventory estimate. Redistributing equal amounts between distant reaches can impose a false source or sink at a particular gauge despite global closure.

## Prediction

Keeping total inventory fixed did not recover the two additional matched wins of the ordinary inverse.

## Decision

Preserve the paired result as a conservative sensitivity and reject the two other broad redistributions.

## Limitations

Neutrality applies to the incremental change after the established restart. The earlier inventory is recorded separately.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-neutral-inverse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-neutral-inverse-20261229.json)
