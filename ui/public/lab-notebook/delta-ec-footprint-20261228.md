# Can restricting changes to a tidal excursion protect the network?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-footprint-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Limiting the correction to the modeled excursion reduced the safety failures to one.

## Question

A station is a point and water leaves on both tides. Does the physical excursion length limit how much of a channel can be adjusted?

## Method

Analyze pre-issue channel-volume trajectories. Use a triangle ending at the farthest integrated water displacement in each direction, or weight cells by occupation fraction of all water observed during the prior cycle. Test each with full and half-tide support. Limit the sampled volume by reach boundaries. Do not move material across unsampled junctions.

## Measured

Apply delta-ec-halfday rules to every arm, checking water, issued inventory, retained observations, and original HOLD and QUAL support separately. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The triangular weight cut mean relative error 0.67%, raised QUAL wins to 15 and hold wins to 97. The only large loss remained the first two days at Sherman Island on October 18, up 7.64%.

With repeated half-tide support the same miss rose 7.43%. Weighting by volume occupancy instead gave losses up to 15.44% with one tide and 14.99% with repetition.

## Physics

A gauge has less influence on parcels near the farthest prior excursion. Some transfers still assume a uniform reach area.

## Prediction

The excursions helped, but all four variants missed the registered maximum loss criterion.

## Decision

Reject these footprints and test evidence-weighted extents.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these footprints and test evidence-weighted extents.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-footprint-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-footprint-20261228.json)
