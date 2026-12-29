# Can the meter phase error survive a bad clock?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-latency-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Averaging three plausible clocks cannot repair an unknown timestamp error.

## Question

The rare loss after moving history a quarter hour warns against a correction driven by one sample.

## Method

Compute the calibration three times, with timing offsets −15, 0 and +15 minutes applied solely inside pre-issue data. Average the three transfers or shrink only the derivative term according to their spread. Test on the original and previously shifted start histories. Retain unaltered post-issue verification stamps and the three-day fit. Never estimate a lag from the later period.

## Measured

Require same support and controls as the preceding test. Count eligible site-starts with 24 readings or more. Report the full set, both weeks and the last day. No region-wide relaxation for a few wins. No use of subsequent gauge readings at issue. This is a historical reconstruction only.

## Results

With unshifted inputs the three-clock mean gave 117.77 m³/s versus 117.80 for the strict fit and 265.82 for unmodified flow. Shrinking the derivative by disagreement gave 120.62.

An early quarter-hour error still had a worst full-period loss of 30.86% under averaging and 18.70% under shrinkage. The latter won 24 of 24 under a late clock, at 167.64 m³/s.

## Physics

A consistent time shift biases all three fits in the same direction.

## Prediction

The asymmetric loss remains too large for unseen timekeeping errors.

## Decision

Reject both automatic clock fixes. Keep exact UTC and require independent support for a timing change.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-meter-latency-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-meter-latency-20261229.json)
