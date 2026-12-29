# Which forecast of the week's water highs transfers best?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-selection-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

The 2023 selection improved the final week in both years but passed only three of nine sites overall in 2024.

## Question

Can the best 2023 candidate beat the frozen hourly blend without damaging other rivers?

## Method

Lock all candidates and primary support. Choose the lowest equal-site root mean square error on 2023 seven-day averages over leads 7–14 among blend, local and weather-adjusted excesses and phase candidates, including the unaltered hourly blend. Break ties in favor of the blend. Preserve all losses, compare 2024 and 2026 separately against the blend and holding the last week. Report day 14, site and leave-one-site estimates.

## Measured

Require improved equal-site seven-day peak-average root mean square error across both check years, no more false alarms or misses in any supported primary index, no widespread site loss and stable timing, support and uncertainty checks. No release on these previously examined dates. No comparison to an independently issued water forecast is available.

## Results

The median heating estimate improved on the original blend from 1.234°C to 1.149°C in development. It then moved from 0.565°C to 0.566°C in 2024 and 0.613°C to 0.575°C in 2026.

For the week ending day 14 the improvements were 0.730°C to 0.719°C and 0.396°C to 0.382°C. Seven gauges improved overall in 2026. Every one-site deletion preserved that year's aggregate gain.

## Physics

Daily heat storage and pulse timing can change independently of the daily mean. A historical median can also lag a real change.

## Prediction

The narrow 2024 loss and stronger 2026 weekly persistence result both count against adoption.

## Decision

Retain the prior model and keep the candidate available only for a new test.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-selection-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-selection-20261229.json)
