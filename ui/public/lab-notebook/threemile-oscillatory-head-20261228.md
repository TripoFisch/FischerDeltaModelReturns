# Can unsteady resistance vanish in steady flow?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-oscillatory-head-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Removing a moving background from the pressure loss still affected net transport.

## Question

A sea-tide correction improved local currents but retained a mean circulation. Can we retain the mapped loss only during acceleration and deceleration?

## Method

Compute signed friction head from full velocities. Subtract a causal exponential low pass of the signed velocity product using the M2 inverse angular frequency as its response time. Test zero lag-response memory in the projected circulation, then carry circulation inertia, then include extra mapped acceleration. Initialize with the prior tidal day and use earlier values alone for the filter. Keep the unaltered water supply and the original storage geometry.

## Measured

Repeat threemile-steady-head, including four improved signed volumes, lower discharge RMSE and lower QUAL mean with no lost wins, direction, closure and all-site screens. Check exact zero forcing for a constant velocity. No adoption without an online, coupled test. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Carrying the circulation reduced median discharge RMSE to 195.83 m³/s, won 17 QUAL comparisons and 97 against holding, but worsened all six signed-volume errors.

A single step improved one volume. Adding mapped inertia improved none and the largest full-period salt loss reached 6.47%.

## Physics

Filtering head does not remove the slow component of the resulting current when resistance varies over a tide.

## Prediction

No method cleared the combined transport and station screens.

## Decision

Reject the three unsteady loss models.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three unsteady loss models.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-oscillatory-head-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-oscillatory-head-20261228.json)
