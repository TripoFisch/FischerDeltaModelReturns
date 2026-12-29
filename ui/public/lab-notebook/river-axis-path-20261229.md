# Can a whole-reach optimization recover a curved channel through canopy and bridges?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-path-20261229.html) · River line and bank geometry · 2026-12-29 · completed

A continuous path favoring the interior of visible water improves later proximity across most reaches.

## Question

Nearest dark pixels can send a path across a road or a disconnected pool. Can a constrained, spatially coherent path do better while retaining fixed endpoints and preventing abrupt excursions?

## Method

Search over a sequence of lateral displacements along each 10 m sample of the fixed axis. Penalize squared offset, rapid cross-stream motion and poor 2020 water support. Solve the complete path by dynamic programming. Compare distance-to-water, a center-favoring interior depth transform, and an alternative that combines confidence from the three original thresholds. Retain the whole score vector and a synthetic trajectory for a missing observation segment. Keep the prior branch and endpoints fixed. Fit no corrections to the later image or field residuals.

## Measured

Compare identical registered stations and distances. Require improved 2022 support at 5, 15 and 30 m under all three indicator thresholds, lower typical and 90th percentile distances, no river with a loss above 5 percentage points at 15 m, no path crossing itself, no endpoint change and modeled length changes under 10% for each corrected route. Preserve every adverse site, off-axis record and missing comparison. Any geometric pass still needs independent field or transport evidence. Existing data are diagnostic only.

## Results

The 2020 fit selected the interior model. It displaced the line by an average of 10.82 m across rivers and at most 60 m. Local length changed between −0.034% and +4.51% with fixed endpoints.

In 2022, 15 m support was 95.85% versus 81.44% for the original, 92.61% for continuity alone and 96.08% for the combined-mask alternative. The earlier choice stayed fixed.

## Physics

The continuous route handles short interruptions and penalizes abrupt motion. The image-based interior term gives no physical depth.

## Prediction

Strong transfer on the primary water indicator did not clear every strict threshold. Neither flow nor water quality was scored here.

## Decision

Retain the locked interior model for independent geographic evaluation without a live map or routing change.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-path-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-path-20261229.json)
