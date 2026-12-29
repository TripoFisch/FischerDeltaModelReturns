# Can a repaired hourly profile rescue lost warm periods?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-duration-20261229.html) · Thermal sensor reporting gaps · 2026-12-29 · completed

Recovering more warm days cost additional false calls.

## Question

What happens to missed warnings and false alarms when the last reporting slot disappears?

## Method

Compare nominal, single-hour and daylight gaps. Count complete days with six or more hours above 17.5°C, consecutive six-hour exposures, distinct measured dates and both types of wrong calls. Use ±0.3°C perturbations of verification only. Recheck on seven disjoint launches.

## Measured

The primary correction retains all complete days and, for incomplete supported days only, uses the median centred profile from the six preceding complete daily slots. Retain the earlier mean forecast, 18-hour input threshold and last reading within three hours. Require lower hourly and sixth-warmest-hour errors over all dates and day 14 under a final-hour embargo in both later years, no added misses or false alarms at six hours above 17.5°C, and no new damage above 0.05°C with natural or civil-clock gaps. At least ten naturally incomplete starts per year are required for a claim about field performance. Insufficient support retains this as a diagnostic.

## Results

At 119 positive comparison opportunities in the 2024 embargo, missed six-hour events fell from 114 to 89 while false warnings rose from 8 to 33. For 233 positive opportunities in 2026 misses fell from 226 to 115 but false warnings rose from 21 to 146.

For consecutive six-hour events the 2026 median rule missed 115 and gave 146 false calls. Across disjoint starts it missed 14 and gave 13 false calls. A ±0.3°C observation shift changed positive opportunities from 233 to 184 or 314.

## Physics

Repeating an estimated daytime peak changes the decision even if the projected daily mean stays fixed.

## Prediction

The no-added-false-warning test failed.

## Decision

Do not change the hourly warning method.

## Limitations

Apply archived 2023, 2024 and 2026 weather and standard water data. Earlier studies reviewed these dates. Biological screens and observations stay at the original thermometer, no issued comparator, no 2025 or new requests, no forecast change. Known timing uncertainty makes the final reported hour an important operational issue. We never fill a verification value. Artificial gaps demonstrate sensitivity at known missing times and cannot establish how real missing data arise.

The last-hour test represents a delayed report. The remaining field cases are too few to establish performance when a sensor actually fails.

## Reproduction

Run python -B verify_final.py public and follow reproduce.md for the original records and missing-hour masks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-gaps-duration-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-gaps-duration-20261229.json)
