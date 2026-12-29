# Is the sequence of thermal errors portable from gauge to gauge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-locality-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Averaging local and regional histories slightly reduced the pooled excursion score.

## Question

Temperature swings and timing vary across the watershed. Independent location estimates might improve over a shared one.

## Method

On exactly the verified rows in delta-thermal-sequences test the site-only trajectories with reflected signs, an equal probability mixture of local and pooled reflected trajectories, and the unreflected pooled history retaining signed regional bias. Preserve the within-week dependence. Include mean absolute error of predicted days and event probability score, event prevalence and unaltered measurements.

## Measured

Require lower excursion Brier score than pooled reflection and deterministic, with no increase in absolute count error, across every supported comparison. Report missing support and both periods. Do not infer fish abundance, catches or safe conditions.

## Results

Across both indicators the mixed probability scored 0.0540, compared with 0.0545 locally, 0.0548 regionally and 0.0567 using signed regional errors.

The mixture beat the deterministic excursion estimate in 19 of 24 checks. Mean count error was 0.535 days. The local and signed alternatives gave 0.533 and 0.527, all above the 0.436 deterministic error.

## Physics

The earlier weeks are overlapping samples of local and regional temperature variation.

## Prediction

No estimate protected both the count and the event score throughout.

## Decision

Reject all three as replacements. Keep the supporting probability tables.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject all three as replacements. Keep the supporting probability tables.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-thermal-locality-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-thermal-locality-20261228.json)
