# What if a parcel is a spreading packet of water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-dispersed-arrivals-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Allowing a tracer to spread during a trip improved mean error but lost a short comparison.

## Question

A single advected coordinate neglects physical dispersion within a channel.

## Method

Compute travel distance using integrated absolute local throughflow divided by storage times length along each retained trajectory. Use the existing reach dispersion length times speed. Integrate five normal quadrature points across each arrival with variance twice dispersion length times path distance. Keep the original exit checks, discard final quadrature mass off the reach, and compare time-weighted, volume-weighted and renewal-weighted responses. Separately test precision weighting intact triangles by displacement squared over displacement squared plus dispersion variance. Keep the prior whole-tide discrepancy unchanged.

## Measured

Apply delta-moving-water-weights. These are uncertainty estimates, not newly calibrated dispersion coefficients. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Unweighted spreading reduced mean relative RMSE by 0.528%. Flow and renewal weighting gave 0.519% and 0.499%. Their largest increases were 4.27%, 4.11% and 3.82%.

Weighting intact paths by their displacement relative to dispersion reduced the mean 0.460%. None cleared the joint nominal rules.

## Physics

The calculation approximates a spread of possible end positions. A path that already left the reach contributes nothing. Intermediate diffusive escape is unresolved.

## Prediction

An aggregate benefit did not protect matched performance through five days.

## Decision

Keep these as failed hypotheses. Do not change the transport law.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Keep these as failed hypotheses. Do not change the transport law.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-dispersed-arrivals-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-dispersed-arrivals-20261228.json)
