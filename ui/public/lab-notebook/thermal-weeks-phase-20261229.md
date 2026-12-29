# Can the forecast recover heat hidden by a moving peak hour?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-phase-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

Aligning peak times reduced error slightly in both check years but did not win the initial choice.

## Question

Would moving daily temperature cycles into phase before averaging avoid washing out unusually warm hours?

## Method

Align the seven pre-issue daily profiles at each day's observed peak, center by each mean and average. Contrast with a pointwise average and a second-harmonic fit. Test the square root of twice the within-day variance. Quantify residual spread and changes in peak-hour concentration. Keep the same predicted daily means.

## Measured

Require improved equal-site seven-day peak-average root mean square error across both check years, no more false alarms or misses in any supported primary index, no widespread site loss and stable timing, support and uncertainty checks. No release on these previously examined dates. No comparison to an independently issued water forecast is available.

## Results

On matched 2024 weeks the aligned peaks scored 0.564°C against 0.565°C for the hourly blend. In 2026 the errors were 0.561°C and 0.613°C.

The square-root energy proxy gave 0.571°C and 0.560°C. The clock-hour average scored 0.563°C and 0.602°C. Below Thermalito in 2024 alignment raised estimated daily peaks by 0.129°C on average.

## Physics

The peak of the aligned mean equals the average peak excess exactly. It recovers phase cancellation without revealing which real hour will be hottest.

## Prediction

The alternative is promising after the fact. The 2023 selection favored another candidate and Gridley's 2026 result is a single comparison.

## Decision

Retain alignment for independent testing without replacing the locked choice.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-phase-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-phase-20261229.json)
