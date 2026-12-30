# Does floodwater outlast the river pulse in Yolo Bypass?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-lift-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The Yolo Bypass flood gauge and Landsat shared only two usable dates in early 2011. That was too little evidence to estimate drainage.

## Question

Can the measured flood hydrograph, terrain and a delayed release explain where water remains on a second Delta floodplain?

## Method

Pair public daily gauge measurements with cloud screened Landsat 5 observations and 3DEP terrain near Woodland. Compare a present-flow rule with retained water and an independent image-persistence control. Withhold the date being tested from each relationship.

## Measured

Report scene support, coverage, errors by date and sensitivity to extent, terrain connectivity and cloud exclusions.

## Results

The archive contained 79 approved daily flows, 1–14 January and 18 February–23 April 2011. Nine Landsat 5 overpasses covered the window. Five were sufficiently clear, but only 5 January and 11 April had measured flow as well.

The two overlapping records were 87.2 and 104.8 m³/s. Both geometry widths and both cloud buffers left two paired dates, below the minimum of four.

## Physics

The gauge documents real floodway flow, but its overlap with imagery is sparse.

## Prediction

Historical floodway diagnostic only. No operational or forecast score changed.

## Decision

Stop the single-year fit. Preserve the failed support test and separately register the cross-year comparison.

## Limitations

A missing daily discharge is not proof of a dry bypass. Nor is the station flow a direct measure of plot-scale drainage or pumping. No flow was imputed.

The configured position differs from the station coordinates by 28.6 m. A daytime overpass sees one moment within a daily mean.

## Reproduction

Follow README.md in tools/validation/delta_flood_lift_20261230. Fetch the station and image windows, then run verify.py offline. The complete acquisition cache remains outside the repository. The numerical replay matched all seven result files.

## Record history

- 2026-12-30 · Registered before retrieving the 2011 gauge and scene records or computing the new diagnostics.
- 2026-12-30 · Completed the registered study and repeated the shared diagnostics offline. All 1,042 count checks passed. No operating assumptions changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-lift-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-lift-20261230.json)
