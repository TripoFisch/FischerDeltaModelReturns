# Does the revised Oroville volume alter an apparent water-budget error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-reservoir-20261229.html) · Gridley flow · 2026-12-29 · completed

A change in the official storage basis created a large apparent flow at Oroville.

## Question

DWR changed the storage survey on July 1, 2024, a forecast launch date. How large is the recorded discontinuity compared with plausible inflow and release?

## Method

Check CDEC ORO storage increments across the DWR transition. Bound by actual timestamps. Use 3,537,577 acre-feet before the transition, 3,424,753 afterwards, with the effective date based on the reported storage stamp. Check both clocks and both fixed conventions. Compare a storage-change rate diagnostic against issued ORDC1 reservoir inflow and THA release at matching timestamps. Split the clock ambiguity and any gap in storage. Do not treat gross capacity as available flood storage or correct a series by a constant difference.

## Measured

Use DWR's June 2024 survey announcement and archived CDEC measurements. Distinguish topographic revision from release, measurement resolution and omitted withdrawals. No inferred operating rule from a diagnostic.

## Results

A one-hour difference across the July 2024 survey transition removed 136.26 million m³ from the reported series, equivalent to −37,849 m³/s.

DWR replaced the reported gross capacity of 3,537,577 acre-feet with 3,424,753. The size of the capacity revision does not specify a correction at every water level.

## Physics

The storage discontinuity is consistent with a measurement-basis change. It cannot be used as a measured physical release.

## Prediction

The evidence identifies an invalid differencing interval, not a forecast improvement.

## Decision

Keep both original readings and guard the inferred water balance across the survey change.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-reservoir-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-reservoir-20261229.json)
