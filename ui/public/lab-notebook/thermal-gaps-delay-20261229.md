# How much evidence survives a reporting delay?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-delay-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

The temperature swing could often be estimated with the final hour missing, even though fully observed weeks then disappeared.

## Question

Can the strict complete-history rule distinguish a late last reading from a real telemetry failure?

## Method

Mask just the final hour in the historical input for every launch and bound the last daily maximum. Compare actual versus recoverable historical supports and the sensitivity of a seven-day peak excess while keeping earlier forecast means fixed. Separately retain only inputs whose final hour was absent in the original archive. Make no claim to have rerun the parent forecast without the final reading.

## Measured

Do not count a mean forecast as available early when it uses the actual last reading. This test concerns the historical swing calculation and observation support only.

## Results

Of 343 supported thermometer launches in 2024, the delayed-history check retained 249. It retained 183 of 256 in 2026.

On the retained cases, absolute changes to the median heating adjustment averaged 0.002°C in both years. Maximum changes were 0.028°C and 0.025°C.

## Physics

A late evening reading may contribute little to a daily maximum while still affecting a daily mean.

## Prediction

The parent daily prediction was held fixed. This does not establish that the complete forecast could have been issued early.

## Decision

Keep timing checks separate for the parent mean and the daily high correction.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-delay-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-delay-20261229.json)
