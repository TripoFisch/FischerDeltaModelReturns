# Can a divided canal explain the Victoria Canal salinity error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-parallel-canals-20261228.html) · Delta salinity · 2026-12-28 · completed

Victoria has two parallel waterways. Carrying a separate salt concentration along each side helped the southern branch on one start and hurt on three.

## Question

Does resolving the two sides of the berm at Victoria Canal improve the monitored branch without harming nearby channels?

## Method

Resolve the two channels visible in the Delta DEM at 228-230 through the original network. Use the existing end junctions, adding separate paths through the two intermediate drain nodes. Infer representative storage and wide-channel conveyance fractions at 1 m NAVD88 from perpendicular profiles. Repeat at 0 m as sensitivity. Split farm inputs and withdrawals by storage in the absence of branch-specific records. Preserve the original flow, volume and branchwise continuity with a common conveyance correction along the path. Compare the repaired control, a velocity-neutral split, split branches with full mixing at internal nodes and branches kept separate between outer junctions. Use the original station chainage. Score the southern side in the published monitoring plan as primary and the combined section as sensitivity. No tuning, no new salt or water sources. Check the separate paths as an end member, since an opening can be submerged.

## Measured

Check matched errors, hold and 25-hour mean on the same records as the other river tests. Require lower full-period RMSE at Victoria Canal on every eligible start, no other station over 1 percent worse, no negative or nonfinite values, and relative budget residual below 1 ppm. Require improvement beyond neutral splitting, robust to the vertical reference, validated path connectivity and monitoring location before recommending adoption. Treat ambiguous bed separation and unknown withdrawals as research limitations.

## Results

The station in the monitoring plan projected to 393 m versus 399 m in the model. The display listing projected to 224 m. Retain the existing sampling distance.

The southern branch lost to holding the last measurement on the same three starts as the original. Reference level sensitivity did not establish a reliable improvement.

## Physics

The dividing berm remained above the higher reference in 102 of 119 usable sections. At this reference the southern branch took 59 percent of storage and 63 percent of throughflow in the calculation.

## Prediction

The separated southern path lowered the October error by 0.0013 µS/cm. The largest loss was 0.581 in early November.

## Decision

Keep the present solver. Resolve the real gaps and withdrawals before connecting additional paths. Nothing was deployed.

## Limitations

No observations of the signed discharge split. Farm fluxes were distributed by storage. The fully mixed and separated calculations bound a modelling choice.

These are historical experiments with no matched DSM2 forecast. The early periods used observed boundary conditions. The November 19 archive is sparse and ends after 332 hours. Observation times alone do not establish real-time availability.

## Reproduction

Use the frozen plan and field report in tools/validation/bay_channel_shapes_20261228. The scores can be checked from the archived arrays with Python, NumPy and pytest. Mapping dependencies are in receipts.json. The full runs also require the private offline packages and matching compiled solver.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed on the research guest. Keep the present solver. Resolve the real gaps and withdrawals before connecting additional paths.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-parallel-canals-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-parallel-canals-20261228.json)
