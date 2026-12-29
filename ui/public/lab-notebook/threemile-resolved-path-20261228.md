# Does a moving middle section change the response to the mapped path?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-resolved-path-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Greater spatial resolution did not remove the salt cost of a longer path.

## Question

The pressure response to acceleration may depend on how the channel stores water internally.

## Method

In the both-reach resolved layout independently test mapped acceleration alone, drag alone and both together as in threemile-combined-path. Confirm the unchanged-length member first. Keep internal hydraulic midpoints at the old surveyed positions.

## Measured

Use the same geometric and six-case checks as threemile-dynamic-midpoint, plus compare to the unmodified refined grid. State whether the effect depends on vertical storage or changed drag. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

With a moving middle section on both reaches, mapped acceleration, drag and their combination gave discharge errors of 214.20, 172.54 and 167.25 m³/s. The same grid without the path change gave 218.50 m³/s.

Their largest whole-period conductivity losses were 8.26%, 39.07% and 43.04%. The combined case won 11 of 21 QUAL and 89 hold comparisons.

## Physics

The same conflict survives the change in hydraulic grid.

## Prediction

The discharge improvement still fails the paired salinity limits.

## Decision

Reject the three refined path changes.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the three refined path changes.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-resolved-path-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-resolved-path-20261228.json)
