# Does preserving head work across survey resolutions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-energy-grid-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The benefit depended on hydraulic resolution.

## Question

Can unresolved water motion hide a loss or a gain from changing the force balance?

## Method

Repeat combined kinetic-pressure balance on existing sections promoted to active hydraulic points in both reaches if their initial storage checks pass. Alternatively use original momentum flux with a pressure term scaled by the harmonic mean of the endpoint areas instead of the storage quadrature in the momentum equation only. Test that alternative on both original and refined grids. Neither formulation changes continuity.

## Measured

Require analytic identity and derivative checks, six dates and the same criteria as threemile-kinetic-pressure. Reject any gain relying on a single grid, net water loss or missed broad gates. Keep original and new alternatives distinct. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

On the original grid, harmonic pressure reduced median discharge error to 213.74 m³/s and improved four net volumes. It raised matched conductivity RMSE by 0.28 µS/cm.

On the finer grid this alternative lowered matched error by 0.12 µS/cm but helped only three net volumes. The refined kinetic variant helped zero net volumes.

## Physics

Differences between sections alter both the pressure quadrature and the storage response.

## Prediction

The paired acceptance rules do not support either refinement.

## Decision

Reject these pressure rules for routine use.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these pressure rules for routine use.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-energy-grid-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-energy-grid-20261228.json)
