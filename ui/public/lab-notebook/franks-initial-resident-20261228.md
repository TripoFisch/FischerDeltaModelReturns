# How much water predates a day of observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-initial-resident-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

A water-age limit weakened the Franks Tract restart in the one affected window.

## Question

Should we preserve the old concentration in water that was never replaced at Franks Tract?

## Method

Within a well-mixed basin, diagnose a passive old-water tag from the preceding 25 hours of opening flows and volumes. Use the exchanged fraction only for the three-station envelope update. Compare with an alternative retaining the pre-envelope estimate unless exchange exceeds one full pool volume and with a conservative minimum replacement bound. Keep the previous river and marsh updates. Do not infer old water chemistry from future readings.

## Measured

Check the zero and complete exchange limits, budget and all broad rules. Require whole- and second-week improvements in the all-site and excluded means plus no loss of matched QUAL wins at five and fourteen days. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Only the August case changed. Tagging the resident fraction raised mean relative error by 0.14% and the worst station error by 5.89%.

The full turnover rule and the minimum bound each raised mean error 0.38% with a worst increase of 16.41%.

## Physics

Old water can already carry a biased concentration. Its age does not establish its chemistry.

## Prediction

No supporting evidence for weakening this restart.

## Decision

Reject all three inventory limits.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three inventory limits.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-initial-resident-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-initial-resident-20261228.json)
