# Does a water-seeking path make unrealistic shortcuts or loops?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-topology-20261229.html) · River line and bank geometry · 2026-12-29 · completed

All three coupled paths preserve segment topology. Two local alternatives do not meet length safeguards.

## Question

A nearest-pixel solution can appear accurate because it folds back along a bank or crosses a junction. How much geometric distortion accompanies the observed alignment gains?

## Method

Compare path length, end coordinates, crossing of nonadjacent segments, change in normalized spacing, zero-length steps, local turns and reversal of tangential direction relative to the original sampled line. Retain anchor flags, all endpoints and all results. Compare free local motion against the spatially coherent hypotheses. Identify where the same visible surface could belong to several channels. Do not reinterpret cross-stream shifts as true downstream velocity.

## Measured

Any added self-crossing, nonpositive step, new backward segment, altered endpoint or reach length change over 10% excludes that method. Report pre-existing issues independently. No automatic rerouting.

## Results

The selected center path adds no crossing, backward or zero step and keeps both endpoints fixed in all windows. The maximum change in local length is +4.51% at Newman.

The nearest-pixel option fails length at Bear, San Joaquin and Tuolumne. Midpoints also fail at Yuba and Yolo. The smoothed method and all three coupled methods pass.

## Physics

Avoiding abrupt independent lateral changes protects the amount of river being routed. A topology pass cannot establish which physical branch is correct.

## Prediction

Validity is a prerequisite for scoring the path. No downstream timing improvement follows from it alone.

## Decision

Retain topology checks in subsequent tests and disallow either failed local alternative.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-topology-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-topology-20261229.json)
