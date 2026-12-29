# Does the existing one-day transition improve the agency forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-control-20261229.html) · Gridley flow · 2026-12-29 · completed

The standard one-day correction helped first-day winter error and had little effect over two weeks.

## Question

How much of the Gridley error is already present in the supplied GRIC1 values, and what does Sturgeon add?

## Method

Read production forecast functions without editing them. Apply the fixed 24-hour join to a single eligible provider issue, report its anchor, last measured value, day-one and later errors. Compare raw GRIC1, holding a recent measurement, holding the preceding 24-hour mean and the existing transition. Separate measurements known before the NOAA cycle from those available by a later 08 UTC launch. Preserve unsupported agency tails. Fixed cycles begin at 12 UTC the day before the 08 UTC launch. Analyze May 26, June 9, July 1 and August 3 in 2023 for development, then the same dates in 2024 and 2026. Add February 1, February 15, March 1 and March 15 of 2026 after locking, provided the archives are supported and outside any protected date. Preserve unsupported starts. For the initial six hours also retain event-triggered starts when the previously defined pulse threshold is crossed using only earlier measurements. Use all raw eligible hours, including unfavorable ones.

## Measured

Require smaller hourly RMSE and MAE than the fixed transition and holding steady on matched points. Show day 1, week 2, day 14, 90th-percentile absolute error, bias, availability and losses. Require no higher day-14 error or tail, no increase over 5% at an individual station or season, clock and instrument sensitivity and no new false or missed major changes. Separate gains from shared input, later observations and independent predictors.

## Results

On the 96 winter first-day hours, raw ensemble mean error fell from 4.55 to 3.72 m³/s. The last measurement gave 36.30.

Across 1,339 winter hours the raw and joined errors both round to 80.71, above 62.69 for holding the gauge and 60.83 for the prior day's mean.

## Physics

The join removes an initial level mismatch. It cannot anticipate a new release after day one.

## Prediction

The winter benefit on day one reversed on longer leads. The summer 2026 join worsened first-day error from 1.79 to 1.85.

## Decision

Retain this as a shared-input baseline only.

## Limitations

Sturgeon 2.1.3 research. Compare common dates and units. Keep raw effective and observed CDEC timestamps and quality flags, and archived product availability times. Use 2021–22 for fits and 2023 for development. Previously seen weather and water observations in 2024 and 2026 remain retrospective. Make no use of 2025 or reserved dates. Preserve the separate late-winter transfer until code, methods, selection and thresholds are locked. Never treat the agency forecast as an independent challenger when that same product supplied the input. No deployment or forecast change.

Retrospective analysis. No live forecast, alert, fish indicator or public score changed.

## Reproduction

Restore the earlier receipts and matched archived inputs in an isolated workspace. Follow the offline instructions, then run python -B verify_gridley.py all with the separate acquisition cache. Without that cache the source links, results and original public-file checksums remain available.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gridley-boundary-control-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gridley-boundary-control-20261229.json)
