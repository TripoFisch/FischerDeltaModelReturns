# Can a single bank layer hide a difference between the two mount types?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/depth-within-layer-20261228.html) · Delta salinity · 2026-12-28 · completed

Allowing salt to vary within a layer distinguished the mounts without improving predictions.

## Question

Would a conservative within-layer reconstruction distinguish a surface float from a fixed mount at Emmaton?

## Method

Before inspecting depth results, add a sensitivity using a linear depth profile through the centers of two equal halves of the water column. Preserve the column mean and limit the gradient to keep both ends nonnegative. Use the same bed sources and two plausible positions as the registered depth test. Count limiter use and compare with the two constant half layers. Keep unsupported times visible and use unmodified section values there.

## Measured

Apply the same safety and performance tests as delta-instrument-depth. Treat the profile as unresolved even on a win. Require actual deployment metadata before any change to the scoring location.

## Results

At the current Emmaton coordinate, median error rose 0.103% with a float and 0.015% with the fixed mount. The linear reconstruction preserves total column concentration and bounds the end values.

Only 107 of 8,048 modeled quarter hours supported the float at the other coordinate. None supported the fixed depth. The default sample remains in the full scores at unsupported times.

## Physics

A reconstructed profile is a sensitivity test. There are no paired vertical observations in these runs.

## Prediction

Neither linear profile met the requirements.

## Decision

Reject the substitution and retain the measured-position question.

## Limitations

Sturgeon 2.1.3 d4fb95ab plus the earlier guarded Delta restart (research_start.initialize, notebook manifest 84ed5c45). Use all six previous development starts in 2026, August 19, September 3, October 3 and 18 and November 2 at 08 UTC for 336 hours, November 19 at 12 UTC for 332. Use the same issue cutoff, physical clocks and eight stations excluded from the restart. Historical boundaries can be reconstructed after issue. No new real-time skill claims. Do not open the protected reserve. No production change.

These six development dates have been examined before. Apparent gains are descriptive. Sensor locations and provisional readings have uncertainty. No change was deployed.

## Reproduction

Use reproduce.md and receipts.json for the six starts and matching hashes. Recheck the saved comparisons in matched.md. Full numerical runs require the original private packages. The production runner is unnecessary.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-28 · Completed the registered checks on the research guest. Reject the substitution and retain the measured-position question.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/depth-within-layer-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/depth-within-layer-20261228.json)
