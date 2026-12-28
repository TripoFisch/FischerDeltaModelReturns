# Which connections replace the salt in Old River each tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/old-river-tide-sources-20261228.html) · Delta salinity · 2026-12-28 · completed

Two junctions added salt during the first tide on the two fully initialized starts. Later, one of them removed salt in September and supplied it in November.

## Question

Do nodes 72 and 97 still dominate after a complete tidal cycle on independent historical waters?

## Method

Integrate actual substep inflow, outflow and their transported EC at each channel end over consecutive complete 25-hour blocks from issue. Show the tail separately. Resolve the signed mean change into incoming concentration contrast, selective export and water or tracer closure. Treat dispersed transport inside each channel as internal. Isolate the tidal return term for any affected end. Count units, direction and support. Flag relative water or tracer residual above 1 ppm on the inventory or throughput scale. Do not silently redistribute a residual. Track the whole 35-channel OH4 footprint, each open end, channel 115 at node 97 and the other incoming channels there and at 72. Separate internal junction exchange and local sinks.

## Measured

Contrast the first cycle with later complete cycles and report both selective freshwater export and saltier inflow. Require the same sign in all supported cases before calling a mechanism repeatable. Diagnostic only.

## Results

On September 3 and November 19 the first 25 hours changed conductivity by +0.05 and +50.80 µS/cm across 35 channels. Nodes 72 and 97 together contributed +13.79 and +47.72 before other junctions and interior terms.

Over the next twelve complete cycles node 72 contributed −370.74 and +59.73 µS/cm. Node 97 contributed +635.16 and +31.34. None of the Old River control volumes failed the 1 ppm balance screen.

## Physics

The water entering junction 97 through channel 115 was saltier than the Old River average in both initialized cases. Exchange at junction 72 was less consistent.

## Prediction

A positive contribution to a modeled reach does not establish a forecast improvement.

## Decision

Keep both directions of exchange. Test the observed supply from Holland Cut. Nothing was deployed.

## Limitations

October 3 and November 2 lacked Highway 4 readings for initialization. On November 2 the later sign at junction 97 reversed. These observations cannot justify a constant correction.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Keep both directions of exchange. Test the observed supply from Holland Cut.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/old-river-tide-sources-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/old-river-tide-sources-20261228.json)
