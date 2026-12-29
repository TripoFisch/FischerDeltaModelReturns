# Does a slow marsh need its own pre-issue history?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/liberty-past-water-20261228.html) · Bay-Delta river hydraulics · 2026-12-28 · completed

Carrying the northern inventory through warm-up recovered some of the August loss.

## Question

The eastern opening with a delayed reservoir improved five starts but had a large early loss in August. Did assigning the same initial conductivity to both zones erase their history?

## Method

Repeat the eastern connection on the minimum one-way solver. Initialize the northern store at the beginning of the unmodified seven-day warm period. Route both inventories through issue. Compare the existing 25-day and five-day exchange scales, and a volume proportional to actual tidal displacement. Require a same-geometry issued-state control matching the earlier study. Recompute the guarded restart on the new histories. Compare to both the original and closed control.

## Measured

Use liberty-opening-test and its physics limits. Require a further gain over the matching no-store run and improved first two days at Liberty on most dates. Preserve the time history and budget of both parts. Do not tune on August. Rerun every geometry surviving the screening checks across six dates. Keep forcing and observation masks fixed. Check finite nonnegative tracer and relative transport residual below 1e-6. Reject any supported conductivity RMSE loss above 5 percent on any of seven intervals, fewer wins against holding for all or excluded gauges, or higher mean or median paired percentage RMSE on whole or week two. Use 24 or more readings and compare all 43 stations. Require no discharge RMSE loss above 5 percent at the four sites or more than 15 minutes worse median reversal timing. No tuning to failed windows.

## Results

Seven prior days with slow exchange reduced median Liberty RMSE by 6.07%, improved five starts and lowered week-two error by 6.46%. The additional median gain over the same route without a store was 0.60%.

The first two August days still lost 5.45%, down from 6.60% without storage. A five-day store gave 5.63% median improvement and a tide-sized store gave 5.39%.

## Physics

The same hydraulic flow and a different initial salt distribution move the error. A large part of the early penalty remains with the opening.

## Prediction

The early exception and the small adverse network median block selection.

## Decision

Reject the present setting. Keep the separately initialized water as a test for measured opening geometry.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 8d4000f2). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These development windows have been examined before. Sensor locations and provisional readings carry uncertainty. Historical forcing can include reconstructed values. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for run order and input hashes. See matched.md for station support. Full hydraulic and transport reruns need the original private packages.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject the present setting. Keep the separately initialized water as a test for measured opening geometry.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/liberty-past-water-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/liberty-past-water-20261228.json)
