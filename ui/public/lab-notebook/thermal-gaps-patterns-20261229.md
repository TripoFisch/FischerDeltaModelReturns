# Which missing observations matter to daily peak temperature?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-patterns-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

All nine thermometers lacked data at the same 14 hours in 2026. No two had a concurrent gap in the 2024 window.

## Question

Does losing one measurement usually remove the high, and do gaps occur at similar times across gauges?

## Method

Count unique station-days, observed warmest-hour distributions, missing counts by hour and gauge, repeated cross-station timing and quality flags. Compare complete days with single gaps at expected peak and quieter hours. Do not infer the unobserved value from timing alone.

## Measured

Preserve repeated simultaneous gaps and distinct status times. No attribution of a device or telemetry failure from synchrony alone.

## Results

There were 702 complete thermometer-days and 16 single-gap days in 2024. In 2026 the counts fell to 656 complete days with 23 single gaps.

One isolated gap fell within two hours of the earlier typical peak in 2024 and one in 2026. The 2023 archive had 14 such gaps among 37 isolated omissions.

## Physics

Spatially distant stations can lose reports together. Simultaneous gaps are a reason to check the archive before blaming a thermometer.

## Prediction

Missing samples can affect the evaluation as well as the starting value. An outage time alone cannot determine the missing temperature.

## Decision

Compare available alternate measurement frequencies and preserve unresolved periods.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-patterns-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-patterns-20261229.json)
