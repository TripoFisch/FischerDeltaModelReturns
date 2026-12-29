# Are path-length corrections large enough to matter for hydraulic timing?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-transfer-timing-20261229.html) · Independent river geometry · 2026-12-29 · completed

The new path changes local distances too little to move the estimated travel time by one model step.

## Question

The reference discrepancy gave sizeable local advection estimates in the previous study. What is the separate sensitivity to the length of a smoother constrained path?

## Method

Measure both the entire segment length change and the change from each original station to the downstream end. Use the previous local observed velocity, fitted velocity, kinematic and long-wave calculations at all former positive single-channel 2023 and 2024 sites in the six windows. Preserve uncertainty by resampling whole visits. Compare each scenario to the 900 second model step. Keep area-law and clock mismatches distinct.

## Measured

A sensitivity cannot establish measured transit benefit even if large. Any operational timing decision requires separate paired observations, a known upstream origin and a validated model of propagation. No sign or magnitude corrections based on the desired answer.

## Results

At Ripon the full path length increases by 141.8 m and the portion downstream of the registered station by 25.1 m. The latter implies median local advective changes of 39 and 64 seconds in 2023 and 2024.

Visit-resampled intervals are 33–65 and 42–65 seconds. Across 173 observations, neither the whole nor the downstream-only adjustment exceeds 900 seconds using any of the four speed scenarios.

## Physics

Station repositioning and path curvature can affect travel distance at very different scales. The calculation holds water properties fixed.

## Prediction

No observed downstream arrival is supplied to this sensitivity test. A true timing improvement remains unverified.

## Decision

Prioritize a paired hydrograph test of the larger river-reference displacements. No phase adjustment.

## Limitations

Sturgeon 2.1.3 offline research. Use previously studied 2017–24 USGS field snapshots and predefined new local 2020 and 2022 NAIP subsets via the same official California Department of Fish and Wildlife service. No new continuous flow series, 2025 or protected case. Only the new photographic windows test spatial transfer. The field record is already development evidence. Separate the image alignment, time sensitivity and actual field errors. Publish no raw photographs or individual survey histories. No production change.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. The derived spatial evidence comes from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and the original and new image subsets. Follow the offline instructions, then run python -B verify_transfer.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-transfer-timing-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-transfer-timing-20261229.json)
