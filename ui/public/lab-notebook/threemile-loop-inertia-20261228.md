# Is the missing bend length a delay rather than a head loss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/threemile-loop-inertia-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Including the longer acceleration path sharpened the reversal timing but did not recover total water delivery.

## Question

Can we improve reversal by changing the tidal acceleration term without increasing the steady friction loss?

## Method

On the same cycle space, carry the difference in momentum. Compare a mapped-length inertial correction alone, a dynamic response to the anomaly of quadratic drag relative to its preceding 25-hour mean, and a combination of inertia and this drag. Account for both instantaneous end flows, cumulative transport and volume neutrality. Compare to the same unmodified history.

## Measured

Follow threemile-loop-pressure including no increase in observed signed-volume error on most dates. Check each independent alternative on all starts and all original sites. No inference of an improved tidal forecast from an after-issue forcing reconstruction. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

The combined correction reduced median discharge RMSE from 220.30 to 173.80 m³/s. Median reversal error fell from 5.52 to 4.90 minutes.

Inertia alone, quadratic drag anomaly and both together increased signed-volume error on every start. The combination won 17 nominal QUAL cases but lost more than 5% at four station starts on day 14.

## Physics

Advancing a tide while preserving storage does not ensure accurate residual currents.

## Prediction

Timing and nominal head-to-head wins could conceal errors late in the fortnight.

## Decision

Reject these three variants. Preserve the signed transport test.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject these three variants. Preserve the signed transport test.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/threemile-loop-inertia-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/threemile-loop-inertia-20261228.json)
