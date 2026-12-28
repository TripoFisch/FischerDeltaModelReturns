# What replaces the water at the two Mallard branches each tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/mallard-tide-sources-20261228.html) · Delta salinity · 2026-12-28 · completed

First Mallard lost salt during the first 25 hours on November 2 and gained it on November 19. Both branches lost much more salt later in the second replay.

## Question

Is the First Mallard loss driven by incoming fresher water, selective export or both?

## Method

Integrate actual substep inflow, outflow and their transported EC at each channel end over consecutive complete 25-hour blocks from issue. Show the tail separately. Resolve the signed mean change into incoming concentration contrast, selective export and water or tracer closure. Treat dispersed transport inside each channel as internal. Isolate the tidal return term for any affected end. Count units, direction and support. Flag relative water or tracer residual above 1 ppm on the inventory or throughput scale. Do not silently redistribute a residual. Report separately for channels 489 and 490 and their two ends each. Check the reserve controls against the previous branch profiles.

## Measured

Compare first, later and complete windows separately at the two November starts. Only claim a persistent sign when the starts agree. No correction inferred from these budgets.

## Results

Net change over 25 hours was −1,125 and +730 µS/cm at First Mallard. At Second Mallard it was −1,030 and +94. First Mallard lost 5,378 µS/cm over the next twelve complete cycles on November 19.

Three separate channel periods failed the 1 ppm water test. The 4.78 cubic metre discrepancy in block seven at Second Mallard accounts for +0.42 µS/cm. Tracer balance passed. Both archived sensor controls matched exactly.

## Physics

At First Mallard the net transfer at junction 398 changed direction between first tides. Fresh inflow and export of fresher water both mattered. A single first-tide explanation fails.

## Prediction

These are channel averages. Sensor skill is scored separately in the feeder trial.

## Decision

Trace the imbalance during divided flow steps and measure the salt entering the fork. Nothing was deployed.

## Limitations

Only two starts. The end transfers nearly cancel. Longer overlapping totals include some of the same flagged intervals.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Trace the imbalance during divided flow steps and measure the salt entering the fork.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/mallard-tide-sources-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/mallard-tide-sources-20261228.json)
