# How quickly should a weather adjustment fade?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-relaxation-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Letting the weather effect weaken with water memory met the two fixed calendars.

## Question

The original balance changes both the inherited temperature and its response to air. A slow starting bias could be mistaken for weather response two weeks later.

## Method

Keep the weather and historical inputs fixed. Alternative one anchors the forecast to the locked seasonal answer and adds half the original gain times air departure through day five, carried by the earlier fitted water memory. Alternative two retains the equal blend but attenuates its entire correction with the fitted retention raised to the elapsed days. Alternative three uses the same gradual attenuation only after the fifth day. Test the original weights unchanged on both calendars. Keep the time horizon fixed at fourteen days.

## Measured

Require the six original group checks in both calendars including week two, day 14, 90th percentile, and worst site. No site switches. Require all errors on identical samples. These are now development starts.

## Results

The pulse alone passed five of twelve checks. Waiting five days before attenuation passed eleven. Beginning attenuation at issue passed all twelve and reduced average relative RMSE by 5.44%.

On the separate September 2024 interior warm event, error fell from 1.993 to 1.824°C. The less conservative initial blend had been closer at 1.631°C.

## Physics

The weighting discounts older weather information according to water memory. That assumption needs evaluation on more issue dates.

## Prediction

The strongest protection on these dates came at the cost of smaller gains during the warm event.

## Decision

Freeze immediate decay before examining the remaining weather vintages.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Freeze immediate decay before examining the remaining weather vintages.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-relaxation-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-relaxation-20261228.json)
