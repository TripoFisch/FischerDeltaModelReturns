# Where can the imagery constrain a revised planform without inventing a new branch?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-coverage-20261229.html) · River line and bank geometry · 2026-12-29 · completed

Six river windows permit a matched comparison of 487 positions across both seasons.

## Question

The two archived years include seven gauge positions on six routed axes and two tributaries with no local axis. What is the common, drawable and safely buffered segment for fitting an independent alternative on each axis?

## Method

Construct one combined path per river in the fixed cutouts, retaining overlapping Newman neighborhoods only once. Include available regions around both the original and nearest station coordinates with a 400 m neighborhood and a buffer for endpoint taper. Retain the same interior test positions for all fits. Record masked, absent and clipped supports by reach. Keep all reference layers and inputs under exact earlier checksums. Run synthetic cases for straight, offset, interrupted and competing-channel observations.

## Measured

Require fixed input digests, unchanged model geometry, identical arc-length labels and usable independent image coverage. A missing tributary remains explicitly unsupported. No comparisons across different target sets.

## Results

Seven registered stations share six river axes, with one combined window at Newman. All 623 original path labels fit inside the fixed buffers, and 487 are in the target scoring windows.

Twenty-eight full-path labels precede their first stored vertex. Clear and Cottonwood remain unsupported. The tests preserved endpoints and resolved the offset synthetic channel across an observation gap.

## Physics

Equal positions prevent a path from gaining credit merely by dropping a difficult reach. The points are spatially correlated.

## Prediction

These are historical geometry diagnostics. Archive revisions and seasonal imagery do not recreate an issued product.

## Decision

Use the shared 487 positions for the comparison. Preserve all source and support exclusions.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-coverage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-coverage-20261229.json)
