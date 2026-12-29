# Does this weather benefit depend on an exact starting temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-air-calibration-stress-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Both directions of the thermometer stress left the weather result eligible.

## Question

A thermal anomaly can differ across a river section. A warm sensor bias could make even a well-timed heat wave appear to worsen predictions.

## Method

Using the original seasonal curve and locked weather response, perturb all pre-issue temperatures at each evaluated station by plus and minus 0.3°C. Apply the identical shift to both short and long reference predictions and the cycle terms, hold anomaly calibration and pre-existing suspect flags fixed, then recalculate the two methods. Use identical unperturbed target observations. Report daily RMSE, MAE, tail, day 14 and worst site on all original years. Reproduce the zero shift first.

## Measured

Apply all delta-forecast-air-change comparisons to each directional shift and identify any losses. No retuning, no claims about instrument accuracy and no operational activation.

## Results

The independently generated zero-shift scores matched the scheduled control over all years and all twelve sites.

Adding or subtracting 0.3°C to starting observations and the matching references left all six year and region checks passing in each direction.

## Physics

The shifts represent a local starting offset. The exercise does not establish actual calibration error or model the simultaneous drift of future readings.

## Prediction

Neither common shift removed the advantage over the similarly shifted seasonal reference.

## Decision

Retain the weather method for local research. Do not correct measured data.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Retain the weather method for local research. Do not correct measured data.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-air-calibration-stress-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-air-calibration-stress-20261228.json)
