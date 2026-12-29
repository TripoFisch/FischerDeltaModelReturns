# What if a single uncertain point is only evidence for part of the correction?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-bounds-20261228.html) · Delta salinity · 2026-12-28 · completed

Allowing for field uncertainty and natural swings helped the early gauge estimates.

## Question

A sensor's 25-hour mean can differ from a modeled section because of error, tidal phase or location. The sampled water may only occupy part of a section.

## Method

Use the same survival calculation and phase evidence as delta-renewal-response. Limit the initial adjustment to the shared part of the mean discrepancy outside both a nominal 3% or 5 µS/cm error allowance (whichever is larger) and a full pre-issue standard deviation, and compare a second alternative weighting the discrepancy by its squared amplitude divided by amplitude squared plus measured variance and squared allowance. Keep a nonnegative concentration ratio on both. Use all three discharge histories as in delta-renewal-response.

## Measured

Use the same criteria as delta-renewal-response. All three survival laws and both uncertainty assumptions must be reported. No per-site tuning or claims of actual sensor specifications.

## Results

The outside-band mixing, displacement and surviving-water changes cut mean relative error 0.486%, 0.255% and 0.330%. Their largest adverse changes were 3.46%, 1.79% and 1.85%.

The smoother confidence weights failed with 10.85%, 5.88% and 6.08% losses. The three outside-band variants won 98, 97 and 97 of 231 against holding. The first reduced early error 2.74%, with almost no week-two benefit.

## Physics

The method affects the expected gauge reading while keeping salt inventory unchanged.

## Prediction

No new QUAL win was possible at the excluded gauges. Point estimates have to stand on their own.

## Decision

Test the three nominal survivors under omissions, calibration and reporting gaps.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Test the three nominal survivors under omissions, calibration and reporting gaps.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-memory-bounds-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-memory-bounds-20261228.json)
