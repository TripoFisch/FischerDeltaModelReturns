# What if we carry the surface and bed flow separately through reversing bends?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/west-reversing-columns-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Delaying the bed current produced a larger signal in the wrong direction.

## Question

Can a different time response to flow reversal reproduce the observed vertical contrast at Emmaton?

## Method

On the fixed reference water and the existing six-stream Emmaton cross section, preserve each half area, throughflow and both end flows. Compare (a) a depth-only persistent bias from a one-seventh power velocity profile, (b) bank circulation in equilibrium with instantaneous speed, (c) a lower flow with finite adjustment time D/u* taken from section depth and friction velocity. Store equal and opposite differences in upper and lower discharge and keep the profiles volume-continuous. Reproduce the original six-lane reference. Check the observed upper-minus-lower daily contrast at the bank and all 43 original section samplers.

## Measured

Retain only a version that improves the full-domain checks and recovers the sign and 0.5 to 2 times the vertical contrast on most paired days under both day boundaries. No scoring at an unverified elevation. Keep controls and the sensitivity to the mounting. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The original six-stream predictions were reproduced. Delayed bed flow raised the median magnitude ratio for the range difference from 1.7% to 16.3% on daylight days.

All six measured daily swings were larger at the upper probe. The delayed calculation put the larger swing below on every one. Equilibrium and fixed depth weighting also missed the contrast.

## Physics

Opposing changes to the two current layers preserve section discharge. That constraint alone does not identify the real shear profile.

## Prediction

No candidate cleared both the paired instrument tests and the broader station tests.

## Decision

Reject this lag as a default. Measure the direction of the shear independently.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject this lag as a default. Measure the direction of the shear independently.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/west-reversing-columns-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/west-reversing-columns-20261228.json)
