# How quickly does support decay toward the edge of the water that passed a station?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-localization-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Shortening the reach of a point sample softened the largest misses.

## Question

A farthest excursion overstates typical reach when isolated parcels travel unusually far.

## Method

Compare a triangle based on the median surviving displacement on each side, the average response of triangles using every surviving displacement, and a single compact smooth taper (1-r)^4(1+4r) ending at the observed extent. Treat directions separately. Also compare the intersection of swept cell occupation and the old triangle, multiplying the two fractions. Keep the full-tide dead band and all clocks.

## Measured

Use delta-salt-uncertain-footprint rules jointly across the two questions. Reject changes whose gain depends on any single hand-picked station, and preserve original reach and boundary ownership. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Median and average parcel responses cut mean relative error 0.404% and 0.387%. Their worst losses were 4.97% and 4.25%.

Smooth tapering lost a five-day QUAL comparison and the occupation product raised one miss by 6.46%. The joint choice favored the repeated variance correction.

## Physics

Only particles remaining inside the reach can represent the sample. The surviving water is still an approximation of what the sensor saw.

## Prediction

Two candidates passed the ordinary safety rules, with smaller average gains than the selected one.

## Decision

Keep the response alternatives available for explicit sensitivity experiments.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep the response alternatives available for explicit sensitivity experiments.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-localization-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-localization-20261228.json)
