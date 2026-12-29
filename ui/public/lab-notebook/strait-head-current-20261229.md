# Can a pressure-gradient calculation infer flow with no current meter history?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-head-current-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A local pressure-gradient calculation could not recover the measured velocity at Martinez.

## Question

Can a pressure-gradient calculation infer flow with no current meter history?

## Method

Use the recent mean offset at each gauge and the 2022 astronomical tide to infer level along the channel from Martinez to Port Chicago. Refer the two series to NAVD88. Use the independently measured channel length, average depth and C100C friction. Integrate acceleration g times the instantaneous head difference divided by mapped length. Oppose it with the quadratic Manning term based on the hydraulic depth approximation. Use the same two-day forcing before the forecast for spinup, and RK4 at a one-minute step. Verify at half the time step. No current target enters prediction.

First alternative omits inertia and computes the instantaneous steady velocity. The second adds an entrance correction for local storage, proportional to reach length times mean surface rise rate divided by twice mean depth. Reconstruct the predicted hourly stages to integration points using cubic splines. Never interpolate observed targets. Compare the signed velocity and direction to the original extended route, on the same clocks. The slope includes a persistent hydraulic component as well as tide. Do not center the pressure signal using later observations.

## Measured

Use hourly subsamples at their actual meter clock from the side-looking Martinez profiler, s06010 bin 16. Compute the signed component on the repository’s 60° flood axis. The meter is at the southern pier, about 1.15 km from the fixed model section. Its beam range does not establish a depth. Report velocity errors against that component as a diagnostic, without a model win or a whole-section observation claim.

Use the same 25 water-level dates, including the separate shifted set. Require at least 70% of observed hours and at least four supported starts per year. Score point-projected RMSE, signed bias, MAE and wrong direction when the observed speed on the flood axis exceeds 0.1 m/s. Use a delayed measurement start only for methods consuming recent point velocities, and compare those methods on separately matched starts. The primary trial concerns a hydraulic current calculated without current observations. Report all outages and explicitly withhold support for incomplete arms. Require 1% or more whole-run and second-week improvement in both years, no first-48-hour or last-day increase and no increase in wrong direction over the full period.

## Results

Integrating the momentum equation gave 36.74 and 39.79 cm/s error in the two years, compared with 27.35 and 29.18 cm/s for the earlier route.

Instantaneous balance gave 51.23 and 52.44 cm/s. Allowing water storage gave 35.59 and 38.58 cm/s. Halving the one-minute step changed velocity by less than a millionth of a metre per second.

## Physics

The two gauges determine a head gradient across a reach. That quantity alone cannot supply the velocity at the pier sampled by this side beam.

## Prediction

Both alternatives missed the 14-day skill and direction criteria. Time-step error cannot explain the discrepancy.

## Decision

Reject this standalone pressure-to-pier predictor. Leave direct reach discharge validation open.

## Limitations

The gauge location and measurement support differ from the hydraulic sections. Velocity errors against a side-facing beam cannot validate section discharge. Two prior years and one reduced corridor do not establish regional transfer.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject this standalone pressure-to-pier predictor. Leave direct reach discharge validation open.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-head-current-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-head-current-20261229.json)
