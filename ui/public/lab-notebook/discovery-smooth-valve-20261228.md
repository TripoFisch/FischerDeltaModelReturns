# Can a continuous transition solve the one-way law without leakage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/discovery-smooth-valve-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Both alternatives restored layout stability, but only the direct head test also passed the direction check.

## Question

Are the nonlinear equation and local conditioning responsible for the cutbacks?

## Method

Two alternatives use the same unmodified network, data and gate rules. First solve the zero of a + b − hypot(a,b) for dimensionless permitted discharge a and pressure gap b at 1 metre scale. Second select the active residual by sign of the instantaneous head, preserving the existing derivative floor. Compare unmodified and closed geometries and the endpoint flux sign. Check the two-direction case is unchanged. Keep every failed solve and subdivision.

## Measured

Use the same gates as discovery-bay-valve. If the null and physical gates pass, compare all starts against holding and DSM2, including magnitudes. A numerical cure alone is a research result. Reject smoothing that permits reverse flow. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The norm equation left 246 endpoints with reverse discharge beyond the 1e-9 m³/s floor. No endpoint failed the looser normalized residual threshold.

Selecting by contemporaneous pressure produced no forbidden endpoint in the six original runs. Both alternatives passed all six layout tests.

## Physics

A small normalized residual does not prove the permitted direction at every endpoint.

## Prediction

Neither alternative passed the original full-network mean error criterion.

## Decision

Reject the norm approach at this tolerance. Retain the head test as a numerical cross-check only.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the norm approach at this tolerance. Retain the head test as a numerical cross-check only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/discovery-smooth-valve-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/discovery-smooth-valve-20261228.json)
