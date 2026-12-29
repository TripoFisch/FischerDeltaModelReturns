# Does forecast air temperature change carry into Delta water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-forecast-air-change-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

The change from one air day could help briefly and then overshoot.

## Question

The regional water estimate missed a shared warming. Can changes from a prior air forecast improve the seasonal temperature calculation?

## Method

For eligible fixed origins use change in the average of the same three air phases over the control run from its day-zero value. Remove the expected change of the fixed seasonal water curve. Feed this difference through the historical one-day water memory as a first-order response. Compare five days of forcing then free decay with continuous forcing through fourteen days. Interpolate hourly from zero. Use the prior locked temperature prediction, guard and unchanged fallbacks. No parameter fit. Score the September event separately.

## Measured

Compare daily RMSE and MAE for days 1-2, 3-5, all days, week two and day 14. Require lower all-day and week-two RMSE and MAE and no day-14 RMSE increase in each group and eligible season, no site RMSE loss over 5%, no increase in 90th percentile absolute error. No use of the chosen warm spell to select a method. No change to fish indicators.

## Results

Five days of forcing cut average relative RMSE across the six scheduled groups by 6.15%. It met all safeguards in four groups. Continuing through fourteen days increased the average 0.65% and met them in only one.

One continuously forced interior replay of the September 2024 event reduced error from 1.993 to about 1.065°C. This warm spell had already been identified as a miss.

## Physics

A single anomalous day can make the subsequent temperature change look unusually strong.

## Prediction

One large event gain did not carry to the annual comparisons.

## Decision

Reject both initial recipes and examine the temperature baseline used to calculate change.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both initial recipes and examine the temperature baseline used to calculate change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-forecast-air-change-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-forecast-air-change-20261228.json)
