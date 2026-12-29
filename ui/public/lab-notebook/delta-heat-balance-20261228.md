# Can the body of water itself set the response to a forecast heat wave?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-balance-20261228.html) · Bay-Delta water temperature · 2026-12-28 · completed

Averaging two predictions through a five-day weather pulse passed all six initial checks.

## Question

The seasonal anomaly memory combines slow hydrology and repeated weather. Counting both as air response could overstate the transfer.

## Method

Fit next water departure from normal to its earlier departure and the corresponding same-day GEFS proxy anomaly in 2021 and 2022 only. Constrain both coefficients nonnegative and their sum at most one. Compare the effect of air alone added to the seasonal forecast, a coupled replacement retaining the earlier endpoint and hourly tidal cycle, and an equal blend of the coupled and seasonal predictions. Evaluate forcing through day five with free decay and through day fourteen. No local tuning after evaluation.

## Measured

Apply the same six group and season gates as delta-forecast-air-change. Report tails, worst sites, support and the September diagnostic under the identical mask. Keep unsupported and flagged estimates unchanged.

## Results

The five-day blend improved mean relative daily RMSE by 9.27%. The fourteen-day version improved it 11.37% but passed only four checks.

Using just the fitted equation for the evolving background passed three checks at each horizon. Adding only a pulse passed three with short forcing and none with continuous forcing.

## Physics

Constrained weights keep yesterday’s temperature and today’s weather from amplifying one another. These fitted relations do not identify a full thermodynamic budget.

## Prediction

One out of twelve candidate responses met the fixed scheduled criteria.

## Decision

Lock the five-day blend for the separate calendar. Do not change any forecast yet.

## Limitations

The selection and 2023 test are finished and cannot be reused as fresh validation. Reference only the locked primary and the unaltered guarded control. The 2023, 2024 and 2026 starts represent 12 sites daily at 08 UTC July 1 through November 19. Temperature in degrees C, at least 18 hourly pairs per day. Measurement cutoffs are known, original receipt clocks are missing. Work stays local, with no change to live forecasting or fish warnings.

Historical availability is determined by measurement time. Operational lead time and fish behavior are unverified. No matching competitor forecast is available for these temperature tests.

## Reproduction

Follow the weather section of reproduce.md. Use the calibration dates and frozen weather archive records. Keep each control cycle intact. The separate two-vintage experiment also uses the preceding issue.

## Record history

- 2026-12-28 · Registered before evaluating the new candidate.
- 2026-12-29 · Closed the record after the research guest checks. Lock the five-day blend for the separate calendar. Do not change any forecast yet.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-balance-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-balance-20261228.json)
