# Could weak heating signal when to trust last week's water highs?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-memory-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

The original median heating choice transferred better than the hourly blend with the added weeks, but still lost to persistence in 2026.

## Question

Can the model discriminate stable water from a rapidly changing release or weather pattern at launch?

## Method

Use the original release-aware hourly forecast, weekly persistence, a seven-day median excess, arithmetic alignment and a half blend of each temperature change toward the previous mean high. Add a nonlinear gate driven by prior week variability and forecast change relative to earlier daily noise. Compare a control that damps only the weather response when it opposes the latest trend. Choose by 2023 equal-gauge error across leads 7–14 and score both later years. Also compare clean and missing cases, final week, subsets and day 14.

## Measured

Keep primary weekly comparisons from complete observations. Label any recovered week as conditional on the earlier error envelope. Require interval coverage of at least 99% for each later year's peak-removal trial, improvements against both the frozen blend and weekly persistence on both check years, no new false alarms or misses at the spring 68°F screen and no widespread site harm. No operational adoption on these replay dates.

## Results

Equal-site errors went from 0.641°C to 0.634°C in 2024 and 0.603°C to 0.577°C in 2026. Holding last week's mean high scored 0.938°C and 0.504°C.

The nonlinear noise gate scored 0.662°C and 0.521°C. At day 14 the selected method improved from 0.711°C to 0.702°C in 2024 but slipped from 0.457°C to 0.461°C in 2026.

## Physics

A small apparent temperature change relative to a variable week can be real. Damping changes when the previous week is noisy can also remove a forecast transition.

## Prediction

No method passed both years against the stronger baseline and matched transfer tests.

## Decision

Preserve the original control and compare future candidates against holding the weekly mean high.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-memory-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-memory-20261229.json)
