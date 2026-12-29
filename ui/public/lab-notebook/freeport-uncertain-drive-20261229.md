# Does allowing uncertain gauges improve transfer without implausible head?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-uncertain-drive-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Allowing uncertainty in the pressure response did not rescue a missing gauge.

## Question

Four exact constraints force the network to absorb every local difference, even one caused by an instrument or location.

## Method

With the same linearized response, penalize pressure in units of modeled pre-issue tidal drag and local acceleration head. Measure discrepancy in units of 3% and 10% of prior tide amplitude. Bound using past tide only. Include estimates with one missing meter at a time. Reject rather than retune if influence crosses the previous physical limits.

## Measured

Include zero forcing and sealed box checks. Keep the same four gauges, pre-issue cutoffs and exclusions, include the original prior in every comparison. No extra water or imposed future observations. Close volume to at most 1e-6 of gross flux and keep finite free-surface changes smaller than the measured tidal range and response current below the earlier screen at every channel. Compare site, date, week, day 14, derivative timing, omitted station and peak demand. Strictly diagnostic before any transport replay. No deployment.

## Results

With 3% nominal uncertainty the fitted discharge estimate improved every site-start from a mean of 265.82 to 178.35 m³/s. Omitted-location error was 265.87 with six losses over 5%.

At 10% uncertainty the corresponding numbers were 204.51 and 267.93. The maximum additional elevation dropped from 0.350 m to 0.145 m. A missing meter still suffered a 6.7% loss.

## Physics

Less forcing requires a smaller pressure difference but may no longer match the observed tidal phase. The two uncertainty levels are stress assumptions.

## Prediction

Neither treatment transfers safely. This projection is linearized and has no validated concentration response.

## Decision

Reject as a forecast operator. Preserve the separate pressure and missing-meter tests.

## Limitations

The amplitudes bound the sum of two constituents. The correction is imposed on a historical simulation. Its harmonic pressure balance is separate from verification of any nonlinear hydraulic trajectory.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-uncertain-drive-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-uncertain-drive-20261229.json)
