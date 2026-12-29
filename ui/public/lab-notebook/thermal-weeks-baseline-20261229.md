# Does a weekly water-temperature forecast beat repeating last week's peaks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-baseline-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

The earlier release-aware forecast beat last week's highs in 2024 and lost in 2026.

## Question

Can the archived release-aware hourly model improve on recent temperatures and distinguish daily means from daily highs?

## Method

Compare the mean of daily maxima from the archived branch blend against a last reading, persistence of the previous seven maxima, repeating yesterday's high, a three-day median and mean-only daily blend. Compare to the earlier hourly model without release adjustment. Use identical supported cases per thermometer, year, season and lead.

## Measured

Require improved equal-site seven-day peak-average root mean square error across both check years, no more false alarms or misses in any supported primary index, no widespread site loss and stable timing, support and uncertainty checks. No release on these previously examined dates. No comparison to an independently issued water forecast is available.

## Results

In 2024 the equal-gauge root mean square error was 0.565°C versus 0.878°C for weekly persistence and 1.425°C holding the last reading.

In 2026 the corresponding errors were 0.613°C, 0.498°C and 1.511°C. The week ending on day 14 still favored the release-aware model, 0.396°C versus 0.525°C for weekly persistence.

## Physics

The final water reading can sit well below the day's high. A seven-day persistence forecast compares the same physical quantity.

## Prediction

The stronger baseline is harder to beat. The mean-only forecast missed by over 1.2°C in both check years.

## Decision

Retain weekly persistence as a control and keep the earlier forecast as the model comparison.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-baseline-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-baseline-20261229.json)
