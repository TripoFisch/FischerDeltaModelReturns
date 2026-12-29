# Are the issued ensemble members useful uncertainty estimates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-spread-20261229.html) · Gridley flow · 2026-12-29 · completed

The raw ensemble range missed nearly every daily measurement at Gridley.

## Question

How well do the provider and corrected historical ranges cover measured daily Gridley flow?

## Method

Compare raw ensemble central 80% intervals with memberwise anchoring, residuals from 2023 only, and an ensemble spread supplemented by launch error. Retain supported targets, day 14, coverage, interval widths, proper interval score and event probability error on the fixed change threshold. Do not create a synthetic raw agency horizon.

## Measured

Require 75–85% pooled and final-day coverage, reduced interval score, credible event probabilities and unchanged point forecasts. Disclose short horizons and small samples separately.

## Results

Of 93 complete out-of-training summer days the central 80% range covered none. It covered only 2 of 52 complete winter days and 0 of 4 final winter days.

Adding the 2023 release-control residuals covered 3 of 4 final winter days but produced a mean width of 323.5 m³/s. First-day alignment cannot change the final day.

## Physics

Hydrologic ensemble members can share a release schedule. Their count is not the number of distinct modes of reservoir operation.

## Prediction

Raw member spread does not quantify the uncertainty seen at this gauge.

## Decision

Reject these bands as public forecast errors.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-spread-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-spread-20261229.json)
