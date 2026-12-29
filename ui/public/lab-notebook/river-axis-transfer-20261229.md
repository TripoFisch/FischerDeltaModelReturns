# Do candidate paths improve in a later season without making other reaches worse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-transfer-20261229.html) · River line and bank geometry · 2026-12-29 · completed

The selected path gains 14.42 percentage points at 15 m. A saturated 30 m comparison prevents a full pass.

## Question

A channel line that matches one summer may fail after bed change, low water or vegetation growth. Does the selected 2020 path improve the earlier base alignment under a different water contrast?

## Method

Before opening later path results, hash all numerical procedures, the fitted 2020 paths, synthetic diagnostics and the 2020 ranking. Select the best legal 2020 alternative by equal-river typical distance to the primary indicator, breaking ties by 90th percentile, then smaller displacement. Gate geometric validity independently. Show every legal and failed alternative in the later 2022 comparison. Use leave-one-reach-out changes and paired reach resampling to expose geographic concentration. Keep the already viewed scenes diagnostic.

## Measured

Compare identical registered stations and distances. Require improved 2022 support at 5, 15 and 30 m under all three indicator thresholds, lower typical and 90th percentile distances, no river with a loss above 5 percentage points at 15 m, no path crossing itself, no endpoint change and modeled length changes under 10% for each corrected route. Preserve every adverse site, off-axis record and missing comparison. Any geometric pass still needs independent field or transport evidence. Existing data are diagnostic only.

## Results

The six-reach resampling interval for the 15 m change is +1.65 to +28.58 percentage points. Omitting one reach at a time gives +8.71 to +17.73 points. Bear gains 42.98 points, San Joaquin 32.65 and Stanislaus loses 2.13.

Mean river median distance falls from 5.10 m to 0.97 m and the mean 90th percentile from 20.37 m to 5.99 m. At the permissive spectral threshold both lines already achieve 100% within 30 m.

## Physics

The concentration of gains on two reaches and the limited number of independent river windows matter more than the pixel count.

## Prediction

The primary and stricter thresholds pass. The unchanged 100% result fails the strict improvement requirement at the permissive threshold.

## Decision

Keep the gate and seek separate river segments before any operational decision.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-transfer-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-transfer-20261229.json)
