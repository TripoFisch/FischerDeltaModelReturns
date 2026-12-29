# Can hourly river sensors support a weekly maximum-temperature forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-coverage-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

Strict matching left 2,087 weekly comparisons in 2024 and 1,105 in 2026, out of 2,808 possible each year.

## Question

Where are seven complete days of hourly maxima available and which gauges are comparable?

## Method

Reuse the original nine thermometers. At every lead from 7 through 14 require seven fully future 24-hour days. Count overlapping weekly predictions, unique station-dates, launch support, flags and retained support when 23 of 24 readings suffice. Contrast daily averages and maxima. Check station fit against California Water Boards Appendix A6 Table A6-50.

## Measured

Use complete days for primary tests. Hourly maxima can miss between-reading extremes. Allow no interpolation in the primary target.

## Results

The 2024 predictions describe 372 distinct station and target dates. In 2026 there were 239. Gridley contributed only one prediction in 2026.

In 2024 the highest hourly reading exceeded the daily average by a mean of 0.19°C at Keswick, 1.52°C at Balls Ferry and 0.85°C below Thermalito on the matched weeks.

## Physics

Different gauges see very different within-day heating. An hourly maximum is also a lower bound on the continuous peak when meter readings are exact.

## Prediction

Dense observations at some stations cannot substitute for missing peaks at others. The counts depend on strict pre-launch and target coverage.

## Decision

Publish support with each numerical comparison and examine whether missing measurements obscure the hottest weeks.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-coverage-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-coverage-20261229.json)
