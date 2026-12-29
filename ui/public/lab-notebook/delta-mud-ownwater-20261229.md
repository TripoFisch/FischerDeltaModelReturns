# Where does the unclassified water replacing Cygnus and Sunrise start?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-ownwater-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Channel 470 supplies the largest first-day contribution at Cygnus. By day 14 the common larger channel 522 leads at both gauges.

## Question

After a day, roughly three quarters of the modeled water at Cygnus began outside the two nearby routes.

## Method

Use the transpose of the same pointwise parcel transfer to attribute the 1, 3, 7 and 14 day daily samples back to individual source reaches and first entry volumes from outside the tracked graph. Use the final available samples on November 19. Sum mass by source and age, check against forward probes through the seven original labels and preserve conservation with a separate unknown term. Check branch ownership against physical maps.

## Measured

No claim about an actual water parcel measured in the marsh. Require numerical agreement between forward and adjoint tagged contributions to 1e-7 and total support of one including unresolved entries. No model change.

## Results

On day one 49.5% of the tracer response at Cygnus comes from initial water in channel 470, 19.7% from 474 and 19.6% from 465. At Sunrise the largest contributions are 463 at 25.3% and 476 at 17.4%.

On day 14, 522 contributes 6.2% at Cygnus and 7.4% at Sunrise. No individual initial reach dominates late. The largest discrepancy against the forward labels is below 2 × 10⁻¹⁵.

## Physics

Each meter draws on a different parcel history at first. Within two weeks information from much farther away can matter more than the local start.

## Prediction

A diagnostic fitted to no observations. The inverse uses full modeled flow for attribution after the event.

## Decision

Map 470 and the mouths feeding it. Keep post-launch influence maps out of forecast initialization.

## Limitations

Weights describe provenance in an advective calculation with simplified junctions. They do not establish causation for the salt error.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-ownwater-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-ownwater-20261229.json)
