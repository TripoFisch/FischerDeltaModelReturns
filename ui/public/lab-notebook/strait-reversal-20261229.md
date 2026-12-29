# Does a closer water-level forecast improve the direction of the current at Martinez?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/strait-reversal-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A better tide predicted the direction of the current more often while making the local velocity error larger.

## Question

Does a closer water-level forecast improve the direction of the current at Martinez?

## Method

Record the flood-oriented discharge and cross-sectional area at the east end of the strait with each 900-second hydraulic step. Interpolate only the modeled depth-average velocity to the actual meter minute. Do not move, smooth, resample or interpolate measured current. Use both the original extension and each geometry and weather treatment from the two-shore study.

Use the original extended route as the comparison for geometry changes, then each unchanged hydraulic parent for its own weather variant. Keep the NOAA published current at the native minute as a nominal reference only. Compare any 35-day sensor-trained baseline on its own supported starts with the same target coverage.

## Measured

Use hourly subsamples at their actual meter clock from the side-looking Martinez profiler, s06010 bin 16. Compute the signed component on the repository’s 60° flood axis. The meter is at the southern pier, about 1.15 km from the fixed model section. Its beam range does not establish a depth. Report velocity errors against that component as a diagnostic, without a model win or a whole-section observation claim.

Use the same 25 water-level dates, including the separate shifted set. Require at least 70% of observed hours and at least four supported starts per year. Score point-projected RMSE, signed bias, MAE and wrong direction when the observed speed on the flood axis exceeds 0.1 m/s. Use a delayed measurement start only for methods consuming recent point velocities, and compare those methods on separately matched starts. The primary trial concerns a hydraulic current calculated without current observations. Report all outages and explicitly withhold support for incomplete arms. Require 1% or more whole-run and second-week improvement in both years, no first-48-hour or last-day increase and no increase in wrong direction over the full period.

## Results

At the Martinez pier the mapped route raised the 14-day signed velocity error from 27.35 to 38.80 cm/s in 2023 and from 29.18 to 40.83 cm/s in 2024. Five and twelve windows met the observation requirement.

Wrong directions above 10 cm/s fell from 6.24% to 5.27% and from 5.97% to 5.66%. Adding atmospheric pressure left most of the velocity discrepancy.

## Physics

The section average and side-looking beam have different spatial support. The meter samples near one shore, about 1.15 km from the modeled endpoint.

## Prediction

No raw hydraulic variant met both seasonal current tests. The nominal published current lacks an aligned beam depth.

## Decision

Reject a direct point-velocity substitution. Test local gradients and the response of the individual instrument.

## Limitations

The gauge location and measurement support differ from the hydraulic sections. Velocity errors against a side-facing beam cannot validate section discharge. Two prior years and one reduced corridor do not establish regional transfer.

Historical measurements can have been revised. First receipt is unverified. No deployment.

## Reproduction

Use the supplementary replay guide with the original station, terrain and forecast receipts. Check paired support and timing in the registered plan before reading the reported comparisons.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a direct point-velocity substitution. Test local gradients and the response of the individual instrument.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/strait-reversal-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/strait-reversal-20261229.json)
