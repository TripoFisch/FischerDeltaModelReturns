# Can a parcel carry salinity information continuously between field observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-bridge-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Filling only short bracketed gaps gave nearly identical results whether the meter or the residual was interpolated.

## Question

Unobserved five-minute intervals interrupt the relaxed marker, weakening geometric coverage. Linear interpolation within the known pre-issue data is a different observation operator.

## Method

Bridge only valid 15-minute intervals bracketed by readings and wholly before issue. Interpolate the instrument and model discrepancy separately from their difference using the actual five-minute model values. Compare a held measurement, linear discrepancy and linearly interpolated measured conductivity. Include a full tidal length as well as a half tide. Keep blended intervals out of scoring.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Bridging eligible intervals inserted 34,310 earlier marker times. Holding left, interpolating the difference and interpolating the reading all gave 431.12–431.13 µS/cm, three nominal failures each.

Using the longer response instead gave 432.42 and no nominal loss above 5%. All three exceeded the guard under later stress at about 5.62%. Holding was beaten 98 times in 231.

No inserted value contributes to the observation count in scoring. Earlier and later stretches with incomplete brackets remain unfilled.

## Physics

Short-gap continuity changes the contact strength far more than the three interpolation laws differ.

## Prediction

The benefit is fragile to observation error.

## Decision

Withhold interpolation. Test agreement of physically reachable paths.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-bridge-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-bridge-20261229.json)
