# Separating a recent temperature swing from the slower water supply

## Calibration

The [earlier hourly study](../bay_spawn_exposure_20261229/README.md) supplies 80 days of data in each of 2021 and 2022. Fit a quadratic in calendar day over these windows for each thermometer. Remove the fitted seasonal temperature before measuring departures. The pulse is the last daily temperature anomaly minus the median of the preceding seven anomalies with at least five valid days. The slower departure is the median of the last three anomalies minus that of the preceding five with at least two and three valid days respectively.

For each of 14 leads project cooling in the anomaly on the earlier pulse without an intercept. Count all valid pairs, requiring 20. Save each unconstrained slope and a value bounded from zero to one. The fit includes overlapping measurements. Reusing the most recent reading in pulse and response can inflate apparent cooling through measurement noise. The [fit](px_fit.py) repeats separately for each year. These coefficients are statistical responses, without a uniquely inferred residence time.

## Forecasts

Use a full reporting day of delay on the correction, with alternatives of zero and two days. Limit each source pulse to ±1.5°C. For the fixed alternative subtract a share equal to one minus the exponential of negative lead divided by three. Compare half strength and the earlier fitted coefficients, with an additional factor of exp(−delay/3). Leave unsupported values unchanged.

Calculate a common pulse as the median across each gauge chain, separately testing exclusion of the target. The local departure is what remains. FRA is outside the two main chains. An optional transport test adds half of the attenuated upstream correction to a local estimate. The downstream fraction of the previous-day correction grows linearly with normalized gauge order, from zero to one. This is a diagnostic of a finite arrival time.

[Earlier forecast errors](../bay_heat_traces_20261229/methods.md) enter with either sign at half strength. A further variant subtracts half the earlier local error only if predicted air moves opposite to the recent temperature departure. The weather-conditioned pulse uses this same test for the fitted thermal response. The air change compares the daily average of the three archived GEFS samples with their initial day's average. Do not infer net heat loss from this proxy alone.

The ensemble uses the current forecast and up to three previous launches for each matched target day. Compare their mean, median and an alternative extending only the last difference in predictions with a three-day e-folding time. Limit adjustments to ±1.5°C. Day 14 has no previous matching forecast. Unextended ensembles leave it alone. Constant expected temperatures on the same date and a vanishing pulse are synthetic invariants. Positive and negative test pulses must give opposite corrections.

[Clock checks](px_guard.py), [ranking and scoring](px_run.py), [2024 station results](errors-2024.json), [2026 station results](errors-2026.json), [2024 sensitivity](stress-2024.json) and [2026 sensitivity](stress-2026.json) retain every alternative. The [previous methods](../bay_heat_traces_20261229/methods.md) explain paired support, omitted launch blocks, reading perturbations and shared uncertainty for the weekly screen.
