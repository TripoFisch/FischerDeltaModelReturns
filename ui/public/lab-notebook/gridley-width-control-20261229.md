# How sensitive is mapped open water to a real change in reported stage?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-control-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

Earlier open-water extent correlated with the measured level, though the simplest optical mask was weak.

## Question

Do separate 2024 dates support a monotone shoreline response suitable for an independent check?

## Method

Use fixed green-minus-near-infrared sign, a raw digital contrast ratio ±0.10 stress and original 20 m water classification. Mask unusable scene classes. Require 90% usable reference corridor. Compare represented area with actual stage near acquisition. Estimate area-to-stage response using ordinary least squares and a median-slope alternative on 2024 only, report leave-one-date error and hold fixed before assessing 2026.

## Measured

Support at least five usable 2024 control days over 0.5 m of reported stage, two usable disputed 2026 days, four usable 2026 control days and at least two matched control days with the same release regime before interpreting a shift. Require a reproducible control response across spectral and classification masks, unchanged direction under a one-pixel shift, and an anomaly exceeding held-control error. If a gate fails retain an unresolved result. No water-level correction, fish inference or instrument diagnosis from imagery alone.

## Results

Across eight 2024 overpasses the gauge spanned 0.77 m. Rank correlation was 0.476 using green minus near-infrared signal and 0.905 using the scene classification.

Leaving each date out produced root mean square height errors of 0.279 and 0.298 m. The proposed temporary offset was 0.286 m.

## Physics

The two image measurements see the same bank but respond differently to vegetation and illumination. A higher correlation did not lower the absolute error.

## Prediction

The error of the proxy is comparable with the discrepancy being investigated.

## Decision

Do not adopt an optically derived level as ground truth. Retain the frozen calibration and compare all controls.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-control-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-control-20261229.json)
