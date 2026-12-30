# Do differences survive unresolved water labels?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-bounds-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The nominal improvement over the older shoreline can reverse under disagreement between the water indicators.

## Question

If the satellite tests disagree or some pixels are unobservable, how large could a shoreline gain or loss actually be?

## Method

Use the already declared primary, graph with flow fallback, area-limited estimate and nominal stage ribbon against connected terrain and prior contact on the reach and downstream corridor. Retain all paired decisions. For each date count differences in binary decisions only. A shared model decision contributes zero to the error difference under either true state. If the models differ, the measured state gives a gain of one or a loss of one.

Use three successive uncertainty sets. First require agreement between all three optical indicators on the original common support. Then require agreement away from the scene-class boundary. Finally allow the same ambiguity and every missing classification anywhere on the evaluated map. Each uncertain differing decision can change the score by one in either direction. Compute exact lower and upper bounds. Also report earlier versus later dates, broad and ordinary groups and remove one entire most favorable date.

Check against exhaustive assignment of all unknown points on small synthetic masks, symmetries under exchanging candidate and baseline, and equality with the primary nominal totals saved before this diagnostic. No imputation, parameter adjustment or altered operational coverage.

## Measured

Only call an advantage robust when the entire ambiguity interval and worst single-date removal remain positive on both reach and downstream corridor. Report the difference between evidence on clear pixels and total uncertainty from missing support. Do not interpret these bounds as probability intervals.

## Results

Across later reach dates the correction saved 2,834 errors on nominal labels. Changing only samples with conflicting labels can move the result between 48 more errors and 3,438 fewer. Including obscured and missing samples extends this to 4,807 more through 6,947 fewer.

The lower corridor improvement of 138 remained between 96 and 166 on label conflicts. Allowing cloudy edges made a loss of 48 possible. Adding all missing samples increased the possible loss to 134.

Against direct terrain the nominal reach gain was 50,027. Even the broad uncertainty interval favored the candidate by at least 11,065, but removing one favorable date allowed 7,107 extra errors. The interval routine matched exhaustive enumeration for 512 configurations with eight assignments each.

## Physics

Only samples on which the two methods disagree can affect the difference in their error counts. Giving each uncertain sample to either method provides a rigorous limit for that sample set.

## Prediction

The study uses observed conditions or field sections to test a mechanism. It does not measure an issued forecast or performance against a competitor.

## Decision

Retain the prior contact treatment as the comparison. The finer correction cannot be promoted from the present observations.

## Limitations

The three indicators share one sensor and can all be wrong. Worst-case assignment may be physically pessimistic. This sensitivity can identify uninformative measures but cannot validate an unobserved truth.

These are extreme assignment bounds, not confidence intervals. Agreement between two optical tests and the delivered class can still conceal a shared bias.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_channels_20261230/verify216.py STUDY_CACHE EARLIER_ROOT MODERATE_CACHE CHANNEL_CACHE with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T17:17:50.908730+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T17:31:03.696956+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-channels-bounds-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-channels-bounds-20261230.json)
