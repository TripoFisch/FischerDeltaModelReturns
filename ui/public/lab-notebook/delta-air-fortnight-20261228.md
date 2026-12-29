# How much useful air forcing remains after the fifth day?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-fortnight-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Later weather helped even after the water response began to fade.

## Question

A long control run can drift and still have value as a slowly varying signal. The previous continuous blend lacked the decay rule.

## Method

Against the retained five-day response keep the earlier constrained heat equation, taper and station fallbacks. Continue direct daily forcing through day 14 with (1) the original daily air anomaly, (2) the trailing three-day mean anomaly, and (3) the new daily value discounted after day five by the historical lag-one correlation of the regional air anomaly to the power of extra lead days. Fit that correlation on consecutive 2021 and 2022 days only.

## Measured

On new and combined starts require smaller overall and second-week RMSE and MAE versus the five-day response, no day 14 or 90th percentile regression, no station loss over 5%. Also require gains over the seasonal model. Preserve the shorter method on failure.

## Results

Using the trailing three-day mean of air anomalies after day five reduced mean relative error by 2.47% overall, 3.03% in week two and 1.77% on day fourteen versus the five-day weather input.

Direct daily updates reduced whole-period error 2.33% and discounting by the earlier air persistence reduced it 1.34%. All three passed the 12 group and calendar checks against the shorter and seasonal forecasts.

## Physics

The first five days share the same weather effect. The stored temperature and the effect of later air both decay according to the fitted heat response.

## Prediction

These are additional improvements on previously examined summer and autumn dates. The calendars share many observations.

## Decision

Advance the trailing mean to independent implementation and an earlier season test. No live change.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Advance the trailing mean to independent implementation and an earlier season test. No live change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-fortnight-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-fortnight-20261228.json)
