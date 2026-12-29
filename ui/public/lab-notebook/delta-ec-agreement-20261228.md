# Can multiple independent gauges agree on the initial salt field?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-agreement-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Corroboration between channels reduced gains and still left adverse outliers.

## Question

A single gauge in a reach may have a location or timing error. Could requiring corroboration by a second neighborhood control protect the new correction?

## Method

Repeat the undirected graph calculation with signed support from at least two independently anchored channels. Compare minimum common magnitude, support in both halves of the tide and agreement after leaving the local channel out. No station-specific coefficients. Keep unsupported areas unchanged and log volume and salt separately.

## Measured

Apply delta-thermal-salt-memory, use identical water, run the archived null first and inspect the worst loss. No selection on the external comparison sites. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Requiring two distinct contributions gave 15 QUAL wins and 97 against holding. Adding the half-tide check gave 16 and 96. Removing the local contribution from its own support gave 15 and 97.

Worst whole-period increases were 16.77%, 6.23% and 16.77%. All were at Liberty Island on October 18.

## Physics

Neighboring stations can share a bias while sampling water from different parts of a tide.

## Prediction

The same station loss persisted under all three tests.

## Decision

Reject graph propagation of the correction.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject graph propagation of the correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-ec-agreement-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-ec-agreement-20261228.json)
