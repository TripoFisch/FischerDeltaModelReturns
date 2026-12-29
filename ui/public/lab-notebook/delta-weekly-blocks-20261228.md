# Are the exposure results stable without consecutive forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-weekly-blocks-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Keeping whole weeks together beat independence for each of the fourteen calendar offsets.

## Question

The same weather can appear in many correlated station-weeks.

## Method

Use each of the fourteen possible 14-day offsets starting July 1. Within each offset compare deterministic weather and seasonal counts on the complete weeks from delta-thermal-duration. Compare the previous paired probability scores for the joint pooled alternative, deterministic weather and independence. Show absolute error and Brier differences for each offset and each range on equal support. Keep all dates and both periods in the original report.

## Measured

Require the same direction on all offsets before reporting consistency. Count unsupported blocks. No inference of independent locations or new holdout data.

## Results

Probability scores for both indicators improved in all fourteen offsets against both independent draws and past local frequency. Against the deterministic prediction the improvement held in 13 white and 14 green offsets.

Weather reduced count error versus the seasonal forecast on 12 offsets for the white range and all 14 for green. Every offset had supported weeks.

## Physics

Within each offset the starts are fourteen days apart. Adjacent offsets still share weather and stations.

## Prediction

The advantage over independent daily draws was consistent. Some comparisons against other references reversed.

## Decision

Report all offsets and avoid claiming universal improvement for count prediction.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Report all offsets and avoid claiming universal improvement for count prediction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-weekly-blocks-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-weekly-blocks-20261228.json)
