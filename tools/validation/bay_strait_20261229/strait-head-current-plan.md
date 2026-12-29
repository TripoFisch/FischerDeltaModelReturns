# Can a pressure-gradient calculation infer flow with no current meter history?

Can a pressure-gradient calculation infer flow with no current meter history?

## Design

Use the recent mean offset at each gauge and the 2022 astronomical tide to infer level along the channel from Martinez to Port Chicago. Refer the two series to NAVD88. Use the independently measured channel length, average depth and C100C friction. Integrate acceleration g times the instantaneous head difference divided by mapped length. Oppose it with the quadratic Manning term based on the hydraulic depth approximation. Use the same two-day forcing before the forecast for spinup, and RK4 at a one-minute step. Verify at half the time step. No current target enters prediction.

First alternative omits inertia and computes the instantaneous steady velocity. The second adds an entrance correction for local storage, proportional to reach length times mean surface rise rate divided by twice mean depth. Reconstruct the predicted hourly stages to integration points using cubic splines. Never interpolate observed targets. Compare the signed velocity and direction to the original extended route, on the same clocks. The slope includes a persistent hydraulic component as well as tide. Do not center the pressure signal using later observations.

## Evidence and decision

Use hourly subsamples at their actual meter clock from the side-looking Martinez profiler, s06010 bin 16. Compute the signed component on the repository’s 60° flood axis. The meter is at the southern pier, about 1.15 km from the fixed model section. Its beam range does not establish a depth. Report velocity errors against that component as a diagnostic, without a model win or a whole-section observation claim.

Use the same 25 water-level dates, including the separate shifted set. Require at least 70% of observed hours and at least four supported starts per year. Score point-projected RMSE, signed bias, MAE and wrong direction when the observed speed on the flood axis exceeds 0.1 m/s. Use a delayed measurement start only for methods consuming recent point velocities, and compare those methods on separately matched starts. The primary trial concerns a hydraulic current calculated without current observations. Report all outages and explicitly withhold support for incomplete arms. Require 1% or more whole-run and second-week improvement in both years, no first-48-hour or last-day increase and no increase in wrong direction over the full period.

## Calendar and protection

Standalone research alongside Sturgeon 2.1.3 (d4fb95ab) on public NOAA records. Use January 1 through December 28 of 2022 for fitting. For development use February through October 2023. Guard the 2024 targets until the stated transfer test is registered and locked. All dates in UTC. Do not access 2021, 2022-12-29 through 2023-01-31, November–December 2023, 2025 or later records. Leave the C97 extreme and calm tests, the Delta reserve and the private runner data alone.

A simulated issue limits observations by measurement time. Historical NOAA records provide no reliable first-receipt time here. Mark all reconstructed starts as such. Tidal predictions retrieved today are a published harmonic reference, without proof of issue vintage. The only eligible cycle-specific external forecasts are the forecast files from the matching NOAA SFBOFS cycle. Never substitute a later cycle, a nowcast, a nearby station, or data beyond the rival's reach. Date, position, depth, datum, units, missingness and file identities must remain auditable. No change to live parameters, production data, deployment or existing scores.

## Limits

The gauge location and measurement support differ from the hydraulic sections. Velocity errors against a side-facing beam cannot validate section discharge. Two prior years and one reduced corridor do not establish regional transfer.
