# Can a gauge-only tidal forecast beat both persistence and hydraulic salinity on a 14-day clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tideforecast-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A fading earlier tide improves the gauge-only forecast but still misses the larger salinity changes.

## Question

A successful short local pressure forecast need not carry over to a drifting salinity front. This independent comparator tests what the hydraulic model adds.

## Method

Using only public pre-issue salinity from the seven-day warmup, require 75 percent of hourly slots, at least one in the last three hours and full historical timing. Freeze the mean, two solar harmonics and two lunar-day harmonics separately. Compare an exact lagged day, 25-hour mean, bounded two-harmonic fits, and their daily mean plus a three-day decaying component. Evaluate all models on common valid clocks. Keep the eight gauges as a separate comparator requiring their earlier histories, never used by the actual solver. Report the forecast skill by day and first five days. No future boundary observations supplied to these gauge-only methods.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

With day-repeat support 230 station launches and 290,364 matched readings remained. No disagreement with the archived last value was detected. The mean RMS errors in µS/cm were 603.8 for holding, 641.7 for repeating a day and 550.0 for the decaying lunar tide. The original hydraulic replay reached 437.8.

The fading tide beat holding at 123 sites and starts, versus 96 for the hydraulic replay. Its errors were 437.8 in the first five days, 604.7 in week two and 609.5 on day 14, against 391.9, 467.5 and 436.7 in the hydraulic replay.

The 48 omitted-gauge comparisons gave 1,108.92 holding, 1,056.25 fading tide and 818.60 hydraulic. Dropping the lag-repeat mask moved these to 1,110.63, 1,059.66 and 818.71. A new mask can change a close winner.

## Physics

A periodic model cannot predict a new freshwater flush. Its local amplitude can nevertheless carry useful short-term information.

## Prediction

Only the local methods used exclusively earlier gauge readings. The hydraulic reconstruction has a boundary-information advantage.

## Decision

Keep persistence and the earlier tide alongside the conditional reconstruction. Evaluate a local predictor separately from solver physics.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-tideforecast-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-tideforecast-20261229.json)
