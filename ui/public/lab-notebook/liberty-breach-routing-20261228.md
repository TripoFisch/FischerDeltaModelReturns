# Does a second route change what reaches Cache Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-breach-routing-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

The first attempt to separate openings failed its unchanged-water check.

## Question

What does the one-opening reservoir miss when tidal water can cross Liberty Island?

## Method

Use the frozen geometry and original conductance totals. First split the existing opening at 322 into coincident copies and verify the unchanged solution. Compare a secondary eastern connection to 318, a northern route toward 319 if internal and a combined case. Do not add an external boundary. The 10 percent and 5 percent conductance scenarios are rough scales from historic LIB and SHAG residual-to-tidal flow ratios, not a reconstruction of openings. Keep stages, initial water and salt mass fixed. Reject a split without a conservative transfer. Document geometric gaps, and compare direction and gross flow by port.

## Measured

Require the null to reproduce the reference water and tracer to 1e-5 relative, majority Cache Slough wins, lower median whole RMSE and MAE and week-two RMSE there, and no fall in interior QUAL counts over five or fourteen days. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The coincident 90/10 split passed on August 19 alone. The relative water-flow and conductivity differences there were 0.00000973 and 0.00000428.

On September 3 the peak conductivity difference was 573.51 µS/cm even before moving a port. The isolated August alternatives do not establish a routing effect.

## Physics

Changing equation layout altered the solution with the same physical opening.

## Prediction

A one-date result cannot support acceptance across six starts.

## Decision

Stop the original comparison. Diagnose the outlet and repeat the unchanged control.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Stop the original comparison. Diagnose the outlet and repeat the unchanged control.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-breach-routing-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-breach-routing-20261228.json)
