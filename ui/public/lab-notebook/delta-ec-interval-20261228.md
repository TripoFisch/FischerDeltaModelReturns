# How much evidence remains if calibration and background swings act together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-interval-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A full allowance for pre-issue variability gave the smallest adverse change.

## Question

A signal near a calibration or tidal limit could look persistent by chance.

## Method

Apply the triangular and mean-survivor rules to the repeated half-tide discrepancies. Before applying variance weighting subtract one pre-issue residual standard deviation in magnitude, with zero as the minimum. Separately require the signed discrepancy to recur over a central half tide as well as the first and last halves, with the same two spatial rules and original variance weighting. Do not select by station.

## Measured

Use the joint rules in delta-ec-parcel-average. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The extra residual allowance reduced mean relative errors 0.302% on the longest path and 0.173% on the average response. The latter limited the largest increase to 2.05%.

The central-interval checks cut error 0.476% and 0.273%, with worst losses of 4.975% and 2.81%. All four won 97 of 231 against holding.

## Physics

Small discrepancies can be plausible background swings. Subtracting a standard deviation before variance weighting also suppresses useful changes.

## Prediction

The quietmean candidate won 16 of 21 against QUAL. Its mean error was 852.76 µS/cm versus 859.41.

## Decision

Take the minimum-risk choice to the independent sensitivity gate.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Take the minimum-risk choice to the independent sensitivity gate.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-interval-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-interval-20261228.json)
