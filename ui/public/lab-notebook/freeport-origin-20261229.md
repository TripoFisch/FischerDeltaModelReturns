# What produced the week-two Sacramento inflow jump?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-origin-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The extra freshwater was already in the river forecast. Holding its last point continued the error for 92 hours.

## Question

The November 19 as-of run averages about 300 m³/s above observed flow at Freeport in week two. Is that surge present in the issued product, a persistence tail, an indexing error, or a response to later inputs?

## Method

Trace the original qext column, configuration, HDF clocks, measurement excerpt, carried-on forcing, forecast reference times and any available original issued forecast files. Separate smoothed discharge and instantaneous data. Verify that forecasts and targets have the same time and units. Compare hours 1–120, first week, second week, verified forecast end and the remaining tail. Do not extrapolate a publication or import time from a file name alone.

## Measured

Do not label this a forecast contest unless exact issue and delivery support can be established. Do not credit reconstructed forcing to the solver. Preserve original inputs and all previously reported errors.

## Results

At all 1,328 times the November 19 12 UTC product reconstructed the hydraulic input to within 0.00003 m³/s. The November 18 18 UTC alternative missed that input by 79.43 m³/s RMS.

The final direct hour was 240. The 25-hour filter continued to change for about 12 hours more. The final supplied flow was 591.34 m³/s. Against centered observations, first-week mean bias was −15.66 m³/s and second-week bias +298.50 m³/s. Week two had 652 complete centered comparisons.

The net excess was 175.16 million m³ on those week-two timestamps, including 99.02 million m³ after hour 240. The pre-cutoff error is material even with a perfect continuation.

## Physics

The rise predates the endpoint. The smoothing window explains the later apparent end of the forecast.

## Prediction

The file timestamp is 16:19:56 UTC, more than four hours after the nominal launch. This is a reconstruction with a later source file. It cannot count as a strict as-issued forecast.

## Decision

Keep the original result, label it by source support, test earlier issues and pass the freshwater error downstream as an isolated perturbation.

## Limitations

The last four centered targets lacked full measurement support. Later USGS downloads provide verification and earlier measurement timestamps, without a historical receipt guarantee.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-origin-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-origin-20261229.json)
