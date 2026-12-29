# What does the Bay miss between hourly crossing inputs?

Can a precomputed linear response preserve the full quarter-hour model signal and reduce timing errors at reversals?

## Design

The original model series contains 15 minute input while the Bay operator was tested on hourly samples. Freeze the uniform transport correction from the earlier study. Use every interior quarter hour and half hour between the initial and last sampled hour in the archived December interval as additional operator checks. Previous records cover the hourly responses and all input flow statistics. These are interpolation checks on known model data, not a forecast holdout.

Compare linear interpolation of both hourly velocities and hourly channel targets against the recorded native target. Build the response of every old and new crossing to a unit flow by one independent basis solve per crossing using the production correction at unchanged mean level. Apply this basis to every native target at each finer time. Check linearity at all earlier whole hours and compare separately to an uncompressed direct production solve on the first, middle and last complete hour’s three intermediate samples. Test both original and full geometry. Keep the refined shoreline sensitivity if feasible.

Use exact crossing labels and signs, the same legacy contact order, same wet areas and no pre-fit from the later observations. Measure section-flow RMSE, point sign, near-slack and larger-flow reversal counts, disagreements with the direct operator, number of required steady solves and memory. Compare the full-precision launch options after both the original velocity interpolation and reconstruction at the preserved quarter-hour forcing.

## Evidence and decision

Require peak discrepancy from full operator below 10⁻⁵ m/s per component at all direct checks. Require target flow error below 0.0001 m³/s plus 0.00001 of target, and no introduced stronger-flow sign errors. Do not use a stationary basis on a varying depth without a separate test.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

The depth and forcing in this experiment are controlled. Ocean currents, frictional adjustment to the new transport, nonlinear wetting and wind are absent. A linear basis is an operator diagnostic only.
