# What should feed the Delta after a short forecast expires?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-river-tail-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Returning gradually toward recent flow helped on this storm. It left much of the earlier overprediction intact.

## Question

A short rainfall or flow forecast can have an unrepresentative ending. Can the issue-time river state supply a safer longer tail?

## Method

Keep the original Sacramento input through its last supported lead, if identifiable. Compare frozen extension, a gradual recession toward the pre-issue 25-hour average with a 48-hour and 96-hour relaxation, and a recent two-day slope bounded by the seven-day range of issue-time daily averages. Include constant issue-time mean and the latest reading as independent reference cases. No future measurements, no changing previous launch levels. If the carried series contains no clean horizon, keep simple alternatives separate and never treat the divergence time as a known cutoff.

## Measured

Compare same-target instantaneous and centered-flow RMSE and bias, preserve all directly supplied short-horizon readings, run a release-tail discontinuity and volume test and require gains across independent issue dates before any change. An improved single event can motivate a coupled sensitivity only.

## Results

For hours after 240 the 25-hour flow RMSE was 302.49 m³/s. Relaxing over 48 and 96 hours reduced it to 213.5 and 244.6. The two-day trend produced 302.6. The launch mean and last reading alone gave 74.1 and 169.1 on the same late targets.

With the earlier November 18 evening file the extension began at hour 216. Flat continuation gave 374.9 m³/s, 48-hour recession 233.5, 96-hour recession 278.3 and the launch mean 73.0. These periods differ from the original issue.

Only the tail alternatives leave supplied hours unchanged. A constant mean from launch changes the whole forecast.

## Physics

The launch value includes tidal motion. Its 25-hour mean estimates background river flow, with no guarantee that reservoir or storm forcing returns there.

## Prediction

The apparent benefit is specific to one receding event. Four archived issues overlap.

## Decision

Evaluate the prescribed tails across seasons and trace their coupled effect. Keep the original rule until that evidence is favorable.

## Limitations

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-river-tail-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-river-tail-20261229.json)
