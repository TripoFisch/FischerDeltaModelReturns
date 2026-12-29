# Would changing station references materially change hydraulic travel time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-axis-travel-20261229.html) · River line and bank geometry · 2026-12-29 · completed

Several station corrections could imply delays larger than the model's 15-minute interval.

## Question

A line can improve geographic overlap while introducing a time shift in the transport calculation. How large is the implied effect at the field discharges, and where do unsupported headwater positions dominate?

## Method

Use time-separated earlier hydraulic cross-section fits through 2022 and the actual positive single-channel 2023 and 2024 field discharges. Compare current and alternative station-reference distances in the routed network. Bound advective delay changes with observed local discharge divided by area, the fitted speed, and a simple long-wave celerity sensitivity. Include a separate calculation for the candidate path-length changes. Keep source substitutions, extrapolation, absent support and impossible segment order explicit. Compare timing changes to the 15-minute model interval. These local controls do not solve the unsteady routing equations.

## Measured

Use one arithmetic control matched to each valid observation. A delay bound alone cannot justify an operational movement. No claim of measured travel time, tide phase or downstream skill.

## Results

Across 384 eligible records at 21 direct stations including unchanged sites, the stable six changes exceed 15 minutes in 117 cases using local observed velocity, 123 using the fit, 79 under a kinematic wave and zero under the gravity-wave sensitivity.

Wheatland's median upstream-to-station advective shift is +64 and +115 minutes in 2023 and 2024. Ripon's is −60 and −99 minutes. The remaining distance from a moved release to the outlet changes in the opposite direction.

## Physics

Local water motion and wave propagation have distinct speeds. A coordinate change could affect advection without moving a flood wave by the same amount.

## Prediction

The calculation is a sensitivity at measured flow. It cannot identify true propagation speed, travel lag or forecast error.

## Decision

Require paired upstream and downstream measurements before altering any transport distance.

## Limitations

Sturgeon 2.1.3 internal research using the earlier 2017–24 field record and the two archived USDA NAIP seasons via CDFW. Inputs have been inspected previously. No new holdout claim. The 2020 image is the only one allowed for fitting a path. The 2022 image is for transfer diagnostics only. Keep all 2025 and other reserved periods closed. Aerial contrast on summer imagery establishes neither flood connectivity nor water depth. Do not move a production gauge or change a live file.

The numerical tests are isolated research only. No production change. Shape comparisons condition on observed discharge and cannot measure an issued forecast. Spatial evidence derives from USDA NAIP via CDFW under Creative Commons Attribution.

## Reproduction

Use an isolated workspace and restore the separately archived 2017–24 survey responses and both USDA NAIP image archives. Follow the offline instructions, then run python -B verify_axis.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-axis-travel-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-axis-travel-20261229.json)
