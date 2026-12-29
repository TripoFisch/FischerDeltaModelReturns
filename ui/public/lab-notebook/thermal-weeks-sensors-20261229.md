# How dependent are the apparent gains on individual sensors and summer clocks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-sensors-20261229.html) · Seven-day maximum temperature · 2026-12-29 · completed

A single delayed final reading invalidated the strict seven-day launch rule at every station.

## Question

Do missing maxima, shifted hours, near-threshold temperature or flagged readings explain forecast differences?

## Method

Hold forecasts fixed and rescore after excluding flagged target weeks, accepting 23-hour targets, moving the observation clock one hour and shifting observed temperatures by plus or minus 0.3°C. Report changes in measured event counts and misses. Test forecast masking against damage to every future observation and evaluate reduced launch availability if the final reading is delayed.

## Measured

These are sensitivity choices, no instrument accuracy or causal diagnosis. No final-hour purge from an already frozen forecast. Mark the historical archive as retrospective.

## Results

Erasing all later observations preserved the new calculations for 117 launches. Excluding flagged target weeks left 2,087 and 1,105 comparisons. The one-hour target shift changed selected errors by at most 0.002°C at reported precision.

Allowing one missing observation a day increased comparison counts to 2,466 and 1,212. In 2024 the selected method missed 43 of 64 adult-index comparisons versus 51 misses for the old blend.

## Physics

Near-peak absences can lower measured maxima while nighttime gaps may have little effect. Completeness alone makes no distinction.

## Prediction

A 0.3°C change to measured water could reverse the ranking in 2026. No calibration error was established by this stress test.

## Decision

Preserve the strict comparison and test explicit limits on the importance of missing hours separately.

## Limitations

Study of previous research forecasts and new post-processing using archived air forecasts and observed histories. These dates are already studied. Use 39 launches from late May through mid-July per summer, 2023 development and 2024 then 2026 blocked checks. No 2025. Standard-time hourly days end at 08 UTC. Use antecedents only through the issue stamp. No fresh blind benchmark, live warning or inference of fish presence or survival. Station temperature can differ from actual exposure.

These are overlapping replays from already studied dates. The meter readings lack publication-time snapshots and may miss a peak between hours. The temperature indices do not directly measure a fish response.

## Reproduction

Check the public evidence with python -B verify_final.py public. Use reproduce.md to replay from the earlier water archives and issued weather records.

## Record history

- 2026-12-29 · Registered the comparison before evaluation.
- 2026-12-29 · Completed the registered checks and saved the comparisons and research decision. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/thermal-weeks-sensors-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/thermal-weeks-sensors-20261229.json)
