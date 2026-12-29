# Does today's warmest hour predict the next heat pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-pulse-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

The median daily peak above average over seven days proved more stable than carrying the latest heating pattern forward.

## Question

Can a local temperature cycle retain recent shifts in within-day heating without imposing yesterday's daily mean?

## Method

Add to each predicted daily mean the previous day's peak above mean, the median of the last three or seven daily excesses or a three-day change with a three-day exponential damping and bounded slope. Retain only historical information. Test 2023 ranking and blocked transfer.

## Measured

Require improved equal-site seven-day peak-average root mean square error across both check years, no more false alarms or misses in any supported primary index, no widespread site loss and stable timing, support and uncertainty checks. No release on these previously examined dates. No comparison to an independently issued water forecast is available.

## Results

Repeating just yesterday's excess produced 0.618°C error in 2024 and 0.645°C in 2026. The seven-day median scored 0.566°C and 0.575°C.

The three-day median gave 0.590°C and 0.598°C. Damping the difference between successive three-day blocks gave 0.598°C and 0.607°C.

## Physics

A recent high can reflect one weather system or operating pulse. Centering each day removes its mean level before estimating daily heating.

## Prediction

The longer history improved on the shorter alternatives without consistently beating the original forecast.

## Decision

Retain the seven-day excess as a research candidate. Reject the short persistence and drift proposals here.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-pulse-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-pulse-20261229.json)
