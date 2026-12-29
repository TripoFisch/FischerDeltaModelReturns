# Does a weather-conditioned pulse work through autumn on the Sacramento?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-sacramento-20261229.html) · Thermal pulse season transfer · 2026-12-29 · completed

Through autumn the earlier weather rule lowers Sacramento daily error in 14 of 15 station-years.

## Question

Does the same rule that helped the Sacramento gauges in early summer reduce error after July?

## Method

Primary method uses the earlier frozen half fitted contraction when forecast air change opposes the current temperature departure. Delay its observations one day, with seasonal reference replacing the out-of-domain quadratic. Retain a second version using an autumn-only historical pulse response. Compare all 111 starts from August 1 through November 19 in each year. Preserve calendar blocks, station-specific error, persistence and timing checks.

## Measured

The preselected treatment must reduce equal-station daily, week-two and day-14 root mean squared temperature error in each year without a 5% regression at any station. Require lower absolute error and improvement at a majority of stations, stable sign in temperature clock and support checks, no increase in thermal event misses or false alarms and no increase in weekly exposure count error. Keep every method and geography separate. No operational promotion on known years.

## Results

Daily errors fall from 0.605 to 0.579°C in 2023, 0.384 to 0.378°C in 2024 and 0.478 to 0.459°C in 2026. In the final year day-14 error falls from 0.547 to 0.528°C, against 0.789°C for holding the latest reading.

Day-14 and second-week errors improve each year, with a daily exception at Keswick in 2024 where error rises 2.2%. The autumn-only calibration also improves all three aggregate comparisons.

## Physics

A changed air forecast can accompany the end of a short temperature anomaly. This evidence alone cannot identify the thermal source or the water residence time.

## Prediction

Unlike the spring check, this is a transfer to later calendar dates. Some confidence ranges span zero and missed thermal excursions can increase.

## Decision

Keep the temperature estimate as a research candidate. Do not promote while alert and uncertainty safeguards fail.

## Limitations

Earlier spring and July findings motivated this transfer. Fall and late summer were previously used to test other models in the upper watershed. The pulse forecasts for August 1 through November 19 have not been scored in this study. Fit only on 2021 and 2022 temperature records, then apply unchanged to 2023, 2024 and 2026. Strictly no 2025, later data collection, withheld USGS, forecasts or production changes. The regional weather is archived forecast forcing. Gauge publication times remain unknown.

Overlapping day and issue counts are larger than the number of distinct events. Gauge delivery times are unknown. The baseline seasonal model has already been assessed on these calendars.

## Reproduction

Use python -B verify_final.py public for the public artifacts and the exact numerical instructions in reproduce.md for checks against earlier archives.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pulse-seasons-sacramento-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pulse-seasons-sacramento-20261229.json)
