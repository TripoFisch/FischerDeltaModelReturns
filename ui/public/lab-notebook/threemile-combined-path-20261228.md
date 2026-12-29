# Does including drag and inertia together solve the flow and salt conflict?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-combined-path-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Combining the full acceleration and friction paths sharply improved discharge and worsened salt.

## Question

Static resistance improved the tide and damaged conductivity. Does changing resistance with moving water storage held fixed correct both?

## Method

Repeat threemile-water-mass with mapped drag alone and mapped drag plus mapped inertia. Use the same unaltered channel widths and lengths for volume and tracer. Rebuild every hydraulic solve and restart. Check each result against both controls.

## Measured

Apply the full threemile-water-mass acceptance tests independently to both. No fit to flow. Reject a >5 percent loss even away from the fork. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Median discharge RMSE fell to 174.32 m³/s with drag alone and 169.00 with both terms. Net-volume errors fell on all six starts in both versions.

September Bacon Island salt error rose 38.55% and 42.54% respectively. The combination won 11 of 21 QUAL cases and 89 of 231 comparisons against holding, down from 14 and 96.

## Physics

A mapped path can affect head loss differently from the effective conveyance assumed by a surveyed section.

## Prediction

The improved local flow and the larger remote errors persisted in a coupled solve.

## Decision

Reject both complete resistance changes.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both complete resistance changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-combined-path-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-combined-path-20261228.json)
