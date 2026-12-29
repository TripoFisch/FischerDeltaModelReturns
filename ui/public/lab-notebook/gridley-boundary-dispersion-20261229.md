# Does a release pulse arrive as a sharp front or a dispersed packet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-dispersion-20261229.html) · Gridley flow · 2026-12-29 · completed

A fitted broad response improved pooled short leads but blurred important winter changes.

## Question

Can a causal spread of arrival times improve placement of a release increment without changing delivered flow?

## Method

Use normalized nonnegative kernels over integer delays. Compare a three-hour translation, a distributed cascade and a constrained travel-time distribution fitted on 2021 and 2022 changes only. Require unit sum. Test high and low release conditions split at the training median. Reconstruct a change from the in-flight portion of past releases relative to its modeled value at launch. Select the lowest 2023 error through six hours. Report impulse and sustained tests separately.

## Measured

Require the event and quiet-start controls of the pulse experiment, consistent sign and conserved step response. A fit to training increments alone cannot support a hydraulic change.

## Results

The low and high release split at 84.67 m³/s gave 4.65 m³/s across the pooled 2023 short leads. A three-hour lag gave 5.61.

At the third hour of 14 eligible winter pulse starts, that selected lag model gave 34.44 against 17.73 for simple translation and 62.60 for holding steady.

## Physics

Nonnegative travel weights preserve a sustained release. A broad response can delay the front of a large change.

## Prediction

The quiet-period advantage did not transfer to the main event test.

## Decision

Preserve the registered selection in the published comparisons. Reject it as a general replacement.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-dispersion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-dispersion-20261229.json)
