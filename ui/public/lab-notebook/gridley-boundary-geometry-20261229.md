# Which river element best follows mapped Gridley observations?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-geometry-20261229.html) · Gridley flow · 2026-12-29 · completed

Moving one cell did not solve the Gridley flow error.

## Question

Did moving the check one element downstream matter on the same archived release and provider forecasts?

## Method

Use the earlier mapped discharge site and the surveyed Gridley chainage, existing model grid and channel travel calculation. Reconstruct a controlled Feather reach with the historical measured area relation, release and lower-site carry, and the same Gridley transition. Contrast both element positions and direct boundary at matched timestamps. Vary wave speed up and down, compare fixed-area and historical area alternatives, and retain old and new cells regardless of their outcomes.

## Measured

Preserve the surveyed cross-section and score-registration correction. Do not infer production accuracy or alter geolocation from a cleaner numerical fit. Distinguish a controlled reconstruction from an archived live run.

## Results

The projected site is at 12.196 km and the registered flow point at 11.336 km. With measured historical areas, elements 11 and 12 gave 24.67 and 24.12 m³/s in summer 2024.

The same ordering reversed in summer 2026 and winter. Winter element 11 gave 80.73 and element 12 gave 80.98, both above the 80.71 boundary error.

## Physics

In a controlled reach, changing wave speed and the area relation moved the predicted values very little compared with boundary uncertainty.

## Prediction

The plotted nearest element sometimes looked better. Its advantage did not persist.

## Decision

Keep the registered element until an independent location and travel audit supports a change.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-geometry-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-geometry-20261229.json)
