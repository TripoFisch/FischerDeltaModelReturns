# Can visible banks improve an axis without changing the registered stations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-local-20261229.html) · River line and bank geometry · 2026-12-29 · completed

Nearest-pixel and midpoint corrections can add unrealistic lengths. Smoothing reduces that risk.

## Question

Some fitted line segments follow exposed margins. Would local lateral movement toward visible channels help at the same positions one image season later?

## Method

At each station-independent 10 m interval scan a cross-stream normal at 2 m intervals across a fixed 128 m corridor. Use only the 2020 primary coherent water mask. Compare a nearest-wet correction, a midpoint of the nearest contiguous wet interval, and a spatially smoothed version of those midpoints. Taper all shifts to zero at fixed segment endpoints. Keep a position unchanged when no local interval is visible. Test all against the unaltered line at the same distance labels using 2022 only for evaluation.

## Measured

Compare identical registered stations and distances. Require improved 2022 support at 5, 15 and 30 m under all three indicator thresholds, lower typical and 90th percentile distances, no river with a loss above 5 percentage points at 15 m, no path crossing itself, no endpoint change and modeled length changes under 10% for each corrected route. Preserve every adverse site, off-axis record and missing comparison. Any geometric pass still needs independent field or transport evidence. Existing data are diagnostic only.

## Results

Moving each point independently to its nearest wet pixel lengthened the Bear path by 40.1%. Moving to the local wet midpoint lengthened it by 52.6%. Three of six nearest-pixel and five of six midpoint windows fail geometry checks.

Smoothing passed geometry tests and improved later equal-river 15 m support from 81.44% to 91.72%. Unsmoothed methods gave 91.32% and 92.49% but were already disqualified.

## Physics

Potentially disconnected or shadowed water pixels can pull adjacent positions toward different threads. A path needs longitudinal coherence.

## Prediction

The smoothed option fails the full all-threshold gate despite better primary proximity.

## Decision

Reject free local moves. Keep smoothing as a comparison to the constrained path.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-local-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-local-20261229.json)
