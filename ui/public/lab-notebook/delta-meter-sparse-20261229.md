# Can a whole tide be estimated across repeated gaps?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-sparse-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Measuring tide over the same available samples recovered the lost flow forecasts.

## Question

An alternating three-hour outage forces the full response to revert to uncorrected discharge. How much data does it take to avoid that?

## Method

On the previous four discharge sites and six histories, reproduce the complete 72-hour calibration then compare a 25 h centered mask-normalized fit with at least 12 and at least 18 observed hours, retaining missing values. Second treatment is a harmonic projection onto a day, lunar half day and constant residual when their fit is well conditioned. Alternate 3 h gaps, one missing day and clean histories. Record gain, fallback, whole, both weeks and final day. Require complete modeled time support in the same windows.

## Measured

Require same support and controls as the preceding test. Count eligible site-starts with 24 readings or more. Report the full set, both weeks and the last day. No region-wide relaxation for a few wins. No use of subsequent gauge readings at issue. This is a historical reconstruction only.

## Results

With three hours missing every twelve, the strict fit lost all 24 calibrations. Using at least twelve observed hours inside the 25-hour mean restored all 24. Mean flow error fell from 265.82 to 119.97 m³/s. A separate harmonic projection gave 124.65.

With alternating three-hour blocks missing, the twelve-hour rule scored 122.89 and the harmonic estimate 127.66. Requiring eighteen observed hours reverted to raw flow. Removing one whole day gave 118.24 under the twelve-hour rule. All three gap schedules with that rule improved all 48 weekly comparisons and all 24 last-day checks per schedule.

## Physics

Matching the modeled and gauged background on the identical subset avoids treating missing water readings as slack flow.

## Prediction

The effect holds for the specified gaps in these four measured channels. These are artificial outages on familiar dates.

## Decision

Carry the twelve-hour rule to an independent clock check. Preserve fallback and keep hydraulic flow unchanged.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-sparse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-sparse-20261229.json)
