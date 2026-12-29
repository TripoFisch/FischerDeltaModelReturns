# Can clustered gaps defeat the single-hour error check?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-concurrent-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

Removing the warmest reading every day defeated the narrow weekly screen on every tested week.

## Question

Would repeat sensor outages and missing peak measurements at several sites cause larger weekly bias than single deletions suggest?

## Method

Use only intact seven-day records. Delete one observation every day, at the peak, a common clock time, or a replayed single-gap pattern from 2021. Score both reconstructed weekly maxima and the retained-width brackets. Count unique windows, coverage, excluded cases and absolute bias by year and thermometer. Do not assume overlap means independent trials.

## Measured

Reject unconditional recovery if simultaneous deletion systematically hides warm weeks. Report conditional and attempted counts together.

## Results

In 2024 repeating earlier gap times retained 191 of 566 weeks under the narrow rule. In 2026 it retained 109 of 403. Every retained week was covered in both years.

Deleting the actual peak each day gave a mean weekly bias of −0.040°C in 2024 and −0.042°C in 2026. A quadratic reduced these to −0.017°C and −0.020°C, but no stress week met the narrow rule.

## Physics

Repeated afternoon omissions can hide heat in ways that unrelated clock-hour gaps do not.

## Prediction

Acceptance depends strongly on which hours disappear. Many overlapping weeks share the same observations.

## Decision

Retain the empirical width screen for diagnosis only and seek subhourly readings.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-concurrent-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-concurrent-20261229.json)
