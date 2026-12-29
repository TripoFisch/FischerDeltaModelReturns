# How much of the weekly thermometer record can be used without inventing an hourly reading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-week-20261229.html) · Missing temperature peaks · 2026-12-29 · completed

Conditional bounds restored 549 weekly comparisons in 2024 and 384 in 2026.

## Question

When do incomplete days still constrain the forecast's weekly high near a given water threshold?

## Method

Keep the complete baseline. Compare one missing reading per day with an empirical bracket at most 0.1°C per day and a second, stricter 0.05°C. Bracket the weekly error and exact change of squared error for the same target. Count extra launches, days and sites before and after also permitting eligible gaps in historical inputs. Preserve the 08 UTC launch. A launch using a missing final reading must satisfy the original readiness gate.

## Measured

Keep primary weekly comparisons from complete observations. Label any recovered week as conditional on the earlier error envelope. Require interval coverage of at least 99% for each later year's peak-removal trial, improvements against both the frozen blend and weekly persistence on both check years, no new false alarms or misses at the spring 68°F screen and no widespread site harm. No operational adoption on these replay dates.

## Results

The original complete readings supported 2,087 and 1,105 comparisons. Narrow gaps only on the target side allowed 2,389 and 1,183. Also allowing narrow historical gaps raised these to 2,636 and 1,489.

The 0.05°C and 0.1°C screens agreed on both years' counts. Given the bracket assumptions, the matched change in mean squared error for the median adjustment was −0.0095°C² and −0.0306°C² against the earlier model.

## Physics

An overnight omission can be too cool to influence the daily high, even though a complete-case test would discard the entire week.

## Prediction

The conditional expansion materially changes the apparent scope of temperature failures. The new observations remain unverified where gaps occur.

## Decision

Report the expanded sensitivity separately and compare against denser records.

## Limitations

Observed-hour sensitivity on previous Sacramento and Feather summer archives. Use 2021 to set physical change scales, 2022 for selecting the gap method, 2023 for comparing forecast rules and 2024 then 2026 as separate checks. May through July only, no 2025. Dates appeared in prior research. All original missing data and forecast trajectories remain intact. A station reading and experienced fish temperature are distinct quantities.

The narrow-gap evidence assumes temperature changes resemble those sampled earlier. Forecast dates are shared with previous studies. Real temperature can peak between readings, and forecast starts overlap.

## Reproduction

Use python -B verify_final.py public for the visible evidence and follow reproduce.md for an exact replay with the earlier summer observations and archived forecasts.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-gaps-week-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-gaps-week-20261229.json)
