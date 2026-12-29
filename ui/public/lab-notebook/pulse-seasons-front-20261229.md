# Is there a stronger physical gate for the change?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-front-20261229.html) · Thermal pulse season transfer · 2026-12-29 · completed

A three-day weather front helps some cases. A local departure from the boundary alone is less reliable.

## Question

Can a multi-day weather front or an upstream source constraint outperform the sign test?

## Method

Test two predeclared alternatives without changing the primary rule. Require the three-day forecast air average through the current target to oppose the departure by at least 1°C and apply the bounded autumn half-response. Separately require the upstream boundary and local pulse to have the same sign, then shrink only the local difference. Compare against an unconditional half pulse and opposite signs as diagnostics. Do not infer actual water chemistry or solar heating.

## Measured

The preselected treatment must reduce equal-station daily, week-two and day-14 root mean squared temperature error in each year without a 5% regression at any station. Require lower absolute error and improvement at a majority of stations, stable sign in temperature clock and support checks, no increase in thermal event misses or false alarms and no increase in weekly exposure count error. Keep every method and geography separate. No operational promotion on known years.

## Results

In 2026 the seasonal Sacramento baseline error is 0.478°C. The stronger front test gives 0.464°C, the upstream-relative alternative 0.468°C and the primary sign rule 0.459°C.

The upstream-relative rule gives 1.0402 and 0.8033°C on the Feather in 2023 and 2024 against 1.0400 and 0.8032°C. Reversing the primary correction harms daily error in all six river-years.

## Physics

A local contrast can remove a real shared water change. Forecast air-direction information appears useful without identifying the relevant heat flux.

## Prediction

A stronger front gate is not a consistent improvement on the primary approach. The unconditional version fails the 2023 Feather comparison.

## Decision

Keep the stronger controls in the record and decline a new source correction.

## Limitations

Earlier spring and July findings motivated this transfer. Fall and late summer were previously used to test other models in the upper watershed. The pulse forecasts for August 1 through November 19 have not been scored in this study. Fit only on 2021 and 2022 temperature records, then apply unchanged to 2023, 2024 and 2026. Strictly no 2025, later data collection, withheld USGS, forecasts or production changes. The regional weather is archived forecast forcing. Gauge publication times remain unknown.

Overlapping day and issue counts are larger than the number of distinct events. Gauge delivery times are unknown. The baseline seasonal model has already been assessed on these calendars.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-front-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pulse-seasons-front-20261229.json)
