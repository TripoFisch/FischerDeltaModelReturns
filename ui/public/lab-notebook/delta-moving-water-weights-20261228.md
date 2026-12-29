# What changes if faster water carries more evidence?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-moving-water-weights-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Faster water and recently replaced water were useful indicators under nominal conditions.

## Question

A slow reversal contributes as many labeled release times as a main tidal stream. Does a water-volume distribution better approximate what a section receives?

## Method

Start with the already evaluated full-tide signal and surviving directional triangles, without a variance adjustment. Weight each possible release by its absolute local discharge interpolated between ends, by exp of minus cumulative exchanged volume divided by contemporaneous storage after release, and by their product. Separately integrate each unweighted triangle over a receiving cell rather than sampling its midpoint. Apply across all eligible reaches. No station correction.

## Measured

Use delta-salt-uncertain-footprint jointly with delta-dispersed-arrivals. Require more than 96 holding wins, no mean or win loss on either QUAL horizon and all seven regional and held-out checks. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Weighting by flow, by renewal, and by both reduced mean relative error by 0.371%, 0.362% and 0.346%. Their respective worst increases were 3.93%, 3.45% and 3.23%.

All three nominal choices cleared the two matched windows and gained a hold win. Averaging across the receiving cell improved the mean by 0.429% but missed the joint checks.

## Physics

Crossing flux weights passages by volume. Exchange discounts releases when other water has already passed through. These are different hypotheses about what a station represents.

## Prediction

On the unperturbed dates the mean gain did not establish gauge robustness.

## Decision

Carry the three supported estimates into paired tests only.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Carry the three supported estimates into paired tests only.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-moving-water-weights-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-moving-water-weights-20261228.json)
