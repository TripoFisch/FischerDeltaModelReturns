# Can the frozen correction run on a new thermometer without any station names?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-library-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The independent opt-in estimator reproduced all 4,841 historical station forecasts.

## Question

The monthly and location checks supported the temperature update. Can we reproduce those results with a small, independent opt-in implementation?

## Method

Carry the earlier four annual windows in a station-independent function using only timestamped water temperatures. Accept precomputed solar and cycle forecasts from the caller. Require training before issue, minimum seasonal coverage, the same UTC issue hour, eligible sample counts, calibration and use of receipt timestamps by default. Explicitly request retrospective mode for clocks lacking receipts. Preserve guarded or unsupported controls unchanged. Run the public Python entry point against the locked research calculation for every supported station-issue in all three seasons. Do not change the live path.

## Measured

Require agreement on each forecast to 1e-9 C, three-year support, identical outcomes with later data changed, and targeted tests for incomplete, duplicated, stale or late records. Promote only the reusable opt-in estimator after passing. No new credit for the same observations.

## Results

There were 1,627 eligible starts in 2023, 1,629 in 2024 and 1,585 in 2026. The largest forecast discrepancy across every hour was below 0.000000000001°C.

The new estimate changed 4,075 starts. Unsupported and suspect starts keep the reference. Truncating future records gave identical outputs. Six targeted tests cover timing, receipt, missingness and the analytic decay law.

## Physics

The estimator uses seasonal history and externally supplied cycle and solar forecasts. No station identity determines its parameters.

## Prediction

This verifies the same replays with an independent implementation. It adds no new season of evidence.

## Decision

Retain the optional Python library for local research with explicit historical mode. Live forecasts and flags are unchanged.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the temperature section in reproduce.md and the input hashes in receipts.json. The calibrated method is optional. Keep measurement-time evaluation separate from live operations.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the optional Python library for local research with explicit historical mode. Live forecasts and flags are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-library-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-library-20261228.json)
