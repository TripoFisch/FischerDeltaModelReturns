# What does sampling 96 times a day change about the measured high?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-between-20261229.html) · Quarter-hour water temperatures · 2026-12-29 · completed

Measuring four times an hour raised the mean observed daily high by about 0.014°C in both later summers.

## Question

Are afternoon heat pulses missed even when every top-of-hour reading exists?

## Method

On days with every quarter-hour sample compare the continuous sequence maximum and hourly-subsampled high, mean, pulse duration and maximum time, by month and station. Require complete days for the primary result. Check the effect on the seven-day mean of maxima and the 68°F spring temperature index at Thermalito. Contrast dates when the daily high occurs exactly on the hour with other days.

## Measured

Preserve the complete hourly comparison. Require unambiguous station, units, sample time and cross-feed agreement before treating a coincident event reading as direct support. No substitutions at unmeasured times. Report all lost sites, excluded cases, timing alternatives and shared outages. No operational change or scoring claim against an independently issued competitor.

## Results

Among 307 complete days in 2024, 240 had exactly the same high at hourly sampling. The largest missed peak was 0.278°C. In 2026, 222 of 283 daily highs agreed, with the largest miss 0.222°C.

In 2024 below Thermalito, five of 19 complete early target weeks exceeded 20°C in the dense data, against four if sampled hourly. In 2026 six of eleven exceeded it either way.

## Physics

A brief temperature pulse can sit between hourly samples. A small increase can change a classification near the threshold.

## Prediction

Additional sampling changed some recorded highs but did not resolve the large forecast misses.

## Decision

Keep a separate quarter-hour diagnostic and retain the original weekly benchmark.

## Limitations

Use only previously studied late-May through July dates and public California Water Data records in 2023, 2024 and 2026. No 2025. The earlier hourly forecasts and gauge records are immutable. New subhourly comparisons are sensitivity checks with 2023 choice and separately sealed 2024 and 2026 checks. Both feeds can be derived from one sensor. Original publication times and fish presence are unknown.

These are overlapping retrospective forecasts with earlier water observations and weather inputs. The thermometer can miss short pulses or sample only one bank. Repeated publication of a reading cannot validate instrument accuracy.

## Reproduction

Use python -B verify_final.py public and follow reproduce.md to replay the archive. The source clarification is preserved in lineage.json alongside the original acquisition plan.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sensor-pulses-between-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sensor-pulses-between-20261229.json)
