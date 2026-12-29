# Do the earlier three-hour pulses repeat in different seasons?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-pulse-20261229.html) · Gridley flow · 2026-12-29 · completed

Large observed release changes can help short forecasts, with a summer exception.

## Question

Can a recent release change identify a prospective Gridley event rather than a seasonal bias?

## Method

Repeat the earlier threshold using an hourly change at least 10 cubic metres per second and at least 8% of the larger release. Compare a fixed three-hour arrival with all changes, pulse-only and a measured flow hold. Use no observations after the issue. Score horizons of 1, 2, 3, 6, 12 and 24 hours with separate event and quiet starts, counting distinct events and false and missed changes.

## Measured

Require both short-horizon RMS and absolute error to improve in each supported season, preserve quiet conditions and avoid a gain depending on one isolated change. Do not infer a forecast arrival from retrospective correlation alone.

## Results

A three-hour translation cut third-hour pulse error from 61.48 to 14.18 m³/s in summer 2024 and from 62.60 to 17.73 in winter on the original common-history test.

In summer 2023 it worsened from 14.37 to 18.24. Neither summer 2026 trigger had measured starting discharge. The winter sixth-hour comparison was 88.22 against 48.08.

## Physics

These forecasts begin after an observed change. An actual future release is unavailable to the predictor.

## Prediction

Three hours is a useful lag during some operations. It is not a stable universal delay.

## Decision

Retain the pulse test for independent events. Do not change routine operation.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-pulse-20261229.json)
