# Are the differences larger than weather and reporting uncertainty?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-stress-20261229.html) · Thermal pulse season transfer · 2026-12-29 · completed

The daily gains survive deleting any one gauge, while some paired uncertainty ranges span zero.

## Question

Do small gains survive station deletion, observation shifts, reporting delays and serial dependence?

## Method

Repeat the primary rule for measurement-time shifts, a one-hour embargo and ±0.3°C temperature and ±5% flow input perturbations. Compare paired squared errors under launch-month blocks, equal dates, dropping each thermometer and 14-launch moving blocks. Compute a paired moving-block uncertainty range, explicitly acknowledging shared release and weather histories. Score all candidate clocks and day-14 support.

## Measured

The preselected treatment must reduce equal-station daily, week-two and day-14 root mean squared temperature error in each year without a 5% regression at any station. Require lower absolute error and improvement at a majority of stations, stable sign in temperature clock and support checks, no increase in thermal event misses or false alarms and no increase in weekly exposure count error. Keep every method and geography separate. No operational promotion on known years.

## Results

All six river-year daily and day-14 improvements keep their direction with the earlier clock, alternative summer clock, one-hour embargo, starting-value perturbations and different reporting delays.

In 2026 the central paired block ranges for daily error change are −0.027 to −0.006°C for the Sacramento and −0.034 to −0.005°C for the Feather. The 2024 Sacramento range reaches +0.001°C.

## Physics

Consecutive weather systems and shared releases create correlated errors. Removing one station cannot remove all such dependence.

## Prediction

The 2026 signal is stronger than the small 2024 final-day Feather gain. Results do not prove generalization to future seasons.

## Decision

Record the uncertainty and repeat the comparison on future eligible data.

## Limitations

Earlier spring and July findings motivated this transfer. Fall and late summer were previously used to test other models in the upper watershed. The pulse forecasts for August 1 through November 19 have not been scored in this study. Fit only on 2021 and 2022 temperature records, then apply unchanged to 2023, 2024 and 2026. Strictly no 2025, later data collection, withheld USGS, forecasts or production changes. The regional weather is archived forecast forcing. Gauge publication times remain unknown.

Overlapping day and issue counts are larger than the number of distinct events. Gauge delivery times are unknown. The baseline seasonal model has already been assessed on these calendars.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-stress-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pulse-seasons-stress-20261229.json)
