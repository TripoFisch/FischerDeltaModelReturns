# Does tighter hydraulic convergence fix the small water imbalance at Mallard?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-water-closure-20261228.html) · Delta salinity · 2026-12-28 · completed

Tightening the flow solver increased water-balance flags from 497 to 880 in the two November replays.

## Question

Can the unexplained water in the two marsh branches account for their large errors in salt?

## Method

At every 300-second step after each November start, compare stored water change to the weighted flows at both ends in channels 489 and 490. Compare all 553 channels too. Identify the worst step, the first 25 hours, every complete 25-hour window and the partial end. Compare the current tolerance of 0.0001 m to the native solver default of 0.000001 m in the same expanded driver. Repeat the tracer forecast at both sensors and eight guard gauges on the same dates. Reuse the original control runs. Report time cost and unchanged source hashes.

## Measured

Count failure above one part per million of summed inflow, outflow or maximum endpoint inventory, whichever is greatest, for a block. Require all flagged marsh blocks to clear, fewer network flags, no new marsh flags and a closed tracer budget. Claim a material contribution to the errors only with at least 5 percent lower pooled RMS at each marsh station with no event loss and no guard regression above 5 percent. Sensitivity only. A change in default precision also requires independent verification and performance testing.

## Results

Under the original tolerance, 199 and 298 of 7,742 channel periods exceeded 1 ppm. Under the tighter tolerance the counts were 424 and 456. Flagged marsh periods rose from three to five.

At First Mallard RMS remained near 1.109 PSU and at Second near 1.611. The tighter runs took 208 and 266 seconds including initialization, simulated water, transport and scoring inputs.

## Physics

The imbalance moved to different periods when convergence changed. Hundreds of channels crossed the threshold together. This suggests a shared time-step issue.

## Prediction

At each marsh sensor the change in pooled RMS was less than 0.00001 PSU.

## Decision

Keep the original tolerance. Examine how partially completed steps are handed to transport. Nothing was deployed.

## Limitations

The first November 2 attempt stopped before simulation while printing a compound channel name. The run was repeated with a text label. Timing is an end-to-end cost under shared load.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Measurement times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_tidal_flux_20261228. The reports can be checked from the archived arrays with Python, NumPy and pytest. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Keep the original tolerance. Examine how partially completed steps are handed to transport.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-water-closure-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-water-closure-20261228.json)
