# What happened to the missing net water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-steady-head-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Applying the full current loss helped both the tide and the net flow, yet damaged salinity.

## Question

A tide-only correction reduced discharge RMS but biased net transport further in the wrong direction. Does applying the mapped loss to the complete velocity recover both?

## Method

Use original loop-pressure geometry, not measured flows, to compare a full signed quadratic loss without subtraction of the mean, a one-step pressure projection of that loss and a dynamic version with additional mapped inertia. Include flow, acceleration and resistance of the current in both directions. Use conservative correction of the existing Saint-Venant solution at issue.

## Measured

Use threemile-loop-pressure physical and broad rules. Require all six hydrographs, nonincreasing signed-volume error on at least four starts and lower median discharge RMSE. Check each competitive count, station, excluded group, interval and hold. Do not enable default without a coupled solve. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

With mapped drag and inertia, median discharge RMSE fell from 220.30 to 172.56 m³/s. Reversal error fell from 5.52 to 4.57 minutes. All six net-volume errors fell.

The full correction won 17 of 21 QUAL cases but raised mean matched RMSE by 5.24 µS/cm. September Bacon Island error rose 16.47%. Static and one-step variants also missed broad checks.

## Physics

A closed-path adjustment preserves storage while preventing the rest of the free surface from responding.

## Prediction

More wins did not compensate for larger losses and one fewer win against holding.

## Decision

Reject the projections and test the physical path in the full momentum solver.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the projections and test the physical path in the full momentum solver.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-steady-head-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-steady-head-20261228.json)
