# What does the Bay miss between hourly crossing inputs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/passage-cadence-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

At constant depth a 31-response basis recovered all 30 direction changes lost by hourly interpolation at the 2,700 intermediate opening checks per grid.

## Question

Can a precomputed linear response preserve the full quarter-hour model signal and reduce timing errors at reversals?

## Method

The original model series contains 15 minute input while the Bay operator was tested on hourly samples. Freeze the uniform transport correction from the earlier study. Use every interior quarter hour and half hour between the initial and last sampled hour in the archived December interval as additional operator checks. Previous records cover the hourly responses and all input flow statistics. These are interpolation checks on known model data, not a forecast holdout.

Compare linear interpolation of both hourly velocities and hourly channel targets against the recorded native target. Build the response of every old and new crossing to a unit flow by one independent basis solve per crossing using the production correction at unchanged mean level. Apply this basis to every native target at each finer time. Check linearity at all earlier whole hours and compare separately to an uncompressed direct production solve on the first, middle and last complete hour’s three intermediate samples. Test both original and full geometry. Keep the refined shoreline sensitivity if feasible.

Use exact crossing labels and signs, the same legacy contact order, same wet areas and no pre-fit from the later observations. Measure section-flow RMSE, point sign, near-slack and larger-flow reversal counts, disagreements with the direct operator, number of required steady solves and memory. Compare the full-precision launch options after both the original velocity interpolation and reconstruction at the preserved quarter-hour forcing.

## Measured

Require peak discrepancy from full operator below 10⁻⁵ m/s per component at all direct checks. Require target flow error below 0.0001 m³/s plus 0.00001 of target, and no introduced stronger-flow sign errors. Do not use a stationary basis on a varying depth without a separate test.

## Results

On the original layout the six new openings had 9.91 m³/s flow RMSE when hourly velocities were interpolated. Rebuilding from the actual quarter-hour targets reduced it below 0.000003 m³/s. Each grid had zero discharge tolerance failures after reconstruction.

At the adaptive entry, interpolation missed 30 signs out of 2,700 including one of 2,475 stronger-flow checks. After applying both native timing and the corrected local profile each count was zero. At the same point the uncorrected reconstructed field still missed 397 original-grid signs.

The largest component error against full solves on all 151 hours and nine intermediate times was below 0.0000002 m/s across the three layouts. Storing every response in double precision took 4.18 MB for the original grid and 26.60 MB for the full grid.

## Physics

At fixed wet geometry the correction responds nearly linearly to prescribed volume flux. The basis can recover faster changes if the original fine-time forcing is retained. It cannot reconstruct a forcing series from hourly samples alone.

## Prediction

These are interpolation errors against known model forcing in still water at mean depth. No external forecast, true current profile or change in depth was tested.

## Decision

Carry this as a computational candidate. Challenge it against time-varying water depth, nonzero ambient currents and actual particle motion before testing any operational replacement.

## Limitations

The depth and forcing in this experiment are controlled. Ocean currents, frictional adjustment to the new transport, nonlinear wetting and wind are absent. A linear basis is an operator diagnostic only.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Carry this as a computational candidate. Challenge it against time-varying water depth, nonzero ambient currents and actual particle motion before testing any operational replacement.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/passage-cadence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/passage-cadence-20261229.json)
