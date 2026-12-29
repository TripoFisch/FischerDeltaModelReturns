# Do Sturgeon and QUAL miss the same part of the tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/west-shared-error-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Much of the error is common to Sturgeon and QUAL. A small relative win can coexist with a large miss against observations.

## Question

At the seven common stations does an error in average concentration or in within-day variability account for the difference?

## Method

For the existing guarded model and the archived raw QUAL, decompose errors on common quarter-hours into 25-hour means and departures and into the mean of both errors and their disagreement. Check exact partitions. Compute the per-start observed and predicted ranges and M2 phase and amplitude. For each pair find the smallest constant observation shift that would tie MSE. Separately bound arbitrary per-observation changes of up to three percent. Score from the unchanged data.

## Measured

Use the exact decomposition to separate supply, tidal and measurement hypotheses. Do not calibrate timing, shift observations or adjust samples. Report region-wide support and exceptions.

## Results

All 21 nominal full-window rankings survived a uniform 3% change in the readings in either direction and removal of the single most influential point.

If each reading can instead move in its own adverse direction within 3%, seven comparisons could change order. This upper bound does not estimate the probability of an instrument fault.

## Physics

The average of two predictions can carry almost the entire error. This does not determine whether forcing, geometry or measurement support caused it.

## Prediction

Antioch had mean RMSE of 1,203.76 versus 1,195.62 µS/cm. Both errors are far larger than the difference.

## Decision

Retain actual errors and location warnings beside competitive margins. Avoid treating the stress test as a statistical interval.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain actual errors and location warnings beside competitive margins. Avoid treating the stress test as a statistical interval.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/west-shared-error-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/west-shared-error-20261228.json)
