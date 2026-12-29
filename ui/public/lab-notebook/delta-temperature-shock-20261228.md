# Can an ongoing change warn of a large regional miss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-shock-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Recent common misses did not reliably warn of later warming.

## Question

Some shared misses may already be in progress at the forecast cutoff. Can we anticipate them using only completed earlier errors?

## Method

Preserve all center forecasts and earlier eligibility. First test expanding the next interval using the larger of the fixed group radius and the most recent seven fully elapsed starts' group 80th percentile absolute error at that lead. As a different mechanism use the latest fully elapsed one-day median signed residual across at least four other stations to extend only its corresponding side, fading linearly to zero after the next two days. Count intervals with no lead-one support and use the unchanged range in those cases.

## Measured

Compare both on identical seasonal records versus unchanged reflected ranges. Require no worse mean interval score overall and week two by group and year, coverage from 75 to 85 percent overall and no supported station, lead or fortnight below 70 percent. No tuning of thresholds, no live intervals or warnings.

## Results

The faster seven-start uncertainty estimate avoided higher interval scores in four of twelve comparisons. The directional peer adjustment did so in six. There were 306 early forecasts without four available peer errors.

Their lowest supported coverage was 50.73% and 44.62%, versus 44.01% originally. Neither approach achieved the 70% minimum.

## Physics

Information arriving after an abrupt change is too late to widen many forecasts that are already running.

## Prediction

The limited protection in the difficult period came with worse scores elsewhere.

## Decision

Reject both revisions. Evaluate genuine issue-time weather information before revisiting this event.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Use the uncertainty checks in reproduce.md with the locked temperature estimator and exact stored weather inputs.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Reject both revisions. Evaluate genuine issue-time weather information before revisiting this event.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-temperature-shock-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-temperature-shock-20261228.json)
