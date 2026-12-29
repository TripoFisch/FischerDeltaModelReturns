# Can a correction for unmeasured warming hours improve the daily mean too?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-balance-20261229.html) · Thermal sensor reporting gaps · 2026-12-29 · completed

Reconstructing the missing peak improved the starting daily mean without reliably improving the forecast.

## Question

Is a daily mean calculated from an irregularly sampled day biased?

## Method

Keep measured readings untouched. For runs with confirmed artificial gaps, compare the prior incomplete mean with a completed mean based on the historical median, linear interpolation or the fitted daily harmonics. Report all methods as additional sensitivities. Forecast each lead using only the updated initial mean and an unchanged projected change.

## Measured

The primary correction retains all complete days and, for incomplete supported days only, uses the median centred profile from the six preceding complete daily slots. Retain the earlier mean forecast, 18-hour input threshold and last reading within three hours. Require lower hourly and sixth-warmest-hour errors over all dates and day 14 under a final-hour embargo in both later years, no added misses or false alarms at six hours above 17.5°C, and no new damage above 0.05°C with natural or civil-clock gaps. At least ten naturally incomplete starts per year are required for a claim about field performance. Insufficient support retains this as a diagnostic.

## Results

For daytime omissions the two-harmonic starting mean error fell from 0.175 to 0.038°C in 2024 and from 0.287 to 0.084°C in 2026.

The daily temperature forecast error from fully observed verification days changed from 0.949 to 0.915°C and 1.212 to 1.211°C. Correcting the mean with the median cycle gave 0.910 and 1.229°C.

## Physics

Repairing the initial mean cannot resolve later changes in the river.

## Prediction

The alternative corrections disagree in the more difficult year.

## Decision

Keep average and pattern reconstruction separate.

## Limitations

Apply archived 2023, 2024 and 2026 weather and standard water data. Earlier studies reviewed these dates. Biological screens and observations stay at the original thermometer, no issued comparator, no 2025 or new requests, no forecast change. Known timing uncertainty makes the final reported hour an important operational issue. We never fill a verification value. Artificial gaps demonstrate sensitivity at known missing times and cannot establish how real missing data arise.

The last-hour test represents a delayed report. The remaining field cases are too few to establish performance when a sensor actually fails.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original records and missing-hour masks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-balance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-gaps-balance-20261229.json)
