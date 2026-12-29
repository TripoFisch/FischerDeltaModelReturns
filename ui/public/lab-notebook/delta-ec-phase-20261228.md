# Does mistiming masquerade as a missing volume of salt?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-phase-20261228.html) · Delta salinity · 2026-12-28 · completed

Accounting for a mistimed front lowered mean error modestly on the standard dates.

## Question

A front arriving out of phase can look like an error in starting salt even with the correct background.

## Method

Use the observed minus modeled discrepancy over the preceding 25 hours with the existing restart subtracted. Regress on model slope per hour at all valid pre-issue observations, giving hours equal weight. Constrain the linearized phase shift to one hour either way. Use central half-hour differences within history. Apply the existing sensor allowance to the fitted constant. Compare that signal directly, its common part with the original signal, and the common part weighted by signal squared over signal squared plus residual variance. Keep the original surviving-trajectory mean triangle.

## Measured

Use delta-moving-water-weights including both QUAL horizons and the seven windows, applied jointly with delta-ec-phase-contrast. Never shift verification observations or change clock times.

## Results

The synthetic case recovered a 0.67 hour timing term and a 114 µS/cm offset. Using the fitted offset, using only its overlap with the earlier estimate and also weighting that overlap by reliability reduced mean relative error 0.388%, 0.386% and 0.325%.

All three qualified on the nominal 43-station checks. The largest loss across leads fell from 4.22% for the first two to 2.91% with the variance weight.

## Physics

The derivative is a local approximation for arrival error. It does not establish that an instrument is out of phase.

## Prediction

The change survived nominal comparisons only.

## Decision

Check sensitivity before accepting the apparent gain.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Check sensitivity before accepting the apparent gain.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-phase-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-phase-20261228.json)
