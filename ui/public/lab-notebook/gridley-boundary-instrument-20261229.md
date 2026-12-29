# How much ensemble undercoverage could a measurement tolerance explain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-instrument-20261229.html) · Gridley flow · 2026-12-29 · completed

Gauge uncertainty could explain some close misses but cannot close the full ensemble gap.

## Question

The raw daily ranges missed all complete summer days. Is the gap larger than reporting precision and modest gauge error?

## Method

Retain the 24-hour-complete day requirement and the original unrounded interval hits. Separately compare central 80% and full range overlap with half a cubic foot per second, plus or minus 2%, 5% and 10% of each measured daily mean. These are sensitivity cases, not confidence bounds. Compare station flags, missing hourly support, zero-range counts and daily errors. Repeat the sealed transfer.

## Measured

A tolerance overlap is not a hit. Keep absences, errors in physical units and all raw scores. Do not infer instrument reliability from the model residual.

## Results

Allowing overlap with a hypothetical 5% tolerance increased summer central-range hits from zero to 54 of 93 days.

Winter increased from 2 to 15 of 52. Even a 10% tolerance reached just 18 winter days.

## Physics

These percentages are observation-error scenarios. No independent calibration demonstrates a 5% or 10% sensor error.

## Prediction

Tolerance overlap does not equal empirical forecast coverage, and most winter days still missed.

## Decision

Retain measured scores and show sensitivities separately. Seek instrument and rating uncertainty metadata.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-instrument-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-instrument-20261229.json)
