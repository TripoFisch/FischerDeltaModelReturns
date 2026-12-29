# Would a cloud edge, scene alignment or ambiguous bank change that answer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-sensitivity-20261229.html) · Gridley shoreline and gauge context · 2026-12-29 · completed

None of the 80 combinations of clock, region and water mask met all criteria for interpreting a stage discrepancy.

## Question

Is any apparent stage discrepancy larger than plausible differences in water mapping?

## Method

Translate the fixed corridor by one 10 m pixel in all cardinal directions, vary the buffer, exclude class 7, try the raw contrast thresholds and independent scene classification. Repeat scores and support. Pair only matching observations and show area and fitted-stage disagreement explicitly. Quantify sensitivity to omitting each control scene and to the alternative archive clock.

## Measured

Support at least five usable 2024 control days over 0.5 m of reported stage, two usable disputed 2026 days, four usable 2026 control days and at least two matched control days with the same release regime before interpreting a shift. Require a reproducible control response across spectral and classification masks, unchanged direction under a one-pixel shift, and an anomaly exceeding held-control error. If a gate fails retain an unresolved result. No water-level correction, fish inference or instrument diagnosis from imagery alone.

## Results

The original optical mask provided three disputed but only one stable overpass in the calibrated area and stage ranges. The native classification provided one disputed and three stable overpasses.

No combination provided the two matched same-year control dates required. Changing the footprint or spectral contrast cannot recover obscured or absent evidence.

## Physics

The optical label and the station reading measure different physical quantities. Large bank and cloud sensitivities are part of the result.

## Prediction

No supported estimate of the missing comparable levels survived the planned checks.

## Decision

Reject a stage adjustment inferred solely from this spatial record.

## Limitations

Imaging diagnosis only, without changing any reported level or model. Hold a fixed corridor from the two earlier 2022 Gridley crops. Select up to eight 2024 and ten 2026 optical dates using only scene identifiers, coverage, dates and cloud metadata before comparing levels. Use 1600 m squares with green, near-infrared and scene classification from public Copernicus Sentinel-2 imagery. No 2025. Keep actual scenes and raw California data private with hashes. Retain unsupported scenes, gaps and coverage limits.

The satellite comparison observes open-water extent at particular overpasses. Stage and computed discharge are dependent, and neither air imagery nor a later release independently measures water depth or the station datum.

## Reproduction

Run python -B verify_final.py public for the public evidence check. Follow reproduce.md for an offline rerun using the archived optical subsets, CDEC responses and 2022 reference crops.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-width-sensitivity-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-width-sensitivity-20261229.json)
