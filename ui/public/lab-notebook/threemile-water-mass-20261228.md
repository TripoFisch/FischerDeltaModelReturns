# Can longer current paths delay the turning tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-water-mass-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A longer acceleration path alone reduced discharge scatter but increased the net error.

## Question

Both mapped reaches are longer than their hydraulic lengths. How does accelerating water along the full length affect the observed discharge and transport?

## Method

Use the minimum check valve and a separate, isolated Rust build. Change the local time derivative and its Jacobian by the mapped to native length ratio on both reaches. Preserve surveyed storage, end pressures, steady momentum and original friction. Run unmodified duplicate first and compare archived minimum-valve endpoints. Evaluate all six against that baseline and the accepted guarded solver.

## Measured

Reject a changed control or a valve violation. Require lower median discharge RMSE and nonincreasing signed-volume error on four starts or more at 310, no drop in full and first-five-day QUAL wins and lower mean matched conductivity RMSE versus both controls. Keep physical lengths and friction independent of scores. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The disabled solver matched flow, volume, conductivity, operating settings and subdivisions exactly. With acceleration changed, median Threemile discharge RMSE fell from 220.30 to 215.98 m³/s.

The net-volume error increased in all six cases. Mean paired conductivity RMSE against measurements rose 1.12 µS/cm. Nine station starts exceeded the 5% limit.

## Physics

Altering only the local derivative leaves the steady drag and volume untouched. It cannot repair the residual discharge in these tests.

## Prediction

The one-way outlet passed while the forecast comparison failed.

## Decision

Reject acceleration alone.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject acceleration alone.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-water-mass-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-water-mass-20261228.json)
