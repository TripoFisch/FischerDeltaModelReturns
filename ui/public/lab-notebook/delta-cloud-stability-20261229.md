# Is the inverse-method improvement concentrated at the loudest gauges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-stability-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The modest inverse gain survives dropping any one site or date and survives the clock and amplitude tests.

## Question

With many repeated tidal samples the effective evidence can be much smaller than the sample count. Are the gains robust by site and date?

## Method

Compute paired signs and the change in conductivity error leaving out each date or meter at a time. Show magnitude of wins and losses versus QUAL on common comparisons. Stress verification by ±3% after saving predictions, and separately move only the verification clock ±15 minutes without wrapping. Keep the primary score and report failures even when a gain survives in the mean. Flag small changes rather than declaring sub-sensor accuracy.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

For the unmodified inverse, leaving out a station or date under each verification stress still lowers mean relative error 0.277–0.367%. At least 200 full periods improve for every verification setting. No period worsens by over 5%.

Over the 15 strict pairs, normal readings give mean errors 607.27 for Sturgeon and 616.17 µS/cm for DSM2. Sturgeon’s median advantage is 10.10 on its 12 wins. Its median deficit is 6.48 on three losses. The largest win and loss are 47.56 and 16.34 respectively.

A half penalty gains more overall but loses two short site tests by over 5% with a 3% downward shift. Small nominal changes deserve caution.

## Physics

A phase shift or calibration uncertainty can affect local decisions. The ordinary inverse is less sensitive than its amplified version.

## Prediction

Most matched cases improve a little. The last reading still beats the inverse on 135 of 231 full-period comparisons.

## Decision

Keep the ordinary inverse as the comparison point for broader tests. Leave current release behavior unchanged.

## Limitations

Delete-one ranges and deliberate perturbations are sensitivity checks. They are not confidence intervals.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-stability-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-stability-20261229.json)
