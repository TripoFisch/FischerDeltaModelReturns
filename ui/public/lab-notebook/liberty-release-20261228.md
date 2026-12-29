# Will floodplain storage improve Cache Slough and its neighbors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-release-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Changing the floodable area alone failed to improve Cache Slough.

## Question

Does a more realistic storage response preserve the improvements upstream?

## Method

Use only the Liberty curves passing liberty-prism. Compare one elevation-only curve and the two alternative mechanisms of sill connectivity and finite response. Include original outer floodplain for each when the existing high-water area exceeds the outline. Preserve the number and hydraulic law of openings, measured inlet forcing, initial volume and transferred salt inventory.

## Measured

Require a majority of whole-interval gains and lower median RMSE, MAE and second-week RMSE at Cache Slough at Liberty Island. Inspect the change in tidal water exchange and the nearby Sacramento River separately. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

All three revisions helped three of six starts. Median whole-window conductivity error rose 0.053% with elevation alone, 0.055% with connected flooding and 0.199% with finite propagation.

Mean paired conductivity error across 233 station runs rose 0.07% to 0.10%. Every revision worsened discharge error at Threemile on all six dates. The largest full-window salt loss occurred at Rio Vista in August.

## Physics

The revised storage curves changed exchange with the modeled opening. The real flow paths and water levels inside the flooded area remain unverified.

## Prediction

No version passed the local or broader conductivity requirements.

## Decision

Do not adopt any area curve. Separate slow northern retention from rapid southern exchange in the independent residence study.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Do not adopt any area curve. Separate slow northern retention from rapid southern exchange in the independent residence study.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-release-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-release-20261228.json)
