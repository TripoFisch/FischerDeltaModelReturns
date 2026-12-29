# Does the finite length of each instrument cell bias the 6-hour response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-renew-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Changing the time a reading represents based on passing volume made little difference to a five-minute update.

## Question

A slow observed relaxation acts for one five-minute step even if readings arrive every 15 minutes. Flowing water sees that influence for a much shorter time.

## Method

At each reading replace the Eulerian contact time with the time for one local volume to pass, limited by elapsed sampling time. Compare a fixed 15-minute duration, a 5-minute upper bound, local channel storage per unit length divided by throughflow, and the signed end flow closest to the instrument. Clamp near slack. Repeat against predictions from the same unshifted water.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Of 17,626 original observations across the six starts, a throughflow limit shortened 6,624 fifteen-minute contacts, the nearest end shortened 6,739 and a five-minute cap bound 457 below five minutes.

Using a fixed fifteen minutes gave 431.11 µS/cm. At most fifteen minutes using mean transfer or the nearer end both gave 431.62. Each failed three windows. The five-minute case gave 432.89, within 0.002 of the original half-tide response, with no nominal failure.

## Physics

Local residence can bound how much of one cell an observation represents. It does not supply observations between two timestamps.

## Prediction

The smallest bounded interval is indistinguishable in regional performance from the previous short step.

## Decision

Retain the five-minute benchmark and evaluate continuous paths separately.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-renew-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-renew-20261229.json)
