# Which reach transmits the salt penalty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-path-ends-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Both ends contributed to the remote salinity penalty.

## Question

Does a misplaced pressure gradient in only one reach explain the earlier compromise?

## Method

Repeat the full coupled mapped-length momentum with friction and local acceleration, modifying only 309 or only 310. Determine whether the adjacent unmodified reach and the tidal link to Bacon Island improve together. Check six dates.

## Measured

Apply the full threemile-water-mass rules. Report net bias and any remote losses. Isolated changes are diagnostic unless mapping independently supports applying only one. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Changing only 309 lowered median discharge RMSE to 187.27 m³/s. Changing only 310 lowered it to 197.83 m³/s. Each improved all six net volumes.

The worst full-period conductivity losses were 25.33% and 18.00% respectively, both at Bacon Island. QUAL wins fell to 12 and 13.

## Physics

The pathways communicate through common junctions. A resistance error cannot be localized from the gauged tide alone.

## Prediction

Neither single reach clears the salt comparison.

## Decision

Reject both changes and check resolution.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both changes and check resolution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-path-ends-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-path-ends-20261228.json)
