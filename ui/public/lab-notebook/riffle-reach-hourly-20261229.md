# Do warmer daily means translate into more reliable exposure warnings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-hourly-20261229.html) · Robinson Riffle and hatchery releases · 2026-12-29 · completed

Allowing the hourly range to change caught six-hour events but also increased false calls in 2026.

## Question

Is a projected change in daily range useful for predicting six warm hours at the riffle?

## Method

Preserve the original daily cycle about each predicted mean. Compare flat, recent average cycle and an hourly profile scaled by projected air range. Use complete observed days for daily versus six-hour comparisons. Count distinct event dates, misses, false alarms and errors in time above the screen. Compare degree-hours and six consecutive hours separately.

## Measured

Require lower daily and day-14 root mean square error versus holding either the last reported hour or the last daily mean in each later year. Also require no daily or final-day damage versus the earlier analogue on its four matched independent starts, no daily error increase after that block or under either clock stress, and no additional misses or false alarms against repeating the last day for mean temperature and six-hour exposure above 17.5°C. Report all tests and alternatives. A pass supports further independent study only.

## Results

With the physical mean in 2024, scaling the recent profile changed six-hour misses and false calls from 84 and 114 to 77 and 113. In 2026 they changed from 114 and 186 to 107 and 234.

On the first 56 days the physical method missed all seven warm daily means with complete measurements. It missed 21 of 31 six-hour events. The earlier count of eight warm daily means used days with at least 18 valid readings.

## Physics

A daily value can obscure prolonged exposure during a shorter part of that day. The screen does not measure fish movement or survival.

## Prediction

A single changing profile did not consistently improve duration and warning behavior.

## Decision

Keep both duration and mean screens in subsequent work.

## Limitations

Historical research on Robinson Riffle, upstream of the Thermalito Afterbay return. Fit on 2023 alone. Keep all 96 daily starts from August 3 to November 6 inclusive in 2024 and 2026 after freezing the methods. The four 14-day windows through September 28 were previously reviewed. Later dates were available in source archives and have appeared in other lower Feather studies. No 2025, held-out reserve or future water inputs. Preserve the original model and public products.

Validation here concerns a single thermometer and historical launches. Water delivery time and actual hatchery operations are unknown. The forecast and warning checks were set before opening these transfer scores.

## Reproduction

Use python -B verify_final.py public for checksums. See reproduce.md for the 2023 fit, input seals and frozen later transfers.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/riffle-reach-hourly-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/riffle-reach-hourly-20261229.json)
