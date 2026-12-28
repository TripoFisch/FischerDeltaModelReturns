# Do missing Freeport readings change the sign of the tidal-mean error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-coverage-clock-20261227.html) · Forecast verification · 2026-12-27 · completed

Only 185 complete windows survived with the CDEC feed. They were concentrated between hours 57.75 and 103.75.

## Question

The error has opposite signs after restricting to complete 25-hour windows. Can we separate tidal averaging from changes in time support?

## Method

Use the original November hydraulic replay and post-origin observations. Inspect the availability of all three branch flows and both Freeport identifiers at the same instant. Compare the primary CDEC gauge to USGS on common samples before substitution. Evaluate each upstream identifier separately. Compute raw bias on the exact quarter hours represented by each smoothing window, and use fixed 90 and 100 percent coverage tests with 101 timestamps and trapezoid weights. Include no estimate for a gap. Keep identical observation and forecast weights.

## Measured

Report numbers of surviving centers, first and last supported leads, bias and RMS before and after filtering, with the same samples and weights. Guard against using USGS if direct comparison on common times has RMS above 2 m³/s. No lag or model adjustment.

## Results

Only 185 complete windows survived with the CDEC feed. They were concentrated between hours 57.75 and 103.75.

The available USGS record matched CDEC exactly on 1,229 observations. It supported 921 complete windows, changing the apparent summed bias from −22.69 to +121.05 m³/s.

## Physics

Temporal selection accounts for the sign change. The two Freeport identifiers are effectively duplicates on their shared times.

## Prediction

These are the same predictions evaluated on different supports. There is no forecast gain.

## Decision

Always report the supported time span and number of matched readings with the filtered error.

## Limitations

Adjacent 25-hour windows overlap. These are not independent events or independent upstream stations.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Always report the supported time span and number of matched readings with the filtered error.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-coverage-clock-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-coverage-clock-20261227.json)
