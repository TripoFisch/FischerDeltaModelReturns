# Do the existing midpoint sections hide the wave?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-dynamic-midpoint-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A moving interior point in 309 helped the conductivity comparisons and weakened net transport.

## Question

Does a linear interior surface over kilometres cause the offset at Threemile?

## Method

Turn DWR virtual midpoints into independent unknowns on 309 and 310, then 309 only and 310 only. Initialize using the original mean adjacent levels and flows. Use trapezoid storage on the halves and verify total initial storage from original quadrature. Rebuild the coupled water and tracer histories with the verified check valve and unchanged pressures and lengths. Require no new section shapes. Compare original and new reaches at the same relative gauge position.

## Measured

Apply threemile-water-mass local, net transport, valve and matched QUAL tests against both controls. Verify coupled volume transfer, fixed station locations and an identical untouched layout. If the transport bridge cannot represent the refinement stop and record the incompatibility. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

With 309 alone, matched error fell 0.95 µS/cm, QUAL wins increased from 14 to 15 and the broad salt screen passed. Net-volume error increased on every date by about 0.85 to 1.02 million m³.

Resolving both sections instead lowered median discharge RMSE to 218.50 m³/s and improved six net volumes, while matched conductivity error increased 0.08 µS/cm. Resolving 310 alone increased matched error by 1.06 µS/cm.

## Physics

Changes in the two reaches push residual flow in opposite directions even with identical starting water.

## Prediction

The favorable local or external score by itself cannot support either grid.

## Decision

Reject all three as defaults. Keep the mesh comparison for evaluating pressure balance.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three as defaults. Keep the mesh comparison for evaluating pressure balance.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-dynamic-midpoint-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-dynamic-midpoint-20261228.json)
