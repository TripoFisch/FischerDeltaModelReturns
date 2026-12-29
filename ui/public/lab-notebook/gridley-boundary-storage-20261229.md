# Does the upcoming inflow fit in the physical reservoir?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-storage-20261229.html) · Gridley flow · 2026-12-29 · completed

A simple reservoir headroom calculation introduced spurious downstream changes.

## Question

Can a finite-volume limit around archived reservoir inflow identify a release increase without access to the future gates?

## Method

Use the dated gross capacity and the initial ORO storage. Test the uncorrected ORDC1 issued inflow forcing with held release, and a recent residual-loss estimate inferred from the 24-hour launch storage change, measured release and issued near-launch inflow. Never estimate that residual across the survey change. Preserve a minimum field-based lower-route delay of three hours and total released water. Compare an immediate overflow cap, a 24-hour rolling advance that preserves headroom, and a routed pulse only. Keep dated, old and new surveyed capacities separate. Omit new survey knowledge before the DWR publication except as a labeled retrospective sensitivity. Diagnose any starting excess rather than dumping it as flow. This is an experimental signal of storage stress, not an operating policy.

## Measured

Use matched Gridley discharge, flow-change errors and signed volume balance. Retain cases with no new release response. No operational deployment or claim that high flow is safe, required or authorized. Compare the full and common valid tails separately. Never use the future measured storage to drive a prediction.

## Results

In summer 2024 the simple pulse control gave 25.49 m³/s. The immediate storage cap gave 32.59 and starting excess release earlier gave 31.28.

The residual correction returned to 25.49. No advance response occurred in summer 2026 or winter, leaving their pulse scores unchanged.

## Physics

Gross capacity is not the reservoir operating target, and a volume bound cannot supply the actual release schedule.

## Prediction

The active cases worsened and the inactive ones supply no evidence for the rule.

## Decision

Reject the rule for predicting operations. Retain a diagnostic of storage pressure only.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-storage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-storage-20261229.json)
