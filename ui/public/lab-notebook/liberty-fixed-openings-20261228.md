# Can we test the physical connections on one unchanged equation layout?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-fixed-openings-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The fixed-layout trial stopped at the closed-aperture check.

## Question

Does a tide split across real directions help if both dormant routes stay on the same grid throughout?

## Method

Use an identical set of port rows for the closed, east-only, north-only and two-opening tests. Keep 322, 318 and 319 in this order. Zero the inactive coefficients. Compare the same open coefficients, unchanged starting node balance and identical aperture totals as liberty-breach-routing. Test each with and without the 25-day northern reservoir. If a branch fails report that result and preserve all prior receipts. No promoted change if any date fails the dormant port test.

## Measured

Use all original liberty-breach-routing and liberty-breach-memory gates, including the local gains and matched QUAL. Require the whole closed network to pass before using it as a basis for a decision. Retain the original unedited reference for the broad checks. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Both extra branches were present but inactive on all six dates.

Relative discharge discrepancies exceeded the stop rule on every date. East, north and combined trials on this original layout were withheld.

## Physics

Identical display geometry cannot repair an inconsistent hydraulic comparison.

## Prediction

The inactive layout did not provide an admissible physical control.

## Decision

Do not rank the routes on this configuration. Record the later one-way solver as a separate experiment.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Do not rank the routes on this configuration. Record the later one-way solver as a separate experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-fixed-openings-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-fixed-openings-20261228.json)
