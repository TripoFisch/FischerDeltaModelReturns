# Can a better Freeport extension survive both wet and dry months?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-storm-transfer-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

On most earlier dates returning to the launch mean made the forecast worse.

## Question

A receding Sacramento flow might outperform holding the last forecast point in a storm, but reverse during reservoir operations. Is any correction reliable across events?

## Method

Use source dates January 8 through November 1 at fifteen-day intervals in 2026 at 12 UTC. Try the single forecast and both ensemble groups. Keep the single forecast through its last covered hour. Compare flat extension, 48-hour and 96-hour recession toward the launch 25-hour mean, a two-day antecedent trend bounded by the seven prior daily means, constant 25-hour launch mean and last observation. Start corrections only after the forecast ends. Count missing issues and report native forecast skill on common leads separately from extension. No fitting.

## Measured

Check all eligible releases at 25-hour centered and raw discharge with the same complete targets. Require at least 80% of targets per lead band for comparisons, strict lower average and median paired error on days 11–14 than flat extension and last reading, no first-week degradation, no more than 5% relative loss for any case by week, improvement across seasons and at least eight independent releases before further use. Report mean and signed changes, included and missing station periods. Do not pick ensemble members after verification.

## Results

Only 13 of 20 sampled issue dates included a Freeport forecast. The first seven, January 8 through April 8, had no FPOC1 QINE column. The usable sample begins April 23 and ends October 20.

On the last four days, mean error against centered flow was 78.47 m³/s holding the final forecast point, 104.53 for 48-hour recession, 95.95 for 96-hour recession and 83.09 for the bounded slope. Each recession lost over 5% on ten starts. Constant launch mean gave 117.24 and last reading 120.46.

Across the full 14 days flat continuation averaged 54.95 m³/s. Against instantaneous week-two flow, flat continuation gave 112.02 versus 150.29 for the last reading.

## Physics

The ending value of an issued forecast can carry real information about later releases. Reverting to an earlier river state removes that information.

## Prediction

A gain during November would have hidden systematic losses during the available earlier months.

## Decision

Reject routine relaxation. Evaluate winter coverage at a separate upstream station using its own forecast and gauge.

## Limitations

Development comparison during January–November 2026 at Freeport. Use the frozen USGS 11447650 discharge snapshot, UTC measurement timestamps and the historical NOAA CNRFC archives. Launch at 12 UTC the day after each file date, using only files timestamped before launch and readings timestamped no later than launch. The archive timestamp is a proxy for publication. Exact receipt history is unavailable. No protected windows, 2025 or private holdouts. Do not change operations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-storm-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-storm-transfer-20261229.json)
