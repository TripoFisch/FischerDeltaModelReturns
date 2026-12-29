# Can pressure balance around a loop preserve salt supply?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-loop-pressure-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Balancing tidal currents around closed paths reduced discharge errors but worsened net transport.

## Question

A longer friction path improved Threemile discharge but harmed salt elsewhere. Does the tidal component of that loss help if a pressure correction must circulate on closed paths?

## Method

Create a conservative first-order correction on the native ordinary-channel cycle space after issue. Preserve every nodal balance, every channel storage change, boundary, gate opening and supplied source. Use calibrated roughness, existing volume and median representative wetted perimeter from supplied section curves. Apply the additional mapped-path Manning head on 309 and 310 only to deviations from the prior 25-hour discharge. Use inertia plus linearized Manning impedance on every branch. Compare one-step projection and a relaxation retaining the preceding circulation in momentum. No future flow in the running mean. Independent check of zero stress, trees, dissipation and transport closure.

## Measured

Require signed work against imposed stress for a static solve and positive dissipation for the dynamic solve. Require median Threemile flow error reduction, no larger departure from the observed signed volume on most dates, no fewer full or first-five-day QUAL wins, and every original broad check. These are consistency diagnostics. Any survivor must also work in a coupled water solve. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The one-step pressure calculation reduced median discharge RMSE from 220.30 to 213.67 m³/s. It reduced mean station-relative conductivity error by 0.063% but increased the absolute signed-volume error on every start.

Carrying the prior circulation lowered discharge RMSE to 184.38 m³/s, but only two dates passed the signed-volume check. One day-14 loss exceeded 5%.

## Physics

The cycle basis preserves every node and channel storage change. This linear response keeps the original surface elevations.

## Prediction

The one-step calculation passed the broad conductivity rules yet failed its volume test.

## Decision

Reject the tide-only adjustment. Test the complete velocity and the residual current.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the tide-only adjustment. Test the complete velocity and the residual current.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-loop-pressure-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-loop-pressure-20261228.json)
