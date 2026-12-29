# Do different heat pathways improve warm-week warnings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-exposure-20261229.html) · Feather reservoir heat transport · 2026-12-29 · completed

A lower count of definite warm misses left unresolved false alarms and possible additional misses.

## Question

Can the change help missed warm periods below the Afterbay without raising false alerts?

## Method

Add each modeled daily change at FTA to the existing median heating estimate. Retain quarter-hour support, the spring screen above 20°C averaged over seven daily highs, 22 launches per year and windows ending on days seven through fourteen. Compare definite and possible errors over the same unresolved outcomes. Remove the highest reading each day and perturb thermometer readings ±0.3°C. Preserve distinct dates and day fourteen.

## Measured

Require improvement in full and final-day root mean square error at FTA and across the three lower Feather sites, no worsening in the nine-site aggregate, no site more than 0.05°C worse and no additional weekly warm misses or false alarms in each later summer. Retain timing, coverage and uncertainty checks. Gains on reviewed dates alone require a new test before deployment.

## Results

The one-third serial pathway difference reduced confirmed misses below Thermalito from 70 to 65 in 2024 and 60 to 56 in 2026. In 2024 the same unresolved outcomes permit one additional false call.

The 2026 comparison allows up to three additional misses. A shorter northern pool retained the 2026 warning tests but could still add one false call in 2024.

## Physics

A threshold crossing in a seven-day average of daily highs is difficult to exclude with missing thermometer samples. Forecasts of the same week overlap.

## Prediction

None of the five later daily temperature successes preserved both types of warning error across all required checks.

## Decision

Keep the original thermal alert calculation and its uncertainty bounds.

## Limitations

Historical forecast reconstruction using the earlier California release and temperature archives, NOAA GEFS control air and 39 launches in each of 2023, 2024 and 2026. Dates and known warm days have been studied. Satellite evidence informs the physical hypothesis only. No image, future reading, year-specific tuning, 2025 data or held-back date enters a predictor. The stations cannot establish actual storage geometry, exchange, inlet or discharge temperature, management action or animal response. Local research only.

Calibration and transfer dates were previously reviewed. Model storage and heat fluxes are idealized. A comparison on calendar days cannot verify real-time observation delivery, release depth or biological effects.

## Reproduction

Run python -B verify_final.py public to check the evidence. See reproduce.md for the offline numerical checks.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/afterbay-heat-exposure-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/afterbay-heat-exposure-20261229.json)
