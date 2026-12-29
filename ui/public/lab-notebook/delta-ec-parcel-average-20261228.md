# Can we follow an uncertain water sample through a reversing channel?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-parcel-average-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Averaging the surviving parcel responses avoided some large local changes.

## Question

The longest retained excursion can come from just one release time. A point sample may also represent a different part of a cell.

## Method

Keep the repeated half-tide signal and variance rule. Replace the longest triangle with the mean of all surviving directional triangles or a median-length triangle. Independently average triangles over three possible source locations (one cell either side weighted one quarter each and the center one half). Try both longest and mean-survivor shapes with uncertain location. Bound positions at the channel ends.

## Measured

Keep the gates of delta-salt-uncertain-footprint, including both QUAL tests and additional holding win. Pool these and delta-ec-interval candidates. Among nominal passes rank smallest worst supported increase across all seven horizons first, then smallest mean percentage change. Freeze one before new sensitivity tests. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Mean and median parcel responses lowered mean relative RMSE 0.274% and 0.286%. Their worst adverse changes were 2.81% and 3.26%. Both won 16 of 21 against QUAL.

Averaging over three possible gauge positions cut error 0.480% for longest excursions and 0.277% for the average response. All four won 97 of 231 against holding.

## Physics

Allowing for positional uncertainty did not eliminate dependence on the longest surviving travel distance.

## Prediction

All four passed the first checks. A second experiment gave a smaller worst miss.

## Decision

Keep the alternatives as explicit hypotheses and freeze the joint choice before stress tests.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the alternatives as explicit hypotheses and freeze the joint choice before stress tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-parcel-average-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-parcel-average-20261228.json)
