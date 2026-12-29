# Can the missing November gauges judge an unchanged earlier prediction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-restored-verification-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A later frozen archive lets us check 17 more gauges without rerunning or changing the original forecast.

## Question

The Nov 19 snapshot has no series for 18 of the 43 mapped stations. Can independent verification recover some of them without leaking information into the model?

## Method

Keep the last sparse-case forecasts and original ratings byte-identical. Use the later frozen Dec 4 package for verification only, keyed by source, site, parameter, unit and UTC at exact quarter hours strictly after the original launch, up to 332 hours. Preserve every originally recorded reading. Compare overlapping values and report conflicts, newly covered station periods and the measured errors on the additional support separately. Never invent a hold value for a station unavailable at issue. Keep results separate from the official six-period mean. Where needed compare with raw public CDEC JSON retrieved separately under the same steps.

## Measured

Require an explicit uncertainty flag for provisional revisions, 24 valid readings, aligned units and timestamps, no new input to forecasts and no movement of original records. Only promote a verification procedure after independent timestamp checks. No forecast promotion from changing the score mask.

## Results

Across the November 19 window, 17,579 readings were common to the two stored packages. Every value agreed. The later archive supplied 31,212 additional readings at previously missing timestamps.

The later archive supports 42 stations versus 25 in the original. The 17 additional locations averaged 268.09 µS/cm RMSE on their available archived readings. Their later full-service comparison is recorded separately.

The original 13 of 25 wins against holding remain unchanged on the original set. There is no legitimate original held reading at any of the newly recovered 17 stations.

## Physics

The source, units and timestamps support adding independent verification. No reconstructed value entered the start state.

## Prediction

Additional data expose errors that were previously invisible. A new average over different sites does not demonstrate improvement.

## Decision

Retain later verification as a supplemental experiment screen. Preserve the official historical mask and the original forecasts.

## Limitations

The later package provides incomplete coverage during some parts of the final window. The two archives may share the same upstream source.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-restored-verification-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-restored-verification-20261229.json)
